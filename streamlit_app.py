import os

import streamlit as st

from app import auth, ui
from app.estado import db, resetar
from app.guia import formatar_tel
from app.paginas import boas_vindas, integracoes, pedir, perfil, pessoas, remedios, rotina, substituicao

st.set_page_config(page_title="Quem Assume?", page_icon="🌿", layout="wide")
ui.aplicar_estilo()

usuario = st.session_state.get("usuario")
if not usuario:
    st.navigation([st.Page(boas_vindas.pagina, title="Quem Assume?", icon=":material/home:", default=True)],
                  position="hidden").run()
    st.stop()


def sair() -> None:
    st.session_state.clear()


dados = db()
with st.sidebar:
    st.html('<div style="font-family:Cormorant Garamond,serif;font-size:1.9rem;font-weight:600;color:#0F5132">'
            'Quem Assume?</div><div class="qa-rotulo" style="margin-top:-2px">um lugar só para o cuidado</div>')
    st.markdown(f"**{dados['cuidadora']['nome']}**  \n{formatar_tel(dados['cuidadora']['telefone'])}")
    st.caption(usuario["email"] or "Modo demonstração (nada é salvo)")
    if os.getenv("IA_FAKE") == "1":
        st.caption("IA em modo falso (respostas fixas).")
    elif os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or os.getenv("ANTHROPIC_API_KEY"):
        st.caption("IA real ligada.")
    else:
        st.caption("Sem chave da API: a IA usa respostas fixas.")
    c1, c2 = st.columns(2)
    c1.button("Resetar", on_click=resetar, width="stretch", help="Volta aos dados de exemplo")
    c2.button("Sair", on_click=sair, width="stretch", icon=":material/logout:")
    st.html('<div class="qa-apoio" style="margin-top:18px">Você não precisa passar por isso sozinha.<br>'
            'CVV: 188 (24 h) · SAMU: 192<br>Procure também a UBS ou o CRAS do seu bairro.<br><br>'
            'Dados fictícios. Não é orientação médica.</div>')

pg = st.navigation([
    st.Page(perfil.pagina, title="Início", icon=":material/home:", default=True),
    st.Page(pessoas.pagina, title="Pessoas cuidadas", icon=":material/favorite:", url_path="pessoas"),
    st.Page(rotina.pagina, title="Rotina", icon=":material/calendar_month:", url_path="rotina"),
    st.Page(remedios.pagina, title="Remédios", icon=":material/medication:", url_path="remedios"),
    st.Page(pedir.pagina, title="Pedir ajuda", icon=":material/volunteer_activism:", url_path="pedir"),
    st.Page(substituicao.pagina, title="Substituição", icon=":material/handshake:", url_path="substituicao"),
    st.Page(integracoes.pagina, title="Integrações", icon=":material/link:", url_path="integracoes"),
], position="top")
try:
    pg.run()
finally:
    if usuario["email"]:
        auth.salvar(usuario["email"], st.session_state.get("db", dados))
