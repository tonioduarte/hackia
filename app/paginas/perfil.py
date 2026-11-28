from datetime import date
from html import escape

import streamlit as st

from app import ficha, ponte, ui
from app.agenda import eventos
from app.estado import DIAS, DIAS_NOME, db, pessoa


@st.dialog("Ficha completa", width="large")
def _ficha_completa(pid: str) -> None:
    dados = db()
    p = pessoa(dados, pid)
    st.html(f'<h2 class="qa-titulo" style="font-size:2.1rem">{ui.bolinha(p["cor"])}{escape(p["nome"])}</h2>'
            f'<p class="qa-sub">{escape(p["relacao"])} · {p["idade"]} anos</p>'
            f'<div style="margin-top:8px">{ui.chips(p["condicoes"])}{ui.chips(p["alergias"], "alergia")}</div>')
    c1, c2 = st.columns(2)
    c1.download_button("Baixar em Word (.docx)", ficha.docx(dados, p), file_name=f"ficha_{p['id']}.docx",
                       mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                       type="primary", width="stretch", icon=":material/description:")
    c2.download_button("Baixar em texto (.md)", ficha.markdown(dados, p), file_name=f"ficha_{p['id']}.md",
                       width="stretch", icon=":material/download:")
    for nome, itens in ficha.secoes(dados, p):
        with st.container(border=True, key=f"card_f_{pid}_{nome[:12]}"):
            ui.rotulo("", nome)
            classe = "qa-chip alergia" if nome == "ALERGIAS" else ""
            if classe:
                st.html(ui.chips(itens, "alergia"))
            else:
                st.markdown("\n".join(f"- {i}" for i in itens))
    st.caption(ficha.AVISO)


def _termometro(dados: dict) -> None:
    """Termômetro da semana: números calculados pelas regras (logica/), sem IA."""
    carga, choques = ponte.carga(dados)
    ui.rotulo("", "O peso da sua semana · fatos que você contou, não é diagnóstico")
    cols = st.columns(3)
    horas = f"{carga.horas_semana:.0f} h".replace(".", ",")
    for col, (v, leg) in zip(cols, [(horas, "de cuidado na semana"),
                                    (f"{carga.tarefas_so_dela} de {carga.total_tarefas}", "tarefas só suas"),
                                    (str(carga.choques), "choques de horário")]):
        with col, st.container(border=True, key=f"card_peso_{leg[:6]}"):
            st.html(ui.numero(v, leg))
    if choques:
        nomes = {t.id: f"{DIAS_NOME[t.dia]} {t.inicio} {t.titulo}" for t in ponte.tarefas(dados)}
        with st.expander(f"Ver os {len(choques)} choques"):
            st.markdown("\n".join(f"- {nomes[a]} × {nomes[b]}" for a, b in choques))
    st.caption("Para dividir o peso, use a aba **Pedir ajuda**.")


def pagina() -> None:
    dados = db()
    c = dados["cuidadora"]
    hoje = DIAS[date.today().weekday()]
    evs_hoje = [e for e in eventos(dados) if e["dia"] == hoje]
    ui.titulo(f"Olá, {c['nome'].split()[0]}.", "Tudo sobre quem você cuida, num lugar só. Só você tem o cadastro.")
    st.write("")

    rem_dia = sum(len(r["horarios"]) for p in dados["pessoas"] for r in p["remedios"])
    acabando = [f"{r['nome']} ({p['nome']})" for p in dados["pessoas"] for r in p["remedios"] if r["estoque_dias"] <= 5]
    cols = st.columns(4)
    for col, (v, leg) in zip(cols, [(str(len(dados["pessoas"])), "pessoas sob seus cuidados"),
                                    (str(rem_dia), "doses de remédio por dia"),
                                    (str(len(evs_hoje)), f"itens na agenda de {DIAS_NOME[hoje].lower()}"),
                                    (str(len(dados["substituicoes"])), "substituições combinadas")]):
        with col, st.container(border=True, key=f"card_num_{leg[:6]}"):
            st.html(ui.numero(v, leg))

    _termometro(dados)

    esq, dir_ = st.columns([1.35, 1], gap="large")
    with esq:
        ui.rotulo("01", "Quem você cuida")
        for p in dados["pessoas"]:
            with st.container(border=True, key=f"card_p_{p['id']}"):
                n, info = st.columns([1, 1], vertical_alignment="center")
                if n.button(p["nome"], key=f"nome_{p['id']}", type="tertiary", icon=":material/open_in_full:",
                            help="Abrir ficha completa"):
                    _ficha_completa(p["id"])
                info.html(f'<div style="text-align:right;color:#6B7069;font-size:.85rem">'
                          f'{escape(p["relacao"])} · {p["idade"]} anos</div>')
                st.html(f'<div>{ui.chips(p["condicoes"])}{ui.chips(p["alergias"], "alergia")}</div>')
        if acabando:
            st.warning("Remédio acabando: " + ", ".join(acabando), icon=":material/medication:")
    with dir_:
        ui.rotulo("02", f"Hoje · {DIAS_NOME[hoje]}")
        with st.container(border=True, key="card_hoje"):
            linhas = "".join(
                f'<div class="qa-linha"><div class="h">{e["inicio"]}</div><div class="t"><b>{escape(e["titulo"])}</b>'
                f'<span>{escape(pessoa(dados, e["pessoa"])["nome"])} · {escape(e["detalhes"])}</span></div></div>'
                for e in evs_hoje) or "<p>Nada na agenda hoje.</p>"
            st.html(linhas)
        ui.rotulo("03", "Seu perfil")
        with st.container(border=True, key="card_perfil"):
            with st.form("perfil", border=False):
                nome = st.text_input("Nome", c["nome"])
                tel = st.text_input("WhatsApp (com DDD)", c["telefone"])
                cidade = st.text_input("Cidade", c["cidade"])
                if st.form_submit_button("Salvar", type="primary"):
                    c.update(nome=nome, telefone=tel, cidade=cidade)
                    st.toast("Perfil salvo.")
