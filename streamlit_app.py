import os

import streamlit as st

st.set_page_config(page_title="Quem Assume?", layout="wide")

st.title("Quem Assume?")
st.caption("Ambiente pronto. As telas entram aqui.")

modo_falso = os.getenv("IA_FAKE") == "1"
tem_chave = bool(os.getenv("ANTHROPIC_API_KEY"))

if modo_falso:
    st.info("Modo falso ligado (IA_FAKE=1): a IA devolve respostas fixas de dados/falso/.")
elif tem_chave:
    st.success("Chave da API encontrada: a IA vai chamar o Claude de verdade.")
else:
    st.warning("Sem chave da API e sem modo falso. Defina ANTHROPIC_API_KEY ou IA_FAKE=1.")
