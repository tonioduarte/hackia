import os

# Modelo e esforço podem ser trocados sem mexer no código:
#   IA_MODELO=claude-opus-5-5  (padrão)
#   IA_ESFORCO=low | medium | high   (low = respostas mais rápidas na demo)
MODELO = os.getenv("IA_MODELO", "claude-opus-5-5")
ESFORCO = os.getenv("IA_ESFORCO", "low")

# Provedor da IA. Padrão: Claude. "gemini" é TEMPORÁRIO, para testar os prompts
# com a chave do Google AI Studio enquanto não há chave da Anthropic
# (ver ia/provedor_gemini.py). Ex.: IA_PROVEDOR=gemini GEMINI_API_KEY=...
PROVEDOR = os.getenv("IA_PROVEDOR", "claude")
MODELO_GEMINI = os.getenv("IA_MODELO_GEMINI", "gemini-3.5-flash-lite")  # o mais rápido e estável nos testes de 28/11


def modo_falso() -> bool:
    return os.getenv("IA_FAKE") == "1"
