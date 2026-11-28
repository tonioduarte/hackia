import os

MODELO = os.getenv("IA_MODELO", "claude-opus-5-5")


def modo_falso() -> bool:
    return os.getenv("IA_FAKE") == "1"
