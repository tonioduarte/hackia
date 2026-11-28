"""Contratos compartilhados entre ia/, logica/, app/ e dados/.

Donos: pessoas 1 e 3. Qualquer mudança só avisando no grupo.
Horários em "HH:MM"; dias como "seg", "ter", "qua", "qui", "sex", "sab", "dom".
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Literal

Papel = Literal["cuidadora", "apoio"]
DeQuem = Literal["cuidadora", "familiar"]
StatusTarefa = Literal["so_dela", "aguardando", "coberta", "sem_responsavel"]
RespostaPedido = Literal["pendente", "aceito", "recusado"]
FonteLacuna = Literal["cuidadora", "foto"]


@dataclass
class Janela:
    dia: str
    inicio: str
    fim: str


@dataclass
class Pessoa:
    id: str
    nome: str
    papel: Papel
    disponibilidade: list[Janela] = field(default_factory=list)
    autorizacoes: list[str] = field(default_factory=list)

    @classmethod
    def de_dict(cls, d: dict) -> Pessoa:
        return cls(**{**d, "disponibilidade": [Janela(**j) for j in d.get("disponibilidade", [])]})


@dataclass
class Tarefa:
    id: str
    titulo: str
    pessoa_cuidada: str
    de_quem: DeQuem
    dia: str
    inicio: str | None
    duracao_min: int
    informacoes: list[str] = field(default_factory=list)
    quem_pode: list[str] = field(default_factory=list)
    origem: str = ""
    confirmada: bool = False
    adiada: bool = False
    status: StatusTarefa = "so_dela"
    responsavel: str | None = None

    @classmethod
    def de_dict(cls, d: dict) -> Tarefa:
        return cls(**d)


@dataclass
class RespostaCheckIn:
    pergunta: str
    resposta: str


@dataclass
class CheckIn:
    respostas: list[RespostaCheckIn] = field(default_factory=list)
    tarefa_escolhida: str | None = None
    nota_semana: int | None = None

    @classmethod
    def de_dict(cls, d: dict) -> CheckIn:
        return cls(**{**d, "respostas": [RespostaCheckIn(**r) for r in d.get("respostas", [])]})


@dataclass
class Pedido:
    id: str
    tarefa_id: str
    pessoa_id: str
    mensagem: str
    aprovado: bool = False
    resposta: RespostaPedido = "pendente"

    @classmethod
    def de_dict(cls, d: dict) -> Pedido:
        return cls(**d)


@dataclass
class Lacuna:
    pergunta: str
    resposta: str = ""
    fonte: FonteLacuna = "cuidadora"

    @property
    def aberta(self) -> bool:
        return not self.resposta.strip()


@dataclass
class Cuidado:
    texto: str
    origem: str


@dataclass
class Guia:
    tarefa_id: str
    pessoa_id: str
    janela: Janela
    passos: list[str] = field(default_factory=list)
    cuidados: list[Cuidado] = field(default_factory=list)
    checklist: list[str] = field(default_factory=list)
    lacunas: list[Lacuna] = field(default_factory=list)

    @classmethod
    def de_dict(cls, d: dict) -> Guia:
        return cls(
            **{
                **d,
                "janela": Janela(**d["janela"]),
                "cuidados": [Cuidado(**c) for c in d.get("cuidados", [])],
                "lacunas": [Lacuna(**lac) for lac in d.get("lacunas", [])],
            }
        )


@dataclass
class Extracao:
    """Saída de ia.extrair_tarefas."""

    tarefas: list[Tarefa] = field(default_factory=list)
    pessoas: list[Pessoa] = field(default_factory=list)
    perguntas: list[str] = field(default_factory=list)

    @classmethod
    def de_dict(cls, d: dict) -> Extracao:
        return cls(
            tarefas=[Tarefa.de_dict(t) for t in d.get("tarefas", [])],
            pessoas=[Pessoa.de_dict(p) for p in d.get("pessoas", [])],
            perguntas=list(d.get("perguntas", [])),
        )


@dataclass
class Carga:
    """Saída de logica.calcular_carga."""

    horas_semana: float
    tarefas_so_dela: int
    total_tarefas: int
    choques: int
    autocuidado_adiado: int


@dataclass
class Cenario:
    """Saída de dados.carregar_cenario."""

    pessoas: list[Pessoa]
    tarefas: list[Tarefa]


def para_dict(obj) -> dict:
    return asdict(obj)
