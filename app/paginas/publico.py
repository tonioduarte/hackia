"""Telas públicas: início (apresentação) e acesso (login e cadastro)."""

import copy

import streamlit as st

from app import auth, ui
from app.estado import DEMO
from app.paginas import landing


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
    st.html(landing.CSS_PAGINA)
    with st.container(key="lp"):
        with st.container(key="lp_topo"):
            logo, links, b1, b2 = st.columns([2.2, 3.4, 1, 1.1], vertical_alignment="center")
            logo.html(ui.marca("2rem"))
            links.html(landing.NAV)
            b1.button("Entrar", on_click=ir, args=("entrar",), type="tertiary", key="topo_entrar")
            b2.button("Criar conta", on_click=ir, args=("criar",), type="primary", key="topo_criar")
        with st.container(key="lp_hero"):
            st.html(landing.HERO)
            _, c1, c2, _ = st.columns([1.7, 1, 1, 1.7])
            c1.button("Começar agora", on_click=ir, args=("criar",), type="primary", width="stretch",
                      key="hero_criar")
            c2.button("Ver demonstração", on_click=ver_demo, width="stretch", key="hero_demo",
                      icon=":material/play_circle:")
            st.html(landing.HERO_LINKS)
        st.html(landing.secoes())
        with st.container(key="lp_sobre"), st.container(key="lp_sobre_card"):
            esq, dir_ = st.columns([1, 1.15], gap="large", vertical_alignment="center")
            esq.html(landing.sobre_esquerda(ui.ILUSTRACAO))
            with dir_:
                st.html(landing.SOBRE_DIREITA)
                st.button("Criar minha conta", on_click=ir, args=("criar",), key="sobre_criar",
                          icon=":material/arrow_forward:", icon_position="right")
        st.html(landing.rodape(ui.marca("1.8rem")))


def _acesso(tela: str) -> None:
    st.html('<style>.stApp { background:var(--fundo-acesso) !important; } [data-testid="stHeader"] { background:transparent; }'
            '.block-container { max-width:1120px; padding-top:3.4rem; }</style>')
    with st.container(key="acesso_card"):
        lado, form = st.columns([1.12, 1], gap=None)
        lado.html(f'''<div class="qa-lado">
          <div>{ui.marca("2rem")}<p class="qa-lado-frase">Você não precisa cuidar sozinha.</p></div>
          <div class="qa-lado-arte"><img src="{ui.ILUSTRACAO}" alt="Cuidadora apoiando uma senhora sentada"></div>
          <div class="qa-lado-rodape">© 2026 cuidAI · Hack IA Brasil<br>Dados fictícios. Não substitui orientação médica.</div>
        </div>''')
        with form, st.container(key="acesso_form"):
            st.button("Voltar ao início", on_click=ir, args=("inicio",), type="tertiary",
                      icon=":material/arrow_back:", key="voltar")
            if tela == "entrar":
                st.html('<h1 class="qa-acesso-tit">Entrar</h1>')
                _form_entrar()
                st.html('<p class="qa-acesso-troca">Ainda não tem conta?</p>')
                st.button("Criar conta", on_click=ir, args=("criar",), type="tertiary", key="trocar")
            else:
                st.html('<h1 class="qa-acesso-tit">Criar conta</h1>')
                _form_criar()
                st.html('<p class="qa-acesso-troca">Já tem conta?</p>')
                st.button("Entrar", on_click=ir, args=("entrar",), type="tertiary", key="trocar")
            st.button("Ver a demonstração com a Marina", on_click=ver_demo, type="tertiary", key="demo_link")
            st.html('<p class="qa-acesso-ajuda">Precisa de ajuda agora? CVV 188 · SAMU 192</p>')


def _form_entrar() -> None:
    with st.form("login", border=False):
        email = st.text_input("E-mail")
        senha = st.text_input("Senha", type="password")
        if st.form_submit_button("Entrar", type="primary", width="stretch"):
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
        if st.form_submit_button("Criar conta", type="primary", width="stretch"):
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
