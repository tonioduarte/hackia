import os

# Modelo e esforço podem ser trocados sem mexer no código:
#   IA_MODELO=claude-opus-5-5  (padrão)
#   IA_ESFORCO=low | medium | high   (low = respostas mais rápidas na demo)
MODELO = os.getenv("IA_MODELO", "claude-opus-5-5")
ESFORCO = os.getenv("IA_ESFORCO", "low")


def modo_falso() -> bool:
    return os.getenv("IA_FAKE") == "1"
