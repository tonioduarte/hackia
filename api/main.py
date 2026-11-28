"""API do app cuidAI (Flutter). Sem banco: o app manda os dados da cuidadora a cada chamada.

Reaproveita as regras de logica/, a IA de ia/ e o guia de app/. Rodar com:
    IA_FAKE=1 uvicorn api.main:app --host 0.0.0.0 --port 8000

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
from ia import extrair_tarefas, funcoes as ia_funcoes, modo_falso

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


@api.post("/extrair")
def extrair(req: Relato) -> dict:
    """Relato -> itens de rotina. Usa a IA; sem IA (modo falso, sem chave ou falha), o leitor simples."""
    demo = {p["id"] for p in req.dados["pessoas"]} == {p["id"] for p in DEMO["pessoas"]}
    avisos = len(ia_funcoes.avisos)
    ex = None if modo_falso() else extrair_tarefas(_contexto(req.dados) + req.relato)
    if ex is None or (len(ia_funcoes.avisos) > avisos and not demo):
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
    itens = []
    for t in ex.tarefas:
        pid = _id_pessoa(req.dados, t.pessoa_cuidada)
        if not pid or t.dia not in DIAS or not t.inicio or not re.fullmatch(r"\d\d:\d\d", t.inicio):
            continue
        itens.append({
            "id": t.id,
            "pessoa": pid,
            "titulo": t.titulo,
            "dias": [t.dia],
            "inicio": t.inicio,
            "fim": hhmm(minutos(t.inicio) + max(t.duracao_min, 15)),
            "detalhes": "; ".join(t.informacoes),
            "origem": t.origem,
        })
    return {"itens": itens, "perguntas": ex.perguntas, "fonte": "ia"}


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
