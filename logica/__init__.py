"""Regras no código. Dona: pessoa 3."""

from logica.carga import calcular_carga, detectar_choques
from logica.crise import MENSAGEM_DE_APOIO, MENSAGEM_DE_DESABAFO, sinal_de_crise, sinal_de_desabafo
from logica.guia import guia_pronto
from logica.juntar import juntar_tarefas
from logica.pedidos import registrar_resposta
from logica.pessoas import pessoas_aptas, tarefa_com_crianca

__all__ = [
    "MENSAGEM_DE_APOIO",
    "MENSAGEM_DE_DESABAFO",
    "calcular_carga",
    "detectar_choques",
    "guia_pronto",
    "juntar_tarefas",
    "pessoas_aptas",
    "registrar_resposta",
    "sinal_de_crise",
    "sinal_de_desabafo",
    "tarefa_com_crianca",
]
