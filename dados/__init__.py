"""Dados fictícios da demo. Dona: pessoa 4."""

import json
from pathlib import Path

from contratos import Cenario, Pessoa, Tarefa

PASTA = Path(__file__).parent


def carregar_cenario() -> Cenario:
    """Semana da Marina, igual em toda execução."""
    dados = json.loads((PASTA / "cenario_marina.json").read_text(encoding="utf-8"))
    return Cenario(
        pessoas=[Pessoa.de_dict(p) for p in dados["pessoas"]],
        tarefas=[Tarefa.de_dict(t) for t in dados["tarefas"]],
    )


def carregar_falso(nome: str) -> dict:
    """Resposta fixa do modo falso, de dados/falso/<nome>.json."""
    return json.loads((PASTA / "falso" / f"{nome}.json").read_text(encoding="utf-8"))
