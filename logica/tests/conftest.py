import pytest

from contratos import Pessoa, Tarefa
from dados import carregar_falso


@pytest.fixture
def tarefas_quinta() -> list[Tarefa]:
    trabalho = Tarefa(
        id="trabalho_qui", titulo="Trabalho da Marina", pessoa_cuidada="Marina", de_quem="cuidadora",
        dia="qui", inicio="07:00", duracao_min=420, responsavel="marina",
    )
    extraidas = [Tarefa.de_dict(t) for t in carregar_falso("extrair_tarefas")["tarefas"]]
    return [trabalho, *extraidas]


@pytest.fixture
def pessoas() -> list[Pessoa]:
    return [
        Pessoa.de_dict(p)
        for p in [
            {"id": "joao", "nome": "João", "papel": "apoio",
             "disponibilidade": [{"dia": "qui", "inicio": "07:00", "fim": "12:00"}], "autorizacoes": []},
            {"id": "ana", "nome": "Ana", "papel": "apoio",
             "disponibilidade": [{"dia": "qui", "inicio": "11:00", "fim": "18:00"}],
             "autorizacoes": ["buscar_leo_qui"]},
            {"id": "carlos", "nome": "Carlos", "papel": "apoio",
             "disponibilidade": [{"dia": "qui", "inicio": "08:00", "fim": "18:00"}], "autorizacoes": []},
        ]
    ]


def por_id(tarefas: list[Tarefa], tarefa_id: str) -> Tarefa:
    return next(t for t in tarefas if t.id == tarefa_id)
