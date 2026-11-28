"""Provedor padrão da IA: Google AI Studio (Gemini).

Por que: a equipe decidiu em 28/11 usar o Gemini porque a chave do Google AI
Studio (aistudio.google.com/apikey) é gratuita. O Claude continua disponível
com IA_PROVEDOR=claude e ANTHROPIC_API_KEY (ver ia/funcoes.py, _chamar).

Como usar (na raiz do repo, com o .venv ativo):
    export GEMINI_API_KEY="sua-chave"      # nunca no código nem no grupo
    python -m ia.teste_rapido

Modelo: gemini-3.5-flash-lite (o mais rápido e estável nos testes de 28/11;
os 3.7/3.8 davam 503/504 por excesso de demanda). Trocar com IA_MODELO_GEMINI.
O plano gratuito tem limite de pedidos por minuto: erro 429 = esperar 1 minuto.

Os prompts (ia/prompts.py) e os formatos (ia/schemas.py) são os mesmos para os
dois provedores. Submissão: declarar o Gemini como modelo usado no README.
"""

import base64
from typing import TypeVar

from pydantic import BaseModel

from ia.config import MODELO_GEMINI

M = TypeVar("M", bound=BaseModel)

_cliente = None


def _cliente_api():
    # Criado só na primeira chamada; lê GEMINI_API_KEY (ou GOOGLE_API_KEY) do ambiente.
    global _cliente
    if _cliente is None:
        from google import genai
        from google.genai import types

        # Limite de 45 s e só 2 tentativas: se o Gemini estiver sobrecarregado
        # (erros 503/504 vistos em 28/11), a função cai logo no modo falso
        # em vez de travar a tela.
        _cliente = genai.Client(http_options=types.HttpOptions(
            timeout=45_000, retry_options=types.HttpRetryOptions(attempts=2)))
    return _cliente


def _converter(conteudo):
    """Texto passa direto. Lista de blocos no formato da Anthropic
    (ler_foto: imagem base64 + texto; transcrever: áudio base64 + texto)
    vira partes do Gemini."""
    if isinstance(conteudo, str):
        return conteudo
    from google.genai import types

    partes = []
    for bloco in conteudo:
        if bloco["type"] in ("image", "audio"):
            src = bloco["source"]
            partes.append(types.Part.from_bytes(data=base64.b64decode(src["data"]), mime_type=src["media_type"]))
        elif bloco["type"] == "text":
            partes.append(bloco["text"])
    return partes


def chamar(sistema: str, conteudo, formato: type[M], modelo: str | None = None,
           limite_s: int | None = None) -> M:
    """Mesma ideia do _chamar do Claude: instrução + conteúdo -> resposta no formato pedido.

    `modelo` troca o modelo só nesta chamada (o substituto simulado usa um mais forte).
    `limite_s` encurta o tempo máximo desta chamada, sem nova tentativa.
    """
    from google.genai import types

    r = _cliente_api().models.generate_content(
        model=modelo or MODELO_GEMINI,
        contents=_converter(conteudo),
        config=types.GenerateContentConfig(
            system_instruction=sistema,
            response_mime_type="application/json",
            response_schema=formato,  # o Gemini devolve JSON neste formato
            http_options=(types.HttpOptions(timeout=limite_s * 1000,
                                            retry_options=types.HttpRetryOptions(attempts=1))
                          if limite_s else None),
        ),
    )
    if isinstance(r.parsed, formato):
        return r.parsed
    if not r.text:
        raise RuntimeError("Gemini devolveu resposta vazia (possível bloqueio de segurança)")
    return formato.model_validate_json(r.text)
