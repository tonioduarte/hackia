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
from contratos import CheckIn, RespostaCheckIn, para_dict
from api import leitor, llm_local, transcricao
from ia import extrair_tarefas, funcoes as ia_funcoes, modo_falso
import ia
from logica import MENSAGEM_DE_APOIO, MENSAGEM_DE_DESABAFO, guia_pronto, sinal_de_crise, sinal_de_desabafo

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


# ---------------------------------------------------------------------------
# Pedir ajuda e Passar o bastão: as mesmas regras e a mesma IA das telas do
# Streamlit (app/paginas/pedir.py e substituicao.py), para o app Flutter.
# Toda resposta traz "avisos": quando a IA caiu no modo falso, o app deve
# mostrar isso na tela (a banca precisa saber).
# ---------------------------------------------------------------------------

PERGUNTA_CHECKIN = "O que mais pesa esta semana?"
SEM_NINGUEM_APTO = (
    "Ninguém da sua rede está livre e autorizado nesse horário. Você pode mudar o horário, se der, "
    "ou pedir a alguém de confiança que ainda não está na sua lista. Se a semana estiver pesada "
    "demais, a UBS e o CRAS do seu bairro podem orientar sobre apoio para quem cuida."
)
TODOS_RECUSARAM = (
    "Quem podia ajudar desta vez não conseguiu. A tarefa continua com você e fica em destaque "
    "para você decidir com calma: mudar o horário, pedir a outra pessoa ou deixar para outro dia."
)


class Checkin(ComDados):
    resposta: str


class PedidoReq(ComDados):
    tarefa_id: str
    pessoa_id: str


class RespostaPedidoReq(PedidoReq):
    resposta: str  # "aceito" | "recusado" | "pendente"


class LacunaReq(ComSubstituicao):
    indice: int
    resposta: str


def _avisos(desde: int) -> list[str]:
    return ia_funcoes.avisos[desde:]


def _tarefa(dados: dict, tid: str):
    t = next((t for t in ponte.tarefas(dados) if t.id == tid), None)
    if t is None:
        raise HTTPException(404, f"tarefa {tid} não encontrada")
    return t


def _pessoa_rede(dados: dict, pid: str):
    p = next((p for p in ponte.rede(dados) if p.id == pid), None)
    if p is None:
        raise HTTPException(404, f"contato {pid} não encontrado")
    return p


def _carga(dados: dict) -> dict:
    c, choques = ponte.carga(dados)
    return {**para_dict(c), "pares_de_choque": choques}


@api.post("/pendentes")
def pendentes(req: ComDados) -> dict:
    """Tarefas de cuidado que ainda estão com a cuidadora (candidatas a pedir ajuda)."""
    return {"tarefas": [para_dict(t) for t in ponte.pendentes(req.dados)]}


@api.post("/checkin")
def checkin(req: Checkin) -> dict:
    """Check-in -> tarefa a delegar (IA) + quem pode assumir (regras).

    Crise (regra fixa, sem IA): para e devolve só a mensagem de apoio.
    Desabafo: devolve a mensagem de apoio e continua.
    """
    if sinal_de_crise(req.resposta):
        return {"crise": True, "mensagem": MENSAGEM_DE_APOIO}
    n = len(ia_funcoes.avisos)
    desabafo = MENSAGEM_DE_DESABAFO if sinal_de_desabafo(req.resposta) else None
    candidatas = ponte.pendentes(req.dados)
    if not candidatas:
        return {"crise": False, "desabafo": desabafo, "tarefa": None, "aptas": [],
                "mensagem": "Nenhuma tarefa pendente com você esta semana.", "avisos": _avisos(n)}
    tid = ia.conduzir_checkin(CheckIn(respostas=[RespostaCheckIn(PERGUNTA_CHECKIN, req.resposta)]), candidatas)
    tarefa = next((t for t in candidatas if t.id == tid), None)
    if tarefa is None:
        # Id fora da lista (modo falso usa ids do cenário): a tarefa com mais
        # palavras em comum com a resposta, como em app/paginas/pedir.py.
        palavras = set(req.resposta.lower().split())
        tarefa = max(candidatas, key=lambda t: len(palavras & set(f"{t.titulo} {t.pessoa_cuidada}".lower().split())))
    aptas = ponte.aptas(req.dados, tarefa)
    return {"crise": False, "desabafo": desabafo, "tarefa": para_dict(tarefa),
            "aptas": [{"id": p.id, "nome": p.nome} for p in aptas],
            "mensagem": None if aptas else SEM_NINGUEM_APTO, "avisos": _avisos(n)}


@api.post("/pedido")
def pedido(req: PedidoReq) -> dict:
    """Mensagem do pedido escrita pela IA (a cuidadora pode editar) + link do WhatsApp."""
    n = len(ia_funcoes.avisos)
    tarefa, pessoa = _tarefa(req.dados, req.tarefa_id), _pessoa_rede(req.dados, req.pessoa_id)
    msg = ia.escrever_pedido(tarefa, pessoa).mensagem
    contato = next((c for c in req.dados["contatos"] if c["id"] == pessoa.id), {})
    return {"mensagem": msg, "whatsapp": guia.link_whatsapp(contato.get("telefone", ""), msg),
            "avisos": _avisos(n)}


@api.post("/responder_pedido")
def responder_pedido(req: RespostaPedidoReq) -> dict:
    """Aceito / recusado / pendente -> dados atualizados e termômetro recalculado (regras)."""
    if req.resposta not in ("aceito", "recusado", "pendente"):
        raise HTTPException(422, "resposta deve ser aceito, recusado ou pendente")
    dados = copy.deepcopy(req.dados)
    ponte.responder_pedido(dados, _tarefa(dados, req.tarefa_id), req.pessoa_id, req.resposta)
    return {"dados": dados, "carga": _carga(dados),
            "mensagem": TODOS_RECUSARAM if req.resposta == "recusado" else None}


def _estado_do_guia(dados: dict, sub: dict) -> dict:
    texto = guia.texto_guia(dados, sub)
    g = ponte.guia_da_substituicao(sub, texto)
    testado = sub.get("lacunas") is not None
    pronto = testado and guia_pronto(g)  # regra: só libera testado e sem lacuna aberta
    return {"sub": sub, "lacunas": sub.get("lacunas") or [], "testado": testado,
            "abertas": sum(lac.aberta for lac in g.lacunas), "pronto": pronto,
            "texto": texto if pronto else None,
            "whatsapp": guia.link_whatsapp(sub.get("telefone", ""), guia.mensagem_convite(dados, sub)) if pronto else None}


@api.post("/testar_guia")
def testar_guia(req: ComSubstituicao) -> dict:
    """O diferencial: a IA lê SÓ o guia, como quem vai cobrir, e devolve o que travaria.

    Mantém as lacunas já respondidas e acrescenta as novas. O envio só libera
    quando não sobra lacuna aberta (`pronto`; logica.guia_pronto).
    """
    n = len(ia_funcoes.avisos)
    sub = copy.deepcopy(req.sub)
    g = ponte.guia_da_substituicao(sub, guia.texto_guia(req.dados, sub))
    respondidas = [lac for lac in sub.get("lacunas") or [] if lac.get("resposta", "").strip()]
    ja = {r["pergunta"] for r in respondidas}
    novas = [{"pergunta": lac.pergunta, "resposta": ""} for lac in ia.substituto_simulado(g) if lac.pergunta not in ja]
    sub["lacunas"] = respondidas + novas
    return {**_estado_do_guia(req.dados, sub), "avisos": _avisos(n)}


@api.post("/responder_lacuna")
def responder_lacuna(req: LacunaReq) -> dict:
    """A cuidadora responde uma lacuna; quando não sobra nenhuma, vem o guia e o link do WhatsApp."""
    sub = copy.deepcopy(req.sub)
    lacunas = sub.get("lacunas") or []
    if not 0 <= req.indice < len(lacunas):
        raise HTTPException(404, "lacuna não encontrada")
    lacunas[req.indice]["resposta"] = req.resposta.strip()
    return _estado_do_guia(req.dados, sub)


app.include_router(api)
if WEB.is_dir():
    # Versão web do app Flutter (flutter build web), servida no mesmo endereço da API.
    app.mount("/", StaticFiles(directory=WEB, html=True), name="web")
