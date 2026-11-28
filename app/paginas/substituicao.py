from datetime import time
from html import escape

import streamlit as st

import ia
from logica import guia_pronto, tarefa_com_crianca

from app import ponte, ui
from app.agenda import minutos
from app.estado import DIAS, DIAS_NOME, db, novo_id
from app.guia import formatar_tel, link_whatsapp, mensagem_convite, responder, texto_guia

SUGESTOES = ["Quais as alergias?", "Que remédios eles tomam?", "O que tenho que fazer?", "E se ele passar mal?"]


def _contatos(dados: dict) -> None:
    ui.rotulo("01", "Sua rede de substituição")
    for c in dados["contatos"]:
        with st.container(border=True, key=f"card_c_{c['id']}"):
            st.html(f'<div style="display:flex;justify-content:space-between"><div>'
                    f'<b style="font-family:Cormorant Garamond,serif;font-size:1.3rem">{escape(c["nome"])}</b><br>'
                    f'<span class="qa-apoio">{escape(c["relacao"])} · {formatar_tel(c["telefone"])}</span></div>'
                    f'<div>{ui.chips([c["disponibilidade"]], "menta")}</div></div>')
    with st.expander("Adicionar contato"):
        with st.form("novo_contato", border=False, clear_on_submit=True):
            nome = st.text_input("Nome")
            c1, c2 = st.columns(2)
            rel = c1.text_input("Relação", placeholder="Vizinha, irmão, diarista...")
            tel = c2.text_input("WhatsApp (com DDD)")
            disp = st.text_input("Quando costuma poder", placeholder="Ex.: sábados de manhã")
            if st.form_submit_button("Salvar", type="primary") and nome and tel:
                dados["contatos"].append({"id": novo_id("c", dados["contatos"]), "nome": nome, "relacao": rel,
                                          "telefone": tel, "disponibilidade": disp or "Não informado"})
                st.rerun()


def _nova(dados: dict) -> None:
    ui.rotulo("02", "Combinar uma substituição")
    if not dados["contatos"] or not dados["pessoas"]:
        st.info("Cadastre pelo menos uma pessoa cuidada e um contato para combinar uma substituição.")
        return
    with st.container(border=True, key="card_nova_sub"), st.form("nova_sub", border=False):
        cid = st.selectbox("Quem vai assumir", [c["id"] for c in dados["contatos"]],
                           format_func=lambda i: next(c["nome"] for c in dados["contatos"] if c["id"] == i))
        c1, c2, c3 = st.columns([1.4, 1, 1])
        dia = c1.selectbox("Dia", DIAS, index=3, format_func=DIAS_NOME.get)
        ini = c2.time_input("De", value=time(7), step=1800)
        fim = c3.time_input("Até", value=time(12), step=1800)
        pessoas = st.multiselect("Cuidar de", [p["id"] for p in dados["pessoas"]], default=[p["id"] for p in dados["pessoas"]][:2],
                                 format_func=lambda i: next(p["nome"] for p in dados["pessoas"] if p["id"] == i))
        obs = st.text_input("Recado extra (opcional)", placeholder="Ex.: a chave reserva está com a vizinha")
        if st.form_submit_button("Gerar guia", type="primary") and pessoas:
            c = next(x for x in dados["contatos"] if x["id"] == cid)
            sub = {"id": novo_id("s", dados["substituicoes"]), "contato_id": cid, "contato_nome": c["nome"],
                   "telefone": c["telefone"], "dia": dia, "inicio": ini.strftime("%H:%M") if ini else "07:00",
                   "fim": fim.strftime("%H:%M") if fim else "12:00", "pessoas": pessoas, "observacao": obs,
                   "conversa": []}
            dados["substituicoes"].append(sub)
            st.session_state.sub_ativa = sub["id"]
            st.rerun()


def _quem_pode(dados: dict, sub: dict) -> bool:
    """Avisa, pelas regras, as tarefas do período que essa pessoa não pode assumir.

    Devolve True quando falta autorização para alguma tarefa com criança: aí o envio
    fica travado. Falta de horário só avisa (contato novo não tem janelas cadastradas).
    """
    pids = {p["nome"] for p in dados["pessoas"] if p["id"] in sub["pessoas"]}
    contato = next((p for p in ponte.rede(dados) if p.id == sub["contato_id"]), None)
    a, b = minutos(sub["inicio"]), minutos(sub["fim"])
    avisos, sem_autorizacao = [], False
    for t in ponte.tarefas(dados):
        if t.dia != sub["dia"] or t.pessoa_cuidada not in pids or not t.inicio:
            continue
        if not (minutos(t.inicio) < b and minutos(t.inicio) + t.duracao_min > a):
            continue
        if sub["contato_id"] in [p.id for p in ponte.aptas(dados, t)]:
            continue
        if tarefa_com_crianca(t) and (contato is None or t.id not in contato.autorizacoes):
            sem_autorizacao = True
            motivo = "não tem autorização (criança)"
        else:
            motivo = "não está livre nesse horário"
        avisos.append(f"{t.inicio} {t.titulo} ({t.pessoa_cuidada}): {motivo}")
    if avisos:
        st.warning(f"Pelas regras, {sub['contato_nome'].split()[0]} não pode assumir:\n\n"
                   + "\n".join(f"- {x}" for x in avisos), icon=":material/block:")
    return sem_autorizacao


def _substituto_simulado(dados: dict, sub: dict, bloqueada: bool = False) -> bool:
    """O diferencial: a IA lê só o guia, como quem vai cobrir, e aponta o que travaria.

    Devolve True quando o guia já foi testado e não tem pergunta aberta (logica.guia_pronto).
    """
    with st.container(border=True, key=f"card-menta_sub_{sub['id']}"):
        ui.rotulo("", "Substituto simulado")
        st.caption(f"A IA lê só o guia, como {sub['contato_nome'].split()[0]} leria, e pergunta o que travaria.")
        if st.button("Testar o guia" if sub.get("lacunas") is None else "Testar de novo",
                     key=f"testar_{sub['id']}", type="primary" if sub.get("lacunas") is None else "secondary",
                     icon=":material/search:"):
            guia = ponte.guia_da_substituicao(sub, texto_guia(dados, sub))
            respondidas = [lac for lac in sub.get("lacunas") or [] if lac.get("resposta", "").strip()]
            novas = [{"pergunta": lac.pergunta, "resposta": ""} for lac in ia.substituto_simulado(guia)
                     if lac.pergunta not in {r["pergunta"] for r in respondidas}]
            sub["lacunas"] = respondidas + novas
            st.rerun()
        if sub.get("lacunas") is None:
            st.html('<p class="qa-apoio">Envio travado até o guia ser testado.</p>')
            return False
        for i, lac in enumerate(sub["lacunas"]):
            if lac.get("resposta", "").strip():
                st.html(f'<p class="qa-apoio">✓ <b>{escape(lac["pergunta"])}</b> {escape(lac["resposta"])}</p>')
                continue
            resp = st.text_input(f"“{lac['pergunta']}”", key=f"lac_{sub['id']}_{i}", placeholder="Sua resposta")
            if resp:
                lac["resposta"] = resp
                st.rerun()
        guia = ponte.guia_da_substituicao(sub, texto_guia(dados, sub))
        abertas = sum(lac.aberta for lac in guia.lacunas)
        if guia_pronto(guia):
            if bloqueada:
                ui.aviso_ok("Guia testado.", "Nenhuma pergunta aberta, mas o envio segue travado pela autorização.")
            else:
                ui.aviso_ok("Guia testado.", "Nenhuma pergunta aberta. Pode enviar.")
            return True
        st.html(f'<p class="qa-apoio">Envio travado: {abertas} pergunta(s) aberta(s).</p>')
        return False


def _whatsapp(dados: dict, sub: dict) -> None:
    primeiro = sub["contato_nome"].split()[0]
    msgs = [f'<div class="qa-bal bot">{escape(texto_guia(dados, sub))}</div>']
    for quem, txt in sub["conversa"]:
        corpo = escape(txt).replace("_Fonte:", "<em>Fonte:").replace("._", ".</em>")
        msgs.append(f'<div class="qa-bal {quem}">{corpo}</div>')
    st.html(f'<div class="qa-cel"><div class="qa-cel-top">cuidAI · Guia da Marina'
            f'<small>conversa com {escape(primeiro)}</small></div><div class="qa-cel-msgs">{"".join(msgs)}</div></div>')
    pergunta = st.pills("Perguntas rápidas", SUGESTOES, key=f"pills_{sub['id']}_{len(sub['conversa'])}",
                        label_visibility="collapsed")
    digitada = st.chat_input(f"Pergunte como se fosse {primeiro}…", key=f"chat_{sub['id']}")
    q = digitada or pergunta
    if q:
        sub["conversa"] += [("eu", q), ("bot", responder(dados, sub, q))]
        st.rerun()


def pagina() -> None:
    dados = db()
    ui.titulo("Substituição", "Só você tem cadastro. Quem assume recebe tudo no WhatsApp e pode perguntar.")
    st.write("")
    esq, meio = st.columns([1, 1.15], gap="large")
    with esq:
        _contatos(dados)
        _nova(dados)
    with meio:
        subs = dados["substituicoes"]
        if not subs:
            with st.container(border=True, key="card-menta_vazio"):
                ui.rotulo("03", "Como funciona")
                st.markdown("1. Escolha quem assume, o dia e de quem vai cuidar.\n"
                            "2. O app monta o guia com a agenda do período, remédios, alergias e cuidados.\n"
                            "3. A pessoa recebe no WhatsApp e tira dúvidas com o guia, sem precisar de conta.")
            return
        ids = [s["id"] for s in subs]
        atual = st.session_state.get("sub_ativa", ids[-1])
        sid = st.selectbox("Substituição", ids, index=ids.index(atual) if atual in ids else len(ids) - 1,
                           format_func=lambda i: (lambda s: f"{s['contato_nome']} · {DIAS_NOME[s['dia']]} "
                                                            f"{s['inicio']}–{s['fim']}")(next(x for x in subs if x["id"] == i)))
        sub = next(s for s in subs if s["id"] == sid)
        bloqueada = _quem_pode(dados, sub)
        pronto = _substituto_simulado(dados, sub, bloqueada) and not bloqueada
        st.write("")
        c1, c2 = st.columns(2)
        if pronto:
            c1.link_button("Enviar pelo WhatsApp", link_whatsapp(sub["telefone"], mensagem_convite(dados, sub)),
                           type="primary", width="stretch", icon=":material/send:")
        else:
            c1.button("Enviar pelo WhatsApp", disabled=True, width="stretch", icon=":material/lock:",
                      key=f"travado_{sub['id']}", help="Escolha quem pode assumir todas as tarefas do período." if bloqueada
                      else "Teste o guia e responda as perguntas abertas antes de enviar.")
        c2.download_button("Baixar guia (.txt)", texto_guia(dados, sub), file_name=f"guia_{sub['id']}.txt",
                           width="stretch", icon=":material/download:")
        ui.rotulo("03", "Prévia: o que chega no WhatsApp")
        _whatsapp(dados, sub)
