"""Leitor simples de relatos, sem IA: reserva para quando a IA não está disponível.

Acha dia, horário e pessoa em cada frase do relato. Não inventa: frase sem dia ou
sem horário vira pergunta para a cuidadora.
"""

import re
import unicodedata

DIAS = {"segunda": "seg", "terca": "ter", "quarta": "qua", "quinta": "qui", "sexta": "sex",
        "sabado": "sab", "domingo": "dom"}
RELACOES = {"mae": ["mae", "minha mae"], "pai": ["pai", "meu pai"], "filho": ["filho", "meu filho"],
            "filha": ["filha", "minha filha"], "avo": ["avo", "vovo"], "irmao": ["irmao"], "irma": ["irma"],
            "esposo": ["marido", "esposo"], "esposa": ["esposa", "mulher"], "tio": ["tio"], "tia": ["tia"],
            "sogro": ["sogro"], "sogra": ["sogra"], "neto": ["neto"], "neta": ["neta"]}
_HORA = re.compile(r"\b(?:as|a|para as|pras|ate as)?\s*(\d{1,2})(?:[:h](\d{2}))?\s*(?:h|hs|horas)?\s*"
                   r"(da manha|da tarde|da noite)?\b")


def _norm(t: str) -> str:
    return unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()


_NUMEROS = {"uma": 1, "um": 1, "duas": 2, "dois": 2, "tres": 3, "quatro": 4, "cinco": 5, "seis": 6, "sete": 7,
            "oito": 8, "nove": 9, "dez": 10, "onze": 11, "doze": 12}


def _hora(frase: str) -> str | None:
    f = _norm(frase)
    f = re.sub(r"\b(as|a|das|pras) (" + "|".join(_NUMEROS) + r")( e meia)?\b",
               lambda m: f"{m.group(1)} {_NUMEROS[m.group(2)]}" + (":30" if m.group(3) else "h"), f)
    if "meio-dia" in f or "meio dia" in f:
        return "12:00"
    for m in _HORA.finditer(f):
        trecho = m.group(0)
        if not re.search(r"h|:|as |da (manha|tarde|noite)", trecho):
            continue
        h, mi = int(m.group(1)), int(m.group(2) or 0)
        if m.group(3) in ("da tarde", "da noite") and h < 12:
            h += 12
        elif not m.group(3) and 1 <= h <= 6 and not m.group(2):
            h += 12  # "às quatro" no dia a dia é 16h; madrugada vem com "da manhã"
        if 0 <= h <= 23 and 0 <= mi <= 59:
            return f"{h:02d}:{mi:02d}"
    return None


def _dias(frase: str) -> list[str]:
    f = _norm(frase)
    if re.search(r"todo dia|todos os dias|diariamente", f):
        return list(DIAS.values())
    if re.search(r"dias uteis|dia de semana|durante a semana", f):
        return list(DIAS.values())[:5]
    return [d for nome, d in DIAS.items() if re.search(rf"\b{nome}", f)]


def _pessoa(frase: str, pessoas: list[dict]) -> dict | None:
    f = _norm(frase)
    for p in pessoas:
        if re.search(rf"\b{re.escape(_norm(p['nome']).split()[0])}\b", f):
            return p
    for p in pessoas:
        rel = _norm(p.get("relacao", "")).strip()
        for chave in RELACOES.get(rel, [rel] if rel else []):
            if re.search(rf"\b{chave}\b", f):
                return p
    return pessoas[0] if len(pessoas) == 1 else None


def _titulo(frase: str) -> str:
    t = re.sub(r"\b(n?[ao]s?|toda|todo|na|no|de|às|as)?\s*(segunda|terça|terca|quarta|quinta|sexta|sábado|sabado|domingo)"
               r"(-feira)?s?\b", "", frase, flags=re.I)
    t = re.sub(r"\b(às|as|a partir das|pras|para as)?\s*\d{1,2}([:h]\d{2})?\s*(h|hs|horas)?\b(\s*da (manhã|tarde|noite))?",
               "", t, flags=re.I)
    t = re.sub(r"\b(ao )?meio[- ]dia\b", "", t, flags=re.I)
    t = re.sub(r"\b(às|as|das|pras) (uma|duas|três|tres|quatro|cinco|seis|sete|oito|nove|dez|onze|doze)( e meia)?"
               r"(\s*da (manhã|tarde|noite))?\b", "", t, flags=re.I)
    t = re.sub(r"^(todo dia|todos os dias|diariamente)\s*", "", t.strip(), flags=re.I)
    t = re.sub(r"\s+([,.;])", r"\1", re.sub(r"\s{2,}", " ", t)).strip(" ,.;-")
    t = re.sub(r"\s+e\s*,", ",", t)
    t = re.sub(r"(\s+(e|de|da|do|no|na|ao|às|as))+$", "", t, flags=re.I)
    return (t[:1].upper() + t[1:])[:80] if t else frase[:80]


def _da_cuidadora(frase: str) -> bool:
    """"Eu trabalho das sete às duas" é da própria cuidadora, não tarefa de quem ela cuida."""
    return bool(re.search(r"\beu (trabalho|estou|to|tô|saio|entro|tenho|vou)\b", _norm(frase)))


def ler(relato: str, pessoas: list[dict]) -> tuple[list[dict], list[str]]:
    itens, perguntas, dia_anterior = [], [], []
    frases = [f.strip() for f in re.split(r"[.;!?\n]+|\s+e depois\s+|\s+depois\s+", relato) if len(f.strip()) > 3]
    for k, frase in enumerate(frases):
        dias, inicio, p = _dias(frase), _hora(frase), _pessoa(frase, pessoas)
        if not (dias or inicio):
            continue
        # "Quinta eu trabalho... Meu pai tem exame às oito": o dia dito antes vale para a frase seguinte.
        dias = dias or dia_anterior
        dia_anterior = dias
        if _da_cuidadora(frase):
            continue
        if not p:
            perguntas.append(f'De quem é "{frase}"? Cadastre a pessoa ou cite o nome dela.')
        elif not dias:
            perguntas.append(f'Em que dia é "{frase}"?')
        elif not inicio:
            perguntas.append(f'Que horas é "{frase}"?')
        else:
            itens.append({"id": f"leitor_{k}", "pessoa": p["id"], "titulo": _titulo(frase), "dias": dias,
                          "inicio": inicio, "detalhes": "", "origem": frase})
    return itens, perguntas
