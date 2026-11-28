"""API do app cuidAI (Flutter). Sem banco: o app manda os dados da cuidadora a cada chamada.

Reaproveita as regras de logica/, a IA de ia/ e o guia de app/. Rodar com:
    GEMINI_API_KEY=... uvicorn api.main:app --host 0.0.0.0 --port 8000
Sem chave (ou com IA_FAKE=1), o relato é organizado pelo leitor + IA local gratuita (api/llm_local.py).

Rotas em /api; se existir mobile/build/web, o app web abre em /.
"""

import copy
import re
from pathlib import Path

from fastapi import APIRouter, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app import agenda, guia, ponte
from app.agenda import hhmm, minutos
from app.estado import DEMO, DIAS
from app.ficha import markdown as ficha_markdown
from contratos import para_dict
from api import leitor, llm_local, transcricao
from datetime import datetime, timedelta, timezone

from ia import funcoes as ia_funcoes, modo_falso, prompts, schemas

app = FastAPI(title="cuidAI API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
api = APIRouter(prefix="/api")
WEB = Path(__file__).resolve().parent.parent / "mobile" / "build" / "web"


class ComDados(BaseModel):
    dados: dict


class ComSubstituicao(ComDados):
    sub: dict


class Pergunta(ComSubstituicao):
    pergunta: str


class Relato(ComDados):
    relato: str


@api.get("/saude")
def saude() -> dict:
    return {"ok": True}


@api.get("/demo")
def demo() -> dict:
    return copy.deepcopy(DEMO)


@api.post("/carga")
def carga(req: ComDados) -> dict:
    c, choques = ponte.carga(req.dados)
    return {**para_dict(c), "lista_choques": [list(x) for x in choques]}


@api.post("/eventos")
def eventos(req: ComDados) -> list[dict]:
    return agenda.eventos(req.dados)


@api.post("/guia")
def montar_guia(req: ComSubstituicao) -> dict:
    texto = guia.mensagem_convite(req.dados, req.sub)
    return {"texto": texto, "whatsapp": guia.link_whatsapp(req.sub.get("telefone", ""), texto)}


@api.post("/perguntar")
def perguntar(req: Pergunta) -> dict:
    return {"resposta": guia.responder(req.dados, req.sub, req.pergunta)}


def _id_pessoa(dados: dict, nome: str) -> str | None:
    alvo = guia._norm(nome)
    return next((p["id"] for p in dados["pessoas"]
                 if guia._norm(p["nome"]) in alvo or alvo in guia._norm(p["nome"])), None)


def _contexto(dados: dict) -> str:
    quem = "; ".join(f"{p['nome']} ({p.get('relacao', '')}, {p.get('idade', '')} anos)" for p in dados["pessoas"])
    return f"Pessoas de quem eu cuido: {quem}.\n\n" if quem else ""


@api.post("/transcrever")
async def transcrever(audio: UploadFile = File(...)) -> dict:
    """Áudio gravado no app (webm/ogg/m4a/wav) -> texto em português."""
    try:
        return {"texto": transcricao.transcrever(await audio.read())}
    except transcricao.Indisponivel as e:
        raise HTTPException(503, str(e)) from e


def _palavras(titulo: str) -> set[str]:
    return {w for w in re.findall(r"[a-z]+", guia._norm(titulo)) if len(w) > 3}


NOMES_DIAS = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]


def _extrair_ia(dados: dict, relato: str) -> tuple[list[dict], list[str]]:
    """Relato falado -> itens, com a IA (Gemini). A IA interpreta; o código confere pessoa, dia e horário."""
    hoje = datetime.now(timezone(timedelta(hours=-3)))
    pessoas = "\n".join(f"- {p['nome']} ({p.get('relacao') or 'sem relação'}"
                        f"{', ' + str(p['idade']) + ' anos' if p.get('idade') else ''})" for p in dados["pessoas"])
    entrada = (f"Hoje é {NOMES_DIAS[hoje.weekday()]} ({DIAS[hoje.weekday()]}), {hoje:%d/%m/%Y}.\n"
               f"Cuidadora: {dados['cuidadora'].get('nome', '')}\nPessoas cuidadas:\n{pessoas}\n\n"
               f"Relato de hoje:\n{relato}")
    r = ia_funcoes._chamar(prompts.EXTRAIR + prompts.EXTRAIR_CONVERSA, entrada, schemas.ExtracaoIA)
    ja_tem = {(it["pessoa"], d, it["inicio"]): _palavras(it["titulo"])
              for it in dados.get("rotina", []) for d in it.get("dias", [])}
    cuidadora = guia._norm(dados["cuidadora"].get("nome", "") or "-").split()[0]
    perguntas, itens = list(r.perguntas), {}
    for t in r.tarefas:
        if guia._norm(t.pessoa_cuidada).split()[:1] == [cuidadora]:
            continue  # compromisso da própria cuidadora: já está no perfil
        pid = _id_pessoa(dados, t.pessoa_cuidada)
        if not pid:
            perguntas.append(f'De quem é "{t.titulo}"? Cadastre a pessoa ou cite o nome.')
            continue
        if t.dia not in DIAS or not t.inicio or not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", t.inicio):
            if not r.perguntas:
                perguntas.append(f'Qual o dia e o horário de "{t.titulo}"?')
            continue
        if ja_tem.get((pid, t.dia, t.inicio), set()) & _palavras(t.titulo):
            perguntas.append(f'"{t.titulo}" já está na sua rotina.')
            continue
        chave = (pid, guia._norm(t.titulo), t.inicio)
        if chave in itens:
            itens[chave]["dias"].append(t.dia)
            continue
        itens[chave] = {"id": f"ia_{len(itens)}", "pessoa": pid, "titulo": t.titulo, "dias": [t.dia],
                        "inicio": t.inicio, "fim": hhmm(minutos(t.inicio) + max(t.duracao_min or 60, 15)),
                        "detalhes": "; ".join(t.informacoes), "origem": t.origem}
    for it in itens.values():
        it["dias"] = [d for d in DIAS if d in it["dias"]]
    return list(itens.values()), list(dict.fromkeys(perguntas))


@api.post("/extrair")
def extrair(req: Relato) -> dict:
    """Relato -> itens de rotina. Usa a IA (Gemini); sem chave ou se falhar, o leitor + IA local gratuita."""
    if not req.dados["pessoas"]:
        return {"itens": [], "perguntas": ["Cadastre na aba Pessoas quem você cuida primeiro."], "fonte": "leitor"}
    if not modo_falso():
        try:
            itens, perguntas = _extrair_ia(req.dados, req.relato)
            return {"itens": itens, "perguntas": perguntas, "fonte": "ia"}
        except Exception as erro:  # sem chave, cota, rede: segue sem IA na nuvem
            ia_funcoes.avisos.append(f"extrair (app): {type(erro).__name__}; usando o leitor")
    itens, perguntas = leitor.ler(req.relato, req.dados["pessoas"])
    for it in itens:
        it["fim"] = hhmm(minutos(it["inicio"]) + 60)
    fonte = "leitor"
    if itens and llm_local.disponivel():
        try:
            itens, fonte = llm_local.refinar(itens), "ia_local"
        except (OSError, ValueError, KeyError):
            pass
    return {"itens": itens, "perguntas": perguntas, "fonte": fonte}


@api.post("/ics", response_class=PlainTextResponse)
def ics(req: ComDados) -> str:
    return agenda.exportar_ics(req.dados)


@api.post("/ficha/{pid}", response_class=PlainTextResponse)
def ficha(pid: str, req: ComDados) -> str:
    p = next((x for x in req.dados["pessoas"] if x["id"] == pid), None)
    return ficha_markdown(req.dados, p) if p else ""


app.include_router(api)
if WEB.is_dir():
    # Versão web do app Flutter (flutter build web), servida no mesmo endereço da API.
    app.mount("/", StaticFiles(directory=WEB, html=True), name="web")
