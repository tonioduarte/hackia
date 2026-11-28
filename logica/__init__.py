"""Regras no código. Dona: pessoa 3."""

from logica.carga import calcular_carga, detectar_choques
from logica.crise import MENSAGEM_DE_APOIO, sinal_de_crise
from logica.guia import guia_pronto
from logica.juntar import juntar_tarefas
from logica.pedidos import registrar_resposta
from logica.pessoas import pessoas_aptas

__all__ = [
    "MENSAGEM_DE_APOIO",
    "calcular_carga",
    "detectar_choques",
    "guia_pronto",
    "juntar_tarefas",
    "pessoas_aptas",
    "registrar_resposta",
    "sinal_de_crise",
]
