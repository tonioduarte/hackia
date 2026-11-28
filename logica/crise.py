import re
import unicodedata

# Dois níveis, em listas fixas, sem IA. Frases escritas sem acento e em
# minúsculas; o texto recebido é normalizado do mesmo jeito.
#
# Crise: risco claro. A tela PARA o check-in e mostra MENSAGEM_DE_APOIO.
FRASES_DE_CRISE: list[str] = [
    "quero morrer",
    "vontade de morrer",
    "queria morrer",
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

# Desabafo: cansaço comum de quem cuida. A tela mostra MENSAGEM_DE_DESABAFO
# e o check-in CONTINUA.
FRASES_DE_DESABAFO: list[str] = [
    "nao aguento mais",
    "nao suporto mais",
    "to exausta",
    "estou exausta",
    "to esgotada",
    "estou esgotada",
    "queria sumir",
    "quero sumir",
]

MENSAGEM_DE_APOIO = (
    "Você não está sozinha. Se estiver em sofrimento, ligue para o CVV no 188 (24 horas, gratuito). "
    "Em emergência, ligue para o SAMU no 192."
)

MENSAGEM_DE_DESABAFO = (
    "Parece uma semana pesada. Se quiser conversar com alguém, o CVV atende 24 horas pelo 188, de graça."
)


def _normalizar(texto: str) -> str:
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return " " + re.sub(r"[^a-z0-9]+", " ", sem_acento.lower()).strip() + " "


def _contem(texto: str, frases: list[str]) -> bool:
    normalizado = _normalizar(texto)
    return any(f" {frase} " in normalizado for frase in frases)


def sinal_de_crise(texto: str) -> bool:
    """Verdadeiro se o texto contiver uma frase de risco claro. Sem IA.

    A tela para o check-in e mostra MENSAGEM_DE_APOIO.
    """
    return _contem(texto, FRASES_DE_CRISE)


def sinal_de_desabafo(texto: str) -> bool:
    """Verdadeiro para cansaço comum ("não aguento mais"), sem risco claro. Sem IA.

    A tela mostra MENSAGEM_DE_DESABAFO e o check-in continua.
    """
    return not sinal_de_crise(texto) and _contem(texto, FRASES_DE_DESABAFO)
