"""Formatos de resposta que pedimos ao Claude (saída estruturada).

São modelos Pydantic usados só dentro de ia/. O SDK da Anthropic garante que a
resposta vem neste formato; depois ia/funcoes.py converte para os dataclasses
de contratos.py, que é o que o resto do app usa.

Por que não usar contratos.py direto? Porque a IA não deve preencher campos
que são das regras ou da cuidadora (id, status, responsavel, confirmada...).
"""

from typing import Literal, Optional

from pydantic import BaseModel


class TarefaIA(BaseModel):
    # id curto no padrão do cenário (ex.: "exame_jose_qui"), para bater com
    # as autorizações de dados/cenario_marina.json (ex.: "buscar_leo_qui")
    id: str
    titulo: str
    pessoa_cuidada: str
    de_quem: Literal["cuidadora", "familiar"]
    dia: Optional[str]  # vazio = não estava no relato (vira pergunta)
    inicio: Optional[str]  # "HH:MM"
    duracao_min: Optional[int]
    informacoes: list[str]
    quem_pode: list[str]
    origem: str


class PessoaIA(BaseModel):
    id: str
    nome: str


class ExtracaoIA(BaseModel):
    tarefas: list[TarefaIA]
    pessoas: list[PessoaIA]
    perguntas: list[str]


class EscolhaIA(BaseModel):
    tarefa_id: str
    motivo: str  # útil para depurar; não aparece na tela


class MensagemIA(BaseModel):
    mensagem: str


class CuidadoIA(BaseModel):
    texto: str
    origem: str


class GuiaIA(BaseModel):
    inicio: str
    fim: str
    passos: list[str]
    cuidados: list[CuidadoIA]
    checklist: list[str]


class DuvidasIA(BaseModel):
    perguntas: list[str]


class FotoIA(BaseModel):
    informacoes: list[str]


class TranscricaoIA(BaseModel):
    texto: str
