"""API do app cuidAI (Flutter). Sem banco: o app manda os dados da cuidadora a cada chamada.

Reaproveita as regras de logica/, a IA de ia/ e o guia de app/. Rodar com:
    GEMINI_API_KEY=... uvicorn api.main:app --host 0.0.0.0 --port 8000
Sem chave (ou com IA_FAKE=1), o relato é organizado pelo leitor + IA local gratuita (api/llm_local.py).

Rotas em /api; se existir mobile/build/web, o app web abre em /.
"""

import copy
import re
from datetime import datetime, timedelta, timezone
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
import ia
from ia import funcoes as ia_funcoes, modo_falso, prompts, schemas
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
        tipo = audio.content_type or ""
        if not tipo.startswith("audio/"):
            ext = (audio.filename or "").rsplit(".", 1)[-1].lower()
            tipo = {"wav": "audio/wav", "m4a": "audio/mp4", "ogg": "audio/ogg", "mp3": "audio/mpeg"}.get(ext, "audio/webm")
        return {"texto": transcricao.transcrever(await audio.read(), tipo)}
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
               f"Cuidadora: {(dados.get('cuidadora') or {}).get('nome', '')}\nPessoas cuidadas:\n{pessoas}\n\n"
               f"Relato de hoje:\n{relato}")
    r = ia_funcoes._chamar(prompts.EXTRAIR + prompts.EXTRAIR_CONVERSA, entrada, schemas.ExtracaoIA)
    ja_tem = {(it["pessoa"], d, it["inicio"]): _palavras(it["titulo"])
              for it in dados.get("rotina", []) for d in it.get("dias", [])}
    cuidadora = guia._norm((dados.get("cuidadora") or {}).get("nome", "") or "-").split()[0]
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
    impedimentos, sem_autorizacao = ponte.impedimentos(dados, sub)
    # regra: só libera testado, sem lacuna aberta e sem tarefa com criança não autorizada
    pronto = testado and guia_pronto(g) and not sem_autorizacao
    return {"sub": sub, "lacunas": sub.get("lacunas") or [], "testado": testado,
            "abertas": sum(lac.aberta for lac in g.lacunas), "pronto": pronto,
            "impedimentos": impedimentos, "sem_autorizacao": sem_autorizacao,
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
