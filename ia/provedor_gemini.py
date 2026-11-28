"""Provedor alternativo: Google AI Studio (Gemini). TEMPORÁRIO, só para testes.

Por que existe: enquanto a equipe não tem a chave da Anthropic, dá para testar
os prompts com a chave gratuita do Google AI Studio (aistudio.google.com).
O padrão do projeto continua sendo o Claude; este arquivo só é usado com
IA_PROVEDOR=gemini.

Como usar (na raiz do repo, com o .venv ativo):
    export GEMINI_API_KEY="sua-chave"      # nunca no código
    IA_PROVEDOR=gemini python -m ia.teste_rapido
Precisa do pacote google-genai:  uv pip install --python .venv/bin/python google-genai

Os prompts (ia/prompts.py) e os formatos de resposta (ia/schemas.py) são os
mesmos do Claude, então o resultado do teste vale para os dois.

ATENÇÃO para a submissão: se a demo usar o Gemini, ele precisa ser declarado
no README/documento ("todas as APIs e modelos usados precisam ser declarados").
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
    (usado por ler_foto: imagem base64 + texto) vira partes do Gemini."""
    if isinstance(conteudo, str):
        return conteudo
    from google.genai import types

    partes = []
    for bloco in conteudo:
        if bloco["type"] == "image":
            src = bloco["source"]
            partes.append(types.Part.from_bytes(data=base64.b64decode(src["data"]), mime_type=src["media_type"]))
        elif bloco["type"] == "text":
            partes.append(bloco["text"])
    return partes


def chamar(sistema: str, conteudo, formato: type[M]) -> M:
    """Mesma ideia do _chamar do Claude: instrução + conteúdo -> resposta no formato pedido."""
    from google.genai import types

    r = _cliente_api().models.generate_content(
        model=MODELO_GEMINI,
        contents=_converter(conteudo),
        config=types.GenerateContentConfig(
            system_instruction=sistema,
            response_mime_type="application/json",
            response_schema=formato,  # o Gemini devolve JSON neste formato
        ),
    )
    if isinstance(r.parsed, formato):
        return r.parsed
    if not r.text:
        raise RuntimeError("Gemini devolveu resposta vazia (possível bloqueio de segurança)")
    return formato.model_validate_json(r.text)
