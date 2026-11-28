"""Estilo Calm System (verde floresta, menta, marfim) e pequenos componentes HTML."""

import base64
from html import escape
from pathlib import Path

import streamlit as st

CSS = (Path(__file__).parent / "estilo.css").read_text(encoding="utf-8")
ILUSTRACAO = "data:image/png;base64," + base64.b64encode(
    (Path(__file__).parent / "assets" / "cuidado.png").read_bytes()).decode()


def marca(tamanho: str = "1.9rem") -> str:
    return f'<span class="qa-logo" style="font-size:{tamanho}">cuid<b>AI</b></span>'


TRANSICAO_JS = """<script>
(() => {
  if (window.__qaTransicao) return;
  window.__qaTransicao = true;
  let caminho = location.pathname;
  setInterval(() => {
    if (location.pathname === caminho) return;
    caminho = location.pathname;
    const bloco = document.querySelector('[data-testid="stMainBlockContainer"]');
    if (!bloco) return;
    bloco.classList.remove("qa-troca");
    void bloco.offsetWidth;
    bloco.classList.add("qa-troca");
    document.querySelector('[data-testid="stMain"]')?.scrollTo({top: 0, behavior: "smooth"});
  }, 120);
})();
</script>"""


def aplicar_estilo() -> None:
    st.html(f"<style>{CSS}</style>")
    st.html(TRANSICAO_JS, unsafe_allow_javascript=True)


def rotulo(numero: str, texto: str) -> None:
    st.html(f'<div class="qa-rotulo"><span>{escape(numero)}</span>{escape(texto)}</div>')


def titulo(texto: str, sub: str = "") -> None:
    st.html(f'<h1 class="qa-titulo">{escape(texto)}</h1>'
            + (f'<p class="qa-sub">{escape(sub)}</p>' if sub else ""))


def chips(itens: list[str], tipo: str = "") -> str:
    return "".join(f'<span class="qa-chip {tipo}">{escape(i)}</span>' for i in itens)


def numero(valor: str, legenda: str) -> str:
    return f'<div class="qa-num"><b>{escape(valor)}</b><span>{escape(legenda)}</span></div>'


def aviso_ok(titulo_: str, texto: str) -> None:
    st.html(f'<div class="qa-ok"><div class="qa-ok-ic">✓</div><div><b>{escape(titulo_)}</b>'
            f'<span>{escape(texto)}</span></div></div>')


def bolinha(cor: str) -> str:
    return f'<span class="qa-dot" style="background:{cor}"></span>'
