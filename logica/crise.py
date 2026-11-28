import re
import unicodedata

# Frases que indicam sofrimento intenso ou risco. Lista fixa, sem IA: se alguma
# aparecer no check-in, a tela para a conversa e mostra MENSAGEM_DE_APOIO.
# Escritas sem acento e em minúsculas; o texto recebido é normalizado igual.
FRASES_DE_CRISE: list[str] = [
    "nao aguento mais",
    "nao suporto mais",
    "quero morrer",
    "vontade de morrer",
    "queria morrer",
    "queria sumir",
    "quero sumir",
    "me matar",
    "tirar minha vida",
    "tirar a minha vida",
    "acabar com tudo",
    "acabar com a minha vida",
    "nao quero mais viver",
    "nao vale a pena viver",
    "melhor se eu nao existisse",
    "melhor sem mim",
    "me machucar",
    "nao vejo saida",
]

MENSAGEM_DE_APOIO = (
    "Você não está sozinha. Se estiver em sofrimento, ligue para o CVV no 188 (24 horas, gratuito). "
    "Em emergência, ligue para o SAMU no 192."
)


def _normalizar(texto: str) -> str:
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return " " + re.sub(r"[^a-z0-9]+", " ", sem_acento.lower()).strip() + " "


def sinal_de_crise(texto: str) -> bool:
    """Verdadeiro se o texto contiver uma frase da lista fixa. Sem IA."""
    normalizado = _normalizar(texto)
    return any(f" {frase} " in normalizado for frase in FRASES_DE_CRISE)
