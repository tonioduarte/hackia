import copy

import streamlit as st

from app import auth, ui
from app.estado import DEMO

RECURSOS = [
    ("Ficha completa", "Condições, alergias, remédios, como acalmar, o que come. Tudo de cada pessoa num lugar só, pronto para virar documento."),
    ("Rotina por áudio", "Conte a semana como mandaria no WhatsApp. A IA transcreve e transforma em horários."),
    ("Remédios e lembretes", "Doses do dia, estoque acabando e lembretes no Google Agenda."),
    ("Substituição", "Escolha quem assume. A pessoa recebe o guia no WhatsApp, sem instalar nada."),
    ("Guia que responde", "\"Quais as alergias?\" O guia responde só com o que você cadastrou, e nunca inventa."),
    ("Só você tem conta", "Quem ajuda não precisa de cadastro. Você decide o que é compartilhado."),
]
PASSOS = [("1", "Cadastre quem você cuida"), ("2", "Organize a rotina e os remédios"),
          ("3", "Escolha quem assume"), ("4", "A pessoa recebe tudo no WhatsApp")]


def _logar(usuario: dict, dados: dict) -> None:
    st.session_state.usuario, st.session_state.db = usuario, dados
    st.rerun()


def _acesso() -> None:
    with st.container(border=True, key="card_acesso"):
        entrar, criar = st.tabs(["Entrar", "Criar conta"])
        with entrar, st.form("login", border=False):
            email = st.text_input("E-mail", key="l_email")
            senha = st.text_input("Senha", type="password", key="l_senha")
            if st.form_submit_button("Entrar", type="primary", width="stretch"):
                usuario, dados = auth.entrar(email, senha)
                if usuario:
                    _logar(usuario, dados)
                st.error("E-mail ou senha incorretos.")
        with criar, st.form("registro", border=False):
            nome = st.text_input("Seu nome")
            email = st.text_input("E-mail")
            tel = st.text_input("WhatsApp (com DDD)", placeholder="11 99999-0000")
            senha = st.text_input("Senha (mínimo 6 caracteres)", type="password")
            senha2 = st.text_input("Repita a senha", type="password")
            exemplo = st.checkbox("Começar com dados de exemplo para conhecer o app", value=True)
            consentimento = st.checkbox("Concordo em guardar dados de saúde das pessoas que cuido para organizar o cuidado (LGPD)")
            if st.form_submit_button("Criar conta", type="primary", width="stretch"):
                if senha != senha2:
                    st.error("As senhas não conferem.")
                elif not consentimento:
                    st.error("Precisamos do seu consentimento para guardar dados de saúde.")
                else:
                    usuario, erro = auth.registrar(nome, email, tel, senha, exemplo)
                    if usuario:
                        _logar(usuario, auth.entrar(email, senha)[1])
                    st.error(erro)
        st.divider()
        if st.button("Só quero ver a demo (Marina)", width="stretch", icon=":material/visibility:"):
            _logar({"email": None, "nome": "Marina Souza"}, copy.deepcopy(DEMO))


def pagina() -> None:
    st.html('<div class="qa-marca">Quem Assume?</div>')
    esq, dir_ = st.columns([1.5, 1], gap="large")
    with esq:
        st.html('<div class="qa-rotulo">para quem cuida de todo mundo</div>'
                '<h1 class="qa-hero">Quando você precisa sair, alguém assume, sabendo de tudo.</h1>'
                '<p class="qa-hero-sub">Mães, filhas e irmãs que cuidam de crianças, pais idosos e pessoas com '
                'deficiência carregam tudo na cabeça. O Quem Assume? junta essas informações num só lugar e '
                'entrega um guia completo a quem vai substituir você, direto no WhatsApp.</p>')
        st.html('<div class="qa-passos">' + "".join(
            f'<div><b>{n}</b><span>{t}</span></div>' for n, t in PASSOS) + '</div>')
    with dir_:
        _acesso()
    st.write("")
    ui.rotulo("", "O que você encontra aqui")
    for linha in (RECURSOS[:3], RECURSOS[3:]):
        for col, (t, d) in zip(st.columns(3), linha):
            with col, st.container(border=True, key=f"card_rec_{t[:8]}"):
                st.html(f'<div class="qa-rec"><b>{t}</b><span>{d}</span></div>')
    with st.container(border=True, key="card-menta_dif"):
        ui.rotulo("", "Por que é diferente")
        st.html('<p class="qa-dif">Agenda e app de remédio servem para quem já cuida. O Quem Assume? faz a '
                '<b>passagem</b>: transforma o que só você sabe num guia que outra pessoa consegue seguir, e que '
                'responde às dúvidas dela durante o turno, sem inventar nada.</p>')
    st.html('<div class="qa-apoio" style="text-align:center;margin-top:12px">Dados de saúde protegidos e usados só para '
            'organizar o cuidado · Não substitui orientação médica · CVV 188 · SAMU 192</div>')
