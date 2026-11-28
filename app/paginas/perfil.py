from datetime import date
from html import escape

import streamlit as st

from app import ui
from app.agenda import eventos
from app.estado import DIAS, DIAS_NOME, db, pessoa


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

    esq, dir_ = st.columns([1.35, 1], gap="large")
    with esq:
        ui.rotulo("01", "Quem você cuida")
        for p in dados["pessoas"]:
            with st.container(border=True, key=f"card_p_{p['id']}"):
                st.html(f'<div style="display:flex;justify-content:space-between;align-items:baseline">'
                        f'<div style="font-family:Cormorant Garamond,serif;font-size:1.6rem;font-weight:600">'
                        f'{ui.bolinha(p["cor"])}{escape(p["nome"])}</div>'
                        f'<div style="color:#6B7069;font-size:.85rem">{escape(p["relacao"])} · {p["idade"]} anos</div></div>'
                        f'<div style="margin-top:8px">{ui.chips(p["condicoes"])}{ui.chips(p["alergias"], "alergia")}</div>')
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
