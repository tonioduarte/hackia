"""Pedir ajuda: check-in curto, escolha de UMA tarefa e pedido concreto.

Regras (logica/): sinal de crise ou desabafo, quem pode assumir e a resposta
ao pedido. IA (ia/): escolher a tarefa a partir do check-in e escrever o pedido.
"""

from html import escape

import streamlit as st

import ia
from contratos import CheckIn, RespostaCheckIn
from logica import MENSAGEM_DE_APOIO, MENSAGEM_DE_DESABAFO, sinal_de_crise, sinal_de_desabafo, tarefa_com_crianca

from app import ponte, ui
from app.estado import DIAS_NOME, db
from app.guia import link_whatsapp

PERGUNTA = "O que mais pesa esta semana?"


def _rotulo(t) -> str:
    return f"{DIAS_NOME[t.dia]} {t.inicio} · {t.titulo} ({t.pessoa_cuidada})"


def _escolhida(resposta: str, candidatas: list) -> int:
    """Índice da tarefa que a IA escolheu; se ela devolver um id fora da lista, a mais parecida."""
    ids = [t.id for t in candidatas]
    try:
        tid = ia.conduzir_checkin(CheckIn(respostas=[RespostaCheckIn(PERGUNTA, resposta)]), candidatas)
    except Exception:
        tid = None
    if tid in ids:
        return ids.index(tid)
    palavras = set(resposta.lower().split())
    pontos = [len(palavras & set(f"{t.titulo} {t.pessoa_cuidada}".lower().split())) for t in candidatas]
    return pontos.index(max(pontos)) if pontos else 0


def _mensagem(tarefa, pessoa) -> str:
    if not ia.modo_falso():
        try:
            return ia.escrever_pedido(tarefa, pessoa).mensagem
        except Exception:
            pass
    # Modo falso: texto montado aqui, com a tarefa e a pessoa certas.
    return (f"Oi, {pessoa.nome.split()[0]}! O plano de cuidado da família tem uma tarefa para "
            f"{DIAS_NOME[tarefa.dia].lower()}: {tarefa.titulo.lower()} ({tarefa.pessoa_cuidada}), às {tarefa.inicio}. "
            f"Você consegue? É só responder sim ou não.")


def pagina() -> None:
    dados = db()
    ui.titulo("Pedir ajuda", "Um pedido pequeno e concreto é mais fácil de mandar e de aceitar.")
    st.write("")
    esq, dir_ = st.columns([1, 1.1], gap="large")

    with esq, st.container(border=True, key="card-menta_checkin"):
        ui.rotulo("01", "Check-in")
        resposta = st.text_area(PERGUNTA, key="checkin_resposta",
                                placeholder="Ex.: o exame do meu pai na quinta, eu trabalho até as duas")
        if not resposta:
            st.caption("Responda para continuar. Nada aqui é terapia nem diagnóstico.")
            return
        if sinal_de_crise(resposta):
            st.error(MENSAGEM_DE_APOIO, icon=":material/support:")
            st.caption("O check-in parou aqui. Cuide de você primeiro.")
            return
        if sinal_de_desabafo(resposta):
            st.info(MENSAGEM_DE_DESABAFO, icon=":material/favorite:")

        candidatas = ponte.pendentes(dados)
        if not candidatas:
            st.success("Nenhuma tarefa está só com você agora.")
            return
        idx = _escolhida(resposta, candidatas)
        tarefa = st.selectbox("Tarefa para pedir ajuda", candidatas, index=idx, format_func=_rotulo,
                              key="checkin_tarefa")

    with dir_:
        aptas = ponte.aptas(dados, tarefa)
        with st.container(border=True, key="card_aptas"):
            ui.rotulo("02", "Quem pode assumir")
            st.caption("Calculado pelas regras: horário livre na janela inteira e autorização.")
            if not aptas:
                motivo = ("Tarefa com criança: só pessoas autorizadas podem assumir."
                          if tarefa_com_crianca(tarefa) else "Ninguém da sua rede está livre nesse horário.")
                st.warning(f"Ninguém apto. {motivo}", icon=":material/block:")
                return
            pessoa = st.radio("Pedir para", aptas, format_func=lambda p: p.nome, key="checkin_pessoa")

        contato = next(c for c in dados["contatos"] if c["id"] == pessoa.id)
        chave = f"msg_{tarefa.id}_{pessoa.id}"
        if chave not in st.session_state:
            st.session_state[chave] = _mensagem(tarefa, pessoa)
        with st.container(border=True, key="card_pedido"):
            ui.rotulo("03", f"Pedido para {pessoa.nome.split()[0]}")
            msg = st.text_area("Mensagem", key=chave, height=110, label_visibility="collapsed")
            st.caption("Sai em nome do plano da família. Nada é enviado sem você clicar.")
            st.link_button("Enviar pelo WhatsApp", link_whatsapp(contato["telefone"], msg), type="primary",
                           width="stretch", icon=":material/send:")
            ui.rotulo("", "Resposta")
            c1, c2, c3 = st.columns(3)
            if c1.button("Assumiu", width="stretch", key="resp_ok"):
                ponte.responder_pedido(dados, tarefa, pessoa.id, "aceito")
                st.toast(f"{pessoa.nome.split()[0]} assumiu. O termômetro já mudou.")
                st.rerun()
            if c2.button("Não pode", width="stretch", key="resp_nao"):
                ponte.responder_pedido(dados, tarefa, pessoa.id, "recusado")
                st.toast("Fica marcada como sem responsável.")
                st.rerun()
            if c3.button("Aguardando", width="stretch", key="resp_esp"):
                ponte.responder_pedido(dados, tarefa, pessoa.id, "pendente")
                st.rerun()
        carga, _ = ponte.carga(dados)
        st.html(f'<p class="qa-apoio">Agora: <b>{carga.tarefas_so_dela} de {carga.total_tarefas}</b> tarefas só suas, '
                f'<b>{carga.choques}</b> choques. {escape("Detalhes na aba Início.")}</p>')
