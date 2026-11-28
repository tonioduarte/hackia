"""Eventos da semana derivados do cadastro, grade visual e exportação .ics."""

from datetime import date, datetime, timedelta
from html import escape

from app.estado import DIAS, DIAS_NOME, pessoa


def minutos(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def hhmm(total: int) -> str:
    return f"{total // 60:02d}:{total % 60:02d}"


def eventos(dados: dict) -> list[dict]:
    """Rotina + remédios (agrupados por pessoa e horário), um evento por dia."""
    evs = []
    for r in dados["rotina"]:
        for d in r["dias"]:
            evs.append({"dia": d, "inicio": r["inicio"], "fim": r["fim"], "titulo": r["titulo"],
                        "pessoa": r["pessoa"], "tipo": "rotina", "detalhes": r.get("detalhes", "")})
    for p in dados["pessoas"]:
        por_hora: dict[str, list[dict]] = {}
        for rem in p["remedios"]:
            for h in rem["horarios"]:
                por_hora.setdefault(h, []).append(rem)
        for h, rems in por_hora.items():
            nomes = ", ".join(r["nome"].split(" ")[0] for r in rems)
            detalhes = "; ".join(f"{r['nome']}: {r['dose']} ({r['como']})" for r in rems)
            for d in DIAS:
                evs.append({"dia": d, "inicio": h, "fim": hhmm(minutos(h) + 20), "titulo": f"Remédios: {nomes}",
                            "pessoa": p["id"], "tipo": "remedio", "detalhes": detalhes})
    return sorted(evs, key=lambda e: (DIAS.index(e["dia"]), e["inicio"]))


def eventos_janela(dados: dict, dia: str, inicio: str, fim: str, pessoas_ids: list[str]) -> list[dict]:
    a, b = minutos(inicio), minutos(fim)
    return [e for e in eventos(dados) if e["dia"] == dia and e["pessoa"] in pessoas_ids
            and minutos(e["inicio"]) < b and minutos(e["fim"]) > a]


def _faixas(evs: list[dict]) -> None:
    """Distribui eventos sobrepostos lado a lado (campos lane e n)."""
    evs.sort(key=lambda e: (minutos(e["inicio"]), -minutos(e["fim"])))
    grupo, fim_grupo = [], -1

    def fechar(g):
        faixas: list[int] = []
        for e in g:
            ini = minutos(e["inicio"])
            for i, f in enumerate(faixas):
                if f <= ini:
                    e["lane"], faixas[i] = i, minutos(e["fim"])
                    break
            else:
                e["lane"] = len(faixas)
                faixas.append(minutos(e["fim"]))
        for e in g:
            e["n"] = len(faixas)

    for e in evs:
        if grupo and minutos(e["inicio"]) >= fim_grupo:
            fechar(grupo)
            grupo, fim_grupo = [], -1
        grupo.append(e)
        fim_grupo = max(fim_grupo, minutos(e["fim"]))
    if grupo:
        fechar(grupo)


def grade_html(dados: dict, dias: list[str], hora_ini: int = 6, hora_fim: int = 22, px_hora: int = 64,
               so: list[str] | None = None) -> str:
    altura = (hora_fim - hora_ini) * px_hora
    topo = lambda m: (m - hora_ini * 60) * px_hora / 60  # noqa: E731
    trab = dados["cuidadora"]["trabalho"]
    todos = [dict(e) for e in eventos(dados)]
    colunas = []
    for d in dias:
        evs = [e for e in todos if e["dia"] == d and (not so or e["pessoa"] in so)]
        _faixas(evs)
        blocos = []
        if d in trab["dias"]:
            t0, t1 = minutos(trab["inicio"]), minutos(trab["fim"])
            blocos.append(f'<div class="qa-trab" style="top:{topo(t0)}px;height:{topo(t1) - topo(t0)}px">'
                          f'<span>Seu trabalho</span></div>')
        for e in evs:
            p = pessoa(dados, e["pessoa"]) or {"nome": "?", "cor": "#999", "texto": "#fff"}
            m0, m1 = minutos(e["inicio"]), minutos(e["fim"])
            h = max(topo(m1) - topo(m0), 24)
            w = 100 / e["n"]
            classe = "qa-ev qa-rem" if e["tipo"] == "remedio" else "qa-ev"
            blocos.append(
                f'<div class="{classe}" title="{escape(e["detalhes"])}" style="top:{topo(m0)}px;height:{h}px;'
                f'left:calc({e["lane"] * w}% + 2px);width:calc({w}% - 4px);background:{p["cor"]};color:{p["texto"]}">'
                f'<b>{escape(e["titulo"])}</b><span>{e["inicio"]}–{e["fim"]} · {escape(p["nome"])}</span></div>')
        colunas.append(f'<div class="qa-dia" style="height:{altura}px;background-size:100% {px_hora}px">'
                       f'{"".join(blocos)}</div>')
    horas = "".join(f'<div style="top:{(h - hora_ini) * px_hora}px">{h:02d}:00</div>'
                    for h in range(hora_ini, hora_fim))
    cab = "".join(f"<div>{DIAS_NOME[d][:3] if len(dias) > 1 else DIAS_NOME[d]}</div>" for d in dias)
    return (f'<div class="qa-grade" style="--ndias:{len(dias)}">'
            f'<div class="qa-grade-in"><div class="qa-grade-cab"><div></div>{cab}</div>'
            f'<div class="qa-grade-corpo"><div class="qa-horas" style="height:{altura}px">{horas}</div>'
            f'{"".join(colunas)}</div></div></div>')


_BYDAY = {"seg": "MO", "ter": "TU", "qua": "WE", "qui": "TH", "sex": "FR", "sab": "SA", "dom": "SU"}


def _esc_ics(t: str) -> str:
    return t.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def exportar_ics(dados: dict, avisar_remedio_min: int = 10, avisar_compromisso_min: int = 60) -> str:
    """Rotina semanal recorrente com lembretes, pronta para importar no Google Agenda."""
    hoje = date.today()
    segunda = hoje - timedelta(days=hoje.weekday())
    agora = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    linhas = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Quem Assume//PT-BR", "CALSCALE:GREGORIAN",
              "X-WR-CALNAME:Rotina de cuidado (Quem Assume?)", "X-WR-TIMEZONE:America/Sao_Paulo"]
    vistos = set()
    for i, e in enumerate(eventos(dados)):
        chave = (e["titulo"], e["pessoa"], e["inicio"])
        if chave in vistos:
            continue
        vistos.add(chave)
        dias = sorted({x["dia"] for x in eventos(dados)
                       if (x["titulo"], x["pessoa"], x["inicio"]) == chave}, key=DIAS.index)
        d0 = segunda + timedelta(days=DIAS.index(dias[0]))
        p = pessoa(dados, e["pessoa"])
        minutos_aviso = avisar_remedio_min if e["tipo"] == "remedio" else avisar_compromisso_min
        linhas += [
            "BEGIN:VEVENT", f"UID:qa-{i}-{e['pessoa']}@quemassume", f"DTSTAMP:{agora}",
            f"DTSTART;TZID=America/Sao_Paulo:{d0:%Y%m%d}T{e['inicio'].replace(':', '')}00",
            f"DTEND;TZID=America/Sao_Paulo:{d0:%Y%m%d}T{e['fim'].replace(':', '')}00",
            f"RRULE:FREQ=WEEKLY;BYDAY={','.join(_BYDAY[d] for d in dias)}",
            f"SUMMARY:{_esc_ics(e['titulo'] + ' · ' + p['nome'])}",
            f"DESCRIPTION:{_esc_ics(e['detalhes'])}",
            "BEGIN:VALARM", "ACTION:DISPLAY", f"TRIGGER:-PT{minutos_aviso}M",
            f"DESCRIPTION:{_esc_ics(e['titulo'])}", "END:VALARM", "END:VEVENT",
        ]
    linhas.append("END:VCALENDAR")
    return "\r\n".join(linhas) + "\r\n"
