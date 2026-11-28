"""Funções da IA. Dona: pessoa 1.

Cada função devolve os tipos de contratos.py. Com IA_FAKE=1, ou se a API
falhar, a resposta vem de dados/falso/<nome da função>.json.

Como funciona uma chamada:
1. `_chamar` manda a instrução (ia/prompts.py) e o conteúdo para o Claude,
   pedindo a resposta no formato de ia/schemas.py (saída estruturada).
2. A função converte a resposta para o dict do contrato.
3. `_responder` decide: modo falso, IA real, ou volta para o falso se der erro
   (sem chave, sem internet, recusa do modelo...). O motivo fica em `avisos`,
   para a tela mostrar à banca (caso 12 do plano).
"""

import base64
import re
import unicodedata
from collections.abc import Callable
from dataclasses import asdict
from typing import TypeVar

from pydantic import BaseModel

from contratos import CheckIn, Extracao, Guia, Lacuna, Pedido, Pessoa, Tarefa
from dados import carregar_falso
from ia import prompts, schemas
from ia.config import ESFORCO, MODELO, PROVEDOR, modo_falso

avisos: list[str] = []

M = TypeVar("M", bound=BaseModel)

_cliente = None


def _cliente_api():
    # Criado só na primeira chamada real: assim o modo falso nem precisa de chave.
    global _cliente
    if _cliente is None:
        import anthropic

        _cliente = anthropic.Anthropic()  # lê ANTHROPIC_API_KEY do ambiente
    return _cliente


def _chamar(sistema: str, conteudo, formato: type[M]) -> M:
    """Uma chamada ao Claude com resposta validada no formato pedido.

    Com IA_PROVEDOR=gemini, a mesma chamada vai para o Gemini (temporário,
    só para testes sem chave da Anthropic; ver ia/provedor_gemini.py).
    """
    if PROVEDOR == "gemini":
        from ia import provedor_gemini

        return provedor_gemini.chamar(sistema, conteudo, formato)
    r = _cliente_api().messages.parse(
        model=MODELO,
        max_tokens=16000,
        output_config={"effort": ESFORCO},
        system=sistema,
        messages=[{"role": "user", "content": conteudo}],
        output_format=formato,
    )
    if r.stop_reason == "refusal" or r.parsed_output is None:
        raise RuntimeError(f"resposta vazia (stop_reason={r.stop_reason})")
    return r.parsed_output


def _responder(nome: str, real: Callable[[], dict]) -> dict:
    if modo_falso():
        return carregar_falso(nome)
    try:
        return real()
    except Exception as erro:  # qualquer falha da IA: a demo não pode parar
        avisos.append(f"IA indisponível em {nome} ({type(erro).__name__}: {erro}); usando o modo falso.")
        return carregar_falso(nome)


def _json(obj) -> str:
    """Dataclass/lista -> texto JSON legível para colocar no prompt."""
    import json

    if isinstance(obj, list):  # lista de dataclasses ou de textos
        obj = [asdict(o) if hasattr(o, "__dataclass_fields__") else o for o in obj]
    elif hasattr(obj, "__dataclass_fields__"):
        obj = asdict(obj)
    return json.dumps(obj, ensure_ascii=False, indent=2)


def _slug(texto: str) -> str:
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "_", t).strip("_")[:30]


# ---------------------------------------------------------------------------


def extrair_tarefas(relato: str) -> Extracao:
    """Relato -> tarefas (com o trecho de origem), pessoas e perguntas de esclarecimento."""

    def real() -> dict:
        r = _chamar(prompts.EXTRAIR, relato, schemas.ExtracaoIA)
        tarefas, usados = [], set()
        for t in r.tarefas:
            # id legível e estável, ex.: "levar_jose_ao_exame_qui"
            base = _slug(f"{t.titulo} {t.dia or ''}") or "tarefa"
            tid, n = base, 2
            while tid in usados:
                tid, n = f"{base}_{n}", n + 1
            usados.add(tid)
            tarefas.append({
                **t.model_dump(),
                "id": tid,
                "dia": t.dia or "",  # contrato pede str; vazio = perguntar
                "duracao_min": t.duracao_min or 0,  # 0 = não informado
                "confirmada": False, "adiada": False,
                "status": "so_dela", "responsavel": None,
            })
        pessoas = [{"id": p.id, "nome": p.nome, "papel": "apoio"} for p in r.pessoas]
        return {"tarefas": tarefas, "pessoas": pessoas, "perguntas": r.perguntas}

    return Extracao.de_dict(_responder("extrair_tarefas", real))


def conduzir_checkin(checkin: CheckIn, tarefas: list[Tarefa]) -> str:
    """Respostas do check-in -> id da tarefa escolhida para delegar.

    A tela deve chamar logica.sinal_de_crise ANTES desta função.
    """

    def real() -> dict:
        entrada = f"Check-in:\n{_json(checkin.respostas)}\n\nTarefas:\n{_json(tarefas)}"
        r = _chamar(prompts.CHECKIN, entrada, schemas.EscolhaIA)
        if r.tarefa_id not in {t.id for t in tarefas}:
            raise ValueError(f"id fora da lista: {r.tarefa_id}")  # nunca confiar num id inventado
        return {"tarefa_escolhida": r.tarefa_id}

    return _responder("conduzir_checkin", real)["tarefa_escolhida"]


def escrever_pedido(tarefa: Tarefa, pessoa: Pessoa) -> Pedido:
    """Tarefa + pessoa apta -> mensagem curta com dia, hora, duração e sim ou não."""

    def real() -> dict:
        entrada = f"Tarefa:\n{_json(tarefa)}\n\nPara: {pessoa.nome}"
        r = _chamar(prompts.PEDIDO, entrada, schemas.MensagemIA)
        return {
            "id": f"pedido_{tarefa.id}_{pessoa.id}", "tarefa_id": tarefa.id,
            "pessoa_id": pessoa.id, "mensagem": r.mensagem,
            "aprovado": False, "resposta": "pendente",
        }

    return Pedido.de_dict(_responder("escrever_pedido", real))


def montar_guia(tarefa: Tarefa, pessoa: Pessoa) -> Guia:
    """Tarefa + o que a cuidadora informou -> passos, cuidados e checklist. Não inventa.

    As respostas às lacunas entram em `tarefa.informacoes` antes de remontar.
    """

    def real() -> dict:
        entrada = (
            f"Tarefa:\n{_json(tarefa)}\n\n"
            f"O que a cuidadora informou:\n{_json(tarefa.informacoes)}\n\n"
            f"Quem vai cobrir: {pessoa.nome}"
        )
        r = _chamar(prompts.GUIA, entrada, schemas.GuiaIA)
        return {
            "tarefa_id": tarefa.id, "pessoa_id": pessoa.id,
            "janela": {"dia": tarefa.dia, "inicio": r.inicio, "fim": r.fim},
            "passos": r.passos,
            "cuidados": [c.model_dump() for c in r.cuidados],
            "checklist": r.checklist, "lacunas": [],
        }

    return Guia.de_dict(_responder("montar_guia", real))


def substituto_simulado(guia: Guia) -> list[Lacuna]:
    """Só o guia -> perguntas que travariam quem recebe."""

    def real() -> dict:
        # Só o guia: sem relato e sem ids internos, como uma pessoa real veria.
        g = asdict(guia)
        visivel = {k: g[k] for k in ("janela", "passos", "cuidados", "checklist", "lacunas")}
        r = _chamar(prompts.SUBSTITUTO, _json(visivel), schemas.DuvidasIA)
        return {"lacunas": [{"pergunta": p, "resposta": "", "fonte": "cuidadora"} for p in r.perguntas]}

    return [Lacuna(**lac) for lac in _responder("substituto_simulado", real)["lacunas"]]


def ler_foto(imagem: bytes) -> list[str]:
    """Foto de documento impresso -> informações extraídas. Só se der tempo."""

    def real() -> dict:
        tipo = "image/png" if imagem[:8] == b"\x89PNG\r\n\x1a\n" else "image/jpeg"
        conteudo = [
            {"type": "image", "source": {"type": "base64", "media_type": tipo,
                                         "data": base64.standard_b64encode(imagem).decode()}},
            {"type": "text", "text": "Extraia as instruções práticas deste documento."},
        ]
        return {"informacoes": _chamar(prompts.FOTO, conteudo, schemas.FotoIA).informacoes}

    return _responder("ler_foto", real)["informacoes"]
