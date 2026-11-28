"""Funções da IA. Dona: pessoa 1.

Cada função devolve os tipos de contratos.py. Com IA_FAKE=1, ou se a API
falhar, a resposta vem de dados/falso/<nome da função>.json.
"""

from collections.abc import Callable

import anthropic

from contratos import CheckIn, Extracao, Guia, Lacuna, Pedido, Pessoa, Tarefa
from dados import carregar_falso
from ia.config import modo_falso

avisos: list[str] = []


def _responder(nome: str, real: Callable[[], dict]) -> dict:
    if modo_falso():
        return carregar_falso(nome)
    try:
        return real()
    except anthropic.APIError as erro:
        avisos.append(f"IA indisponível em {nome} ({type(erro).__name__}); usando o modo falso.")
        return carregar_falso(nome)


def extrair_tarefas(relato: str) -> Extracao:
    """Relato -> tarefas (com o trecho de origem), pessoas e perguntas de esclarecimento."""

    def real() -> dict:
        raise NotImplementedError

    return Extracao.de_dict(_responder("extrair_tarefas", real))


def conduzir_checkin(checkin: CheckIn, tarefas: list[Tarefa]) -> str:
    """Respostas do check-in -> id da tarefa escolhida para delegar."""

    def real() -> dict:
        raise NotImplementedError

    return _responder("conduzir_checkin", real)["tarefa_escolhida"]


def escrever_pedido(tarefa: Tarefa, pessoa: Pessoa) -> Pedido:
    """Tarefa + pessoa apta -> mensagem curta com dia, hora, duração e sim ou não."""

    def real() -> dict:
        raise NotImplementedError

    return Pedido.de_dict(_responder("escrever_pedido", real))


def montar_guia(tarefa: Tarefa, pessoa: Pessoa) -> Guia:
    """Tarefa + o que a cuidadora informou -> passos, cuidados e checklist. Não inventa."""

    def real() -> dict:
        raise NotImplementedError

    return Guia.de_dict(_responder("montar_guia", real))


def substituto_simulado(guia: Guia) -> list[Lacuna]:
    """Só o guia -> perguntas que travariam quem recebe."""

    def real() -> dict:
        raise NotImplementedError

    return [Lacuna(**lac) for lac in _responder("substituto_simulado", real)["lacunas"]]


def ler_foto(imagem: bytes) -> list[str]:
    """Foto de documento impresso -> informações extraídas. Só se der tempo."""

    def real() -> dict:
        raise NotImplementedError

    return _responder("ler_foto", real)["informacoes"]
