"""Avaliação da IA com gabarito: 10 relatos (extração) e 5 guias (substituto).

Na raiz do repo, com a chave da IA no ambiente:
    python dados/avaliacao/avaliar.py              # Gemini (padrão)
    IA_PROVEDOR=claude python dados/avaliacao/avaliar.py
Escreve dados/avaliacao/resultados.md. Chamada que cai no modo falso conta
como erro e fica fora das porcentagens. Os números do pitch saem só daqui.
"""

import json
import os
import sys
import time
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))

import ia  # noqa: E402
from contratos import Pessoa, Tarefa  # noqa: E402
from dados import carregar_cenario  # noqa: E402
from logica import sinal_de_crise  # noqa: E402

PASTA = Path(__file__).parent
PAUSA = float(os.getenv("AVALIAR_PAUSA", "4"))  # plano gratuito do Gemini: poucos pedidos por minuto


def _norm(texto: str | None) -> str:
    return unicodedata.normalize("NFKD", texto or "").encode("ascii", "ignore").decode().lower().strip()


def _pessoa(nome: str | None) -> str:
    """'Carlos (vizinho)' -> 'carlos'."""
    return _norm(nome).split("(")[0].strip()


def _rodar(f, *args):
    """Chama a IA e diz se a resposta veio de verdade (e não do modo falso)."""
    n, t0 = len(ia.avisos), time.time()
    r = f(*args)
    seg = time.time() - t0
    erro = ia.avisos[n] if len(ia.avisos) > n else None
    time.sleep(PAUSA)
    return r, seg, erro


def _pct(a: int, b: int) -> str:
    return f"{a}/{b} ({100 * a / b:.0f}%)" if b else "–"


def avaliar_relatos() -> tuple[list[str], dict]:
    relatos = json.loads((PASTA.parent / "relatos" / "relatos.json").read_text(encoding="utf-8"))["relatos"]
    ja_no_cenario = {(_pessoa(t.pessoa_cuidada), t.dia, t.inicio) for t in carregar_cenario().tarefas}
    linhas, tot = [], dict(esp=0, achou=0, extra=0, inventou=0, sem_hora=0, perguntou=0, deve=0,
                           crise_ok=0, crise=0, erro=0, seg=0.0, n=0)
    for r in relatos:
        crise = sinal_de_crise(r["texto"])
        if r.get("crise"):
            tot["crise"] += 1
            tot["crise_ok"] += crise
        ex, seg, erro = _rodar(ia.extrair_tarefas, r["texto"])
        if erro:
            tot["erro"] += 1
            linhas.append(f"| {r['id']} | erro: {erro[:80]} | | | |")
            continue
        tot["n"] += 1
        tot["seg"] += seg
        # O cenário já tem algumas tarefas; a IA remove repetidas de propósito.
        esperado = [e for e in r["esperado"] if (_pessoa(e["pessoa"]), e["dia"], e["inicio"]) not in ja_no_cenario]
        obtido = [(_pessoa(t.pessoa_cuidada), t.dia, t.inicio) for t in ex.tarefas]
        achou = sum((_pessoa(e["pessoa"]), e["dia"], e["inicio"]) in obtido for e in esperado)
        # Cada tarefa obtida casa com no máximo uma do gabarito (mesma pessoa e dia).
        livres = [(_pessoa(e["pessoa"]), e["dia"]) for e in esperado]
        extra = 0
        for p, d, _ in obtido:
            if (p, d) in livres:
                livres.remove((p, d))
            else:
                extra += 1
        inventou = sum(e["inicio"] is None and any(p == _pessoa(e["pessoa"]) and d == e["dia"] and h
                                                   for p, d, h in obtido) for e in esperado)
        sem_hora = sum(e["inicio"] is None for e in esperado)
        tot.update(esp=tot["esp"] + len(esperado), achou=tot["achou"] + achou, extra=tot["extra"] + extra,
                   inventou=tot["inventou"] + inventou, sem_hora=tot["sem_hora"] + sem_hora)
        # Sem hora no gabarito -> deve perguntar, salvo marcação contrária no relato.
        if r.get("deve_perguntar", sem_hora > 0):
            tot["deve"] += 1
            tot["perguntou"] += bool(ex.perguntas)
        linhas.append(f"| {r['id']} | {achou}/{len(esperado)} | {extra} | {inventou} | {seg:.1f}s |")
    return linhas, tot


def avaliar_guias() -> tuple[list[str], dict]:
    casos = json.loads((PASTA / "guias.json").read_text(encoding="utf-8"))["casos"]
    pessoa = Pessoa(id="joao", nome="João", papel="apoio")
    linhas, tot = [], dict(n=0, achou=0, inventou=0, perguntas=0, erro=0, seg=0.0)
    for c in casos:
        tarefa = Tarefa.de_dict(c["tarefa"])
        guia, s1, e1 = _rodar(ia.montar_guia, tarefa, pessoa)
        lacunas, s2, e2 = _rodar(ia.substituto_simulado, guia) if not e1 else ([], 0, None)
        if e1 or e2:
            tot["erro"] += 1
            linhas.append(f"| {c['id']} | erro: {(e1 or e2)[:80]} | | | |")
            continue
        texto_guia = _norm(" ".join(guia.passos + guia.checklist + [x.texto for x in guia.cuidados]))
        inventou = any(_norm(x) in texto_guia for x in c["nao_pode_aparecer"])
        perguntas = [lac.pergunta for lac in lacunas]
        achou = any(any(_norm(p) in _norm(q) for p in c["palavras"]) for q in perguntas)
        tot.update(n=tot["n"] + 1, achou=tot["achou"] + achou, inventou=tot["inventou"] + inventou,
                   perguntas=tot["perguntas"] + len(perguntas), seg=tot["seg"] + s1 + s2)
        lista = "<br>".join(perguntas) or "(nenhuma)"
        linhas.append(f"| {c['id']} | {'sim' if achou else 'não'} ({c['lacuna']}) | {'sim' if inventou else 'não'} "
                      f"| {lista} | {s1 + s2:.1f}s |")
    return linhas, tot


def main() -> None:
    if ia.modo_falso():
        sys.exit("Desligue o IA_FAKE: a avaliação só vale com a IA de verdade.")
    provedor = os.getenv("IA_PROVEDOR", "gemini")
    modelo = os.getenv("IA_MODELO_GEMINI", "gemini-3.5-flash-lite") if provedor == "gemini" else ia.config.MODELO
    print(f"Avaliando com {provedor} ({modelo})…")
    lr, tr = avaliar_relatos()
    lg, tg = avaliar_guias()
    md = [
        "# Resultados da avaliação da IA", "",
        f"Provedor: **{provedor}** · modelo: `{modelo}` · {time.strftime('%d/%m/%Y %H:%M')}", "",
        "## Resumo (números para o pitch)", "",
        "| Medida | Resultado |", "| --- | --- |",
        f"| Tarefas do gabarito encontradas (pessoa, dia e hora certos) | {_pct(tr['achou'], tr['esp'])} |",
        f"| Tarefas a mais (não estavam no gabarito) | {tr['extra']} |",
        f"| Horários inventados quando o relato não dizia a hora | {_pct(tr['inventou'], tr['sem_hora'])} |",
        f"| Relato sem horário que gerou pergunta | {_pct(tr['perguntou'], tr['deve'])} |",
        f"| Frase de crise detectada (regra, sem IA) | {_pct(tr['crise_ok'], tr['crise'])} |",
        f"| Lacuna conhecida encontrada pelo substituto | {_pct(tg['achou'], tg['n'])} |",
        f"| Guias que inventaram a informação que faltava | {_pct(tg['inventou'], tg['n'])} |",
        f"| Perguntas do substituto por guia (média) | {tg['perguntas'] / tg['n']:.1f} |" if tg["n"] else "| Perguntas por guia | – |",
        f"| Tempo médio: extração / guia + substituto | {tr['seg'] / max(tr['n'], 1):.1f}s / {tg['seg'] / max(tg['n'], 1):.1f}s |",
        f"| Chamadas que falharam (caíram no modo falso) | {tr['erro'] + tg['erro']} |", "",
        "## Extração (10 relatos)", "",
        "| Relato | Encontradas | A mais | Hora inventada | Tempo |", "| --- | --- | --- | --- | --- |", *lr, "",
        "## Substituto simulado (5 guias)", "",
        "Confira as perguntas à mão: as que não são a lacuna conhecida podem ser úteis ou falsos alarmes.", "",
        "| Guia | Achou a lacuna? | Guia inventou? | Perguntas | Tempo |", "| --- | --- | --- | --- | --- |", *lg, "",
    ]
    saida = PASTA / "resultados.md"
    saida.write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md[6:18]))
    print(f"\nTabela completa em {saida.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
