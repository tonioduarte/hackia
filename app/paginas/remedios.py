from datetime import date
from html import escape

import streamlit as st

from app import ui
from app.estado import DIAS, db


def pagina() -> None:
    dados = db()
    ui.titulo("Remédios", "Tudo que cada pessoa toma, quando e como. Sem receita perdida.")
    st.write("")
    doses = sorted([(h, p, r) for p in dados["pessoas"] for r in p["remedios"] for h in r["horarios"]],
                   key=lambda x: x[0])
    chave_dia = DIAS[date.today().weekday()]
    feitas = st.session_state.setdefault("doses_feitas", set())
    esq, dir_ = st.columns([1, 1.3], gap="large")
    with esq, st.container(border=True, key="card_doses"):
        ui.rotulo("01", "Doses de hoje")
        for h, p, r in doses:
            k = f"{chave_dia}_{h}_{p['id']}_{r['nome']}"
            marcado = st.checkbox(f"**{h}** · {r['nome']} · {p['nome']}", value=k in feitas, key=k)
            (feitas.add if marcado else feitas.discard)(k)
        n = len([d for d in doses if f"{chave_dia}_{d[0]}_{d[1]['id']}_{d[2]['nome']}" in feitas])
        st.progress(n / max(len(doses), 1), text=f"{n} de {len(doses)} doses")
    with dir_:
        for p in dados["pessoas"]:
            with st.container(border=True, key=f"card_r_{p['id']}"):
                st.html(f'<div style="font-family:Cormorant Garamond,serif;font-size:1.4rem;font-weight:600">'
                        f'{ui.bolinha(p["cor"])}{escape(p["nome"])}</div>'
                        f'<div style="margin:4px 0 6px">{ui.chips(p["alergias"], "alergia")}</div>')
                st.dataframe(
                    [{"Remédio": r["nome"], "Dose": r["dose"], "Horários": ", ".join(r["horarios"]) or "se precisar",
                      "Como": r["como"], "Estoque (dias)": r["estoque_dias"]} for r in p["remedios"]],
                    hide_index=True, width="stretch")
        with st.expander("Cadastrar remédio"):
            if not dados["pessoas"]:
                st.info("Cadastre uma pessoa primeiro.")
            else:
                with st.form("novo_rem", border=False, clear_on_submit=True):
                    pid = st.selectbox("Para quem", [p["id"] for p in dados["pessoas"]],
                                       format_func=lambda i: next(p["nome"] for p in dados["pessoas"] if p["id"] == i))
                    c1, c2 = st.columns(2)
                    nome = c1.text_input("Nome e dosagem", placeholder="Ex.: Insulina NPH 10 UI")
                    dose = c2.text_input("Quanto", placeholder="Ex.: 1 comprimido")
                    hs = st.text_input("Horários (HH:MM, separados por vírgula)", placeholder="08:00, 20:00")
                    como = st.text_input("Como tomar (como está na receita)")
                    est = st.number_input("Estoque para quantos dias", 0, 365, 30)
                    if st.form_submit_button("Salvar", type="primary") and nome:
                        p = next(x for x in dados["pessoas"] if x["id"] == pid)
                        p["remedios"].append({"nome": nome, "dose": dose, "como": como, "estoque_dias": int(est),
                                              "horarios": [h.strip() for h in hs.split(",") if h.strip()]})
                        st.rerun()
