import os

import streamlit as st

from app import ui
from app.estado import db, resetar
from app.guia import formatar_tel
from app.paginas import integracoes, perfil, pessoas, remedios, rotina, substituicao

st.set_page_config(page_title="Quem Assume?", page_icon="🌿", layout="wide")
ui.aplicar_estilo()
dados = db()

with st.sidebar:
    st.html('<div style="font-family:Cormorant Garamond,serif;font-size:1.9rem;font-weight:600;color:#0F5132">'
            'Quem Assume?</div><div class="qa-rotulo" style="margin-top:-2px">um lugar só para o cuidado</div>')
    st.markdown(f"**{dados['cuidadora']['nome']}**  \n{formatar_tel(dados['cuidadora']['telefone'])}")
    if os.getenv("IA_FAKE") == "1":
        st.caption("IA em modo falso (respostas fixas).")
    elif os.getenv("ANTHROPIC_API_KEY"):
        st.caption("IA real ligada.")
    else:
        st.caption("Sem chave da API: a IA usa respostas fixas.")
    st.button("Resetar demo", on_click=resetar, width="stretch")
    st.html('<div class="qa-apoio" style="margin-top:18px">Você não precisa passar por isso sozinha.<br>'
            'CVV: 188 (24 h) · SAMU: 192<br>Procure também a UBS ou o CRAS do seu bairro.<br><br>'
            'Dados fictícios. Não é orientação médica.</div>')

pg = st.navigation([
    st.Page(perfil.pagina, title="Início", icon=":material/home:", default=True),
    st.Page(pessoas.pagina, title="Pessoas cuidadas", icon=":material/favorite:", url_path="pessoas"),
    st.Page(rotina.pagina, title="Rotina", icon=":material/calendar_month:", url_path="rotina"),
    st.Page(remedios.pagina, title="Remédios", icon=":material/medication:", url_path="remedios"),
    st.Page(substituicao.pagina, title="Substituição", icon=":material/handshake:", url_path="substituicao"),
    st.Page(integracoes.pagina, title="Integrações", icon=":material/link:", url_path="integracoes"),
], position="top")
pg.run()
