"""Telas públicas: início (apresentação) e acesso (login e cadastro)."""

import copy

import streamlit as st

from app import auth, ui
from app.estado import DEMO

DESTAQUES = [
    ("Tudo num lugar só", "Condições, alergias, remédios e rotina de cada pessoa."),
    ("Rotina por áudio", "Você conta a semana e a IA organiza os horários."),
    ("Substituto no WhatsApp", "Quem assume recebe um guia que responde às dúvidas."),
]


def ir(tela: str) -> None:
    st.session_state.tela = tela


def _logar(usuario: dict, dados: dict) -> None:
    st.session_state.usuario, st.session_state.db = usuario, dados
    st.session_state.pop("tela", None)


def ver_demo() -> None:
    _logar({"email": None, "nome": "Marina Souza"}, copy.deepcopy(DEMO))


def pagina() -> None:
    tela = st.session_state.get("tela", "inicio")
    _acesso(tela) if tela in ("entrar", "criar") else _inicio()


def _inicio() -> None:
    logo, _, b1, b2 = st.columns([3, 3, 0.8, 1.1], vertical_alignment="center")
    logo.html(ui.marca("2.1rem"))
    b1.button("Entrar", on_click=ir, args=("entrar",), type="tertiary", key="topo_entrar")
    b2.button("Criar conta", on_click=ir, args=("criar",), type="primary", key="topo_criar")

    texto, imagem = st.columns([1, 1.05], gap="large", vertical_alignment="center")
    with texto:
        st.html('<div class="qa-rotulo" style="margin-top:2.5rem">para quem cuida de todo mundo</div>'
                '<h1 class="qa-hero">Quando você precisa sair, alguém assume, sabendo de tudo.</h1>'
                '<p class="qa-hero-sub">Junte num só lugar tudo sobre quem você cuida e passe o cuidado '
                'para outra pessoa com um guia completo no WhatsApp.</p>')
        c1, c2, _ = st.columns([1, 1.1, 0.6])
        c1.button("Começar agora", on_click=ir, args=("criar",), type="primary", width="stretch")
        c2.button("Ver demonstração", on_click=ver_demo, width="stretch")
    imagem.html(f'<div class="qa-ilustra"><img src="{ui.ILUSTRACAO}" alt="Cuidadora e senhora sentadas no sofá"></div>')

    st.html('<div class="qa-destaques">' + "".join(
        f'<div><b>{t}</b><span>{d}</span></div>' for t, d in DESTAQUES) + '</div>'
        '<div class="qa-apoio" style="text-align:center;margin-top:28px">Não substitui orientação médica '
        '· CVV 188 · SAMU 192</div>')


def _acesso(tela: str) -> None:
    painel, form = st.columns([1, 1], gap=None)
    painel.html(f'''<div class="qa-painel">
      <div class="qa-painel-txt">{ui.marca("2.2rem")}
        <p>Você não precisa cuidar sozinha.</p></div>
      <img src="{ui.ILUSTRACAO}" alt="Cuidadora e senhora sentadas no sofá">
    </div>''')
    with form, st.container(key="acesso"):
        st.button("Voltar ao início", on_click=ir, args=("inicio",), type="tertiary",
                  icon=":material/arrow_back:", key="voltar")
        st.html('<div class="qa-ola">Olá! Que bom ter você aqui.<br>'
                '<span>Organize o cuidado e passe o bastão com segurança.</span></div>')
        escolha = st.segmented_control("Acesso", ["Entrar", "Criar conta"], label_visibility="collapsed",
                                       default="Entrar" if tela == "entrar" else "Criar conta", key=f"seg_{tela}")
        if escolha and escolha != ("Entrar" if tela == "entrar" else "Criar conta"):
            st.session_state.tela = "entrar" if escolha == "Entrar" else "criar"
            st.rerun()
        _form_entrar() if tela == "entrar" else _form_criar()
        st.html('<div class="qa-ou"><span>ou</span></div>')
        st.button("Ver a demonstração com a Marina", on_click=ver_demo, width="stretch",
                  icon=":material/visibility:")


def _form_entrar() -> None:
    with st.form("login", border=False):
        email = st.text_input("E-mail")
        senha = st.text_input("Senha", type="password")
        if st.form_submit_button("Entrar", type="primary"):
            usuario, dados = auth.entrar(email, senha)
            if usuario:
                _logar(usuario, dados)
                st.rerun()
            st.error("E-mail ou senha incorretos.")


def _form_criar() -> None:
    with st.form("registro", border=False):
        c1, c2 = st.columns(2)
        nome = c1.text_input("Nome")
        email = c2.text_input("E-mail")
        tel = st.text_input("WhatsApp (com DDD)", placeholder="11 99999-0000")
        c3, c4 = st.columns(2)
        senha = c3.text_input("Senha", type="password", placeholder="mínimo 6 caracteres")
        senha2 = c4.text_input("Confirmar senha", type="password")
        exemplo = st.checkbox("Começar com dados de exemplo", value=True)
        consentimento = st.checkbox("Concordo em guardar os dados de saúde de quem cuido (LGPD)")
        if st.form_submit_button("Criar conta", type="primary"):
            if senha != senha2:
                st.error("As senhas não conferem.")
            elif not consentimento:
                st.error("Precisamos do seu consentimento para guardar dados de saúde.")
            else:
                usuario, erro = auth.registrar(nome, email, tel, senha, exemplo)
                if usuario:
                    _logar(usuario, auth.entrar(email, senha)[1])
                    st.rerun()
                st.error(erro)
