FRASES_DE_CRISE: list[str] = []

MENSAGEM_DE_APOIO = (
    "Você não está sozinha. Se estiver em sofrimento, ligue para o CVV no 188 (24 horas, gratuito). "
    "Em emergência, ligue para o SAMU no 192."
)


def sinal_de_crise(texto: str) -> bool:
    """Verdadeiro se o texto contiver uma frase da lista fixa. Sem IA."""
    raise NotImplementedError
