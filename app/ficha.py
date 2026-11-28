"""Ficha completa de uma pessoa cuidada: tudo num documento (.docx ou .md)."""

import io
from datetime import date

from docx import Document
from docx.shared import Pt, RGBColor

from app.estado import DIAS, DIAS_NOME
from app.guia import formatar_tel

FOREST = RGBColor(0x0F, 0x51, 0x32)


def _dias(dias: list[str]) -> str:
    if dias == DIAS:
        return "Todos os dias"
    if dias == DIAS[:5]:
        return "Segunda a sexta"
    return ", ".join(DIAS_NOME[d] for d in dias)


def secoes(dados: dict, p: dict) -> list[tuple[str, list[str]]]:
    rotina = sorted((r for r in dados["rotina"] if r["pessoa"] == p["id"]), key=lambda r: r["inicio"])
    base = [
        ("Condições de saúde", p["condicoes"] or ["Nenhuma informada"]),
        ("ALERGIAS", p["alergias"] or ["Nenhuma informada"]),
        ("Remédios", [f"{r['nome']}: {r['dose']}, {', '.join(r['horarios']) or 'só quando precisar'}. "
                      f"{r['como']}." for r in p["remedios"]] or ["Nenhum"]),
        ("Rotina semanal", [f"{_dias(r['dias'])}, {r['inicio']}–{r['fim']}: {r['titulo']}. {r['detalhes']}"
                            for r in rotina] or ["Sem itens"]),
        ("O que quem substitui precisa saber", p["cuidados"]),
    ]
    extras = [(s["titulo"], s["itens"]) for s in p.get("ficha", [])]
    contatos = [("Contatos", [f"{c['nome']}: {formatar_tel(c['telefone'])}" for c in p["contatos"]]
                 + [f"{dados['cuidadora']['nome']} (cuidadora): {formatar_tel(dados['cuidadora']['telefone'])}",
                    "Emergência: SAMU 192"])]
    return extras[:1] + base + extras[1:] + contatos


def _cabecalho(dados: dict, p: dict) -> tuple[str, str]:
    titulo = f"Ficha de cuidado: {p['nome']}"
    sub = (f"{p['relacao']} de {dados['cuidadora']['nome']} · {p['idade']} anos · "
           f"atualizada em {date.today():%d/%m/%Y}")
    return titulo, sub


AVISO = "Dados informados pela cuidadora. Não substitui orientação médica."


def markdown(dados: dict, p: dict) -> str:
    titulo, sub = _cabecalho(dados, p)
    partes = [f"# {titulo}", f"_{sub}_"]
    for nome, itens in secoes(dados, p):
        partes.append(f"## {nome}\n" + "\n".join(f"- {i}" for i in itens))
    partes.append(f"---\n_{AVISO}_")
    return "\n\n".join(partes)


def docx(dados: dict, p: dict) -> bytes:
    doc = Document()
    estilo = doc.styles["Normal"]
    estilo.font.name, estilo.font.size = "Calibri", Pt(11)
    titulo, sub = _cabecalho(dados, p)
    h = doc.add_heading(titulo, level=0)
    for run in h.runs:
        run.font.color.rgb = FOREST
    doc.add_paragraph(sub).runs[0].italic = True
    for nome, itens in secoes(dados, p):
        h = doc.add_heading(nome, level=1)
        for run in h.runs:
            run.font.color.rgb = RGBColor(0x8A, 0x2E, 0x16) if nome == "ALERGIAS" else FOREST
        for i in itens:
            doc.add_paragraph(i, style="List Bullet")
    rodape = doc.add_paragraph(AVISO)
    rodape.runs[0].italic, rodape.runs[0].font.size = True, Pt(9)
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()
