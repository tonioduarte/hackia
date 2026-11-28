"""IA gratuita local (Ollama), sem chave de API, usada quando não há chave do Gemini/Anthropic.

O leitor (api/leitor.py) acha dia, horário e pessoa; a IA só escreve título e detalhes de cada item.
Modelo e endereço: OLLAMA_MODELO e OLLAMA_HOST.
"""

import json
import os
import urllib.request

MODELO = os.environ.get("OLLAMA_MODELO", "qwen2.5:3b")
HOST = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")

INSTRUCOES = """Você ajuda uma cuidadora brasileira a organizar a rotina.
Para cada trecho do relato, escreva:
- "titulo": curto (até 6 palavras), sem dia nem horário, começando pelo compromisso ou ação
  (ex.: "Dentista", "Natação", "Dar remédio da pressão").
- "detalhes": só instruções extras do trecho (jejum, levar exames, quem busca). Não repita dia, horário,
  pessoa nem o título. Se não houver nada extra, "".
Use só o que está no trecho. Responda na mesma ordem dos trechos.
"""

SCHEMA = {
    "type": "object",
    "properties": {"itens": {"type": "array", "items": {
        "type": "object",
        "properties": {"titulo": {"type": "string"}, "detalhes": {"type": "string"}},
        "required": ["titulo", "detalhes"],
    }}},
    "required": ["itens"],
}


def disponivel() -> bool:
    try:
        with urllib.request.urlopen(f"{HOST}/api/tags", timeout=2) as r:
            return any(m["name"].startswith(MODELO) for m in json.load(r).get("models", []))
    except OSError:
        return False


def refinar(itens: list[dict]) -> list[dict]:
    """Itens achados pelo leitor -> mesmos itens com título e detalhes escritos pela IA.
    Dia, horário e pessoa não passam pela IA. Lança OSError/ValueError se falhar."""
    trechos = "\n".join(f"{k + 1}. {i['origem']}" for k, i in enumerate(itens))
    corpo = {
        "model": MODELO,
        "stream": False,
        "keep_alive": "60m",
        "format": SCHEMA,
        "options": {"temperature": 0, "num_ctx": 2048},
        "messages": [{"role": "system", "content": INSTRUCOES}, {"role": "user", "content": f"Trechos:\n{trechos}"}],
    }
    req = urllib.request.Request(f"{HOST}/api/chat", data=json.dumps(corpo).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        saida = json.loads(json.load(r)["message"]["content"])["itens"]
    if len(saida) != len(itens):
        raise ValueError("IA devolveu outra quantidade de itens")
    return [{**i, "titulo": (o["titulo"].strip() or i["titulo"])[:80], "detalhes": _detalhes(o["detalhes"])}
            for i, o in zip(itens, saida)]


def _detalhes(texto: str) -> str:
    from api.leitor import _titulo
    limpo = _titulo(texto.strip()) if texto.strip() else ""
    return limpo if len(limpo.split()) >= 2 else ""
