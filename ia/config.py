import os

# Modelo e esforço podem ser trocados sem mexer no código:
#   IA_MODELO=claude-opus-5-5  (padrão)
#   IA_ESFORCO=low | medium | high   (low = respostas mais rápidas na demo)
MODELO = os.getenv("IA_MODELO", "claude-opus-5-5")
ESFORCO = os.getenv("IA_ESFORCO", "low")

# Provedor da IA. Padrão: Gemini (Google AI Studio), porque é gratuito
# (decisão da equipe em 28/11). Para usar o Claude: IA_PROVEDOR=claude
# com ANTHROPIC_API_KEY. Ver ia/provedor_gemini.py.
PROVEDOR = os.getenv("IA_PROVEDOR", "gemini")
MODELO_GEMINI = os.getenv("IA_MODELO_GEMINI", "gemini-3.5-flash-lite")
# O substituto simulado é o diferencial da demo: usa um modelo mais forte.
# No teste de 28/11, o flash-lite deixou passar "qual laboratório?" num guia
# longo; o flash é mais lento (~10 s) mas mais atento. Trocar com
# IA_MODELO_GEMINI_SUBSTITUTO. Se o flash estiver sobrecarregado (503/504,
# comum em 28/11), desiste em LIMITE_SUBSTITUTO_S segundos e usa o
# MODELO_GEMINI (flash-lite) antes de cair no modo falso.
MODELO_GEMINI_SUBSTITUTO = os.getenv("IA_MODELO_GEMINI_SUBSTITUTO", "gemini-3.5-flash")
LIMITE_SUBSTITUTO_S = int(os.getenv("IA_LIMITE_SUBSTITUTO_S", "20"))  # o mais rápido e estável nos testes de 28/11


def modo_falso() -> bool:
    return os.getenv("IA_FAKE") == "1"
