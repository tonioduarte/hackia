"""Funções da IA. Dona: pessoa 1.

Cada função devolve os tipos de contratos.py. Com IA_FAKE=1, ou se a API
falhar, a resposta vem de dados/falso/<nome da função>.json.

Como funciona uma chamada:
1. `_chamar` manda a instrução (ia/prompts.py) e o conteúdo para o Claude,
   pedindo a resposta no formato de ia/schemas.py (saída estruturada).
2. A função converte a resposta para o dict do contrato.
3. `_responder` decide: modo falso, IA real, ou volta para o falso se der erro
   (sem chave, sem internet, recusa do modelo...). O motivo fica em `avisos`,
   para a tela mostrar à banca (caso 12 do plano).
"""

import base64
import re
import unicodedata
from collections.abc import Callable
from dataclasses import asdict
from typing import TypeVar

from pydantic import BaseModel

from contratos import CheckIn, Extracao, Guia, Lacuna, Pedido, Pessoa, Tarefa
from dados import carregar_falso
from ia import prompts, schemas
from ia.config import ESFORCO, LIMITE_SUBSTITUTO_S, MODELO, MODELO_GEMINI_SUBSTITUTO, PROVEDOR, modo_falso

avisos: list[str] = []

M = TypeVar("M", bound=BaseModel)

_cliente = None


def _cliente_api():
    # Criado só na primeira chamada real: assim o modo falso nem precisa de chave.
    global _cliente
    if _cliente is None:
        import anthropic

        _cliente = anthropic.Anthropic()  # lê ANTHROPIC_API_KEY do ambiente
    return _cliente


def _chamar(sistema: str, conteudo, formato: type[M], modelo_gemini: str | None = None,
            limite_s: int | None = None) -> M:
    """Uma chamada ao Claude com resposta validada no formato pedido.

    Com IA_PROVEDOR=gemini, a mesma chamada vai para o Gemini (temporário,
    só para testes sem chave da Anthropic; ver ia/provedor_gemini.py).
    """
    if PROVEDOR == "gemini":
        from ia import provedor_gemini

        return provedor_gemini.chamar(sistema, conteudo, formato, modelo_gemini, limite_s)
    r = _cliente_api().messages.parse(
        model=MODELO,
        max_tokens=16000,
        output_config={"effort": ESFORCO},
        system=sistema,
        messages=[{"role": "user", "content": conteudo}],
        output_format=formato,
    )
    if r.stop_reason == "refusal" or r.parsed_output is None:
        raise RuntimeError(f"resposta vazia (stop_reason={r.stop_reason})")
    return r.parsed_output


def _responder(nome: str, real: Callable[[], dict]) -> dict:
    if modo_falso():
        return carregar_falso(nome)
    try:
        return real()
    except Exception as erro:  # qualquer falha da IA: a demo não pode parar
        avisos.append(f"IA indisponível em {nome} ({type(erro).__name__}: {erro}); usando o modo falso.")
        return carregar_falso(nome)


def _json(obj) -> str:
    """Dataclass/lista -> texto JSON legível para colocar no prompt."""
    import json

    if isinstance(obj, list):  # lista de dataclasses ou de textos
        obj = [asdict(o) if hasattr(o, "__dataclass_fields__") else o for o in obj]
    elif hasattr(obj, "__dataclass_fields__"):
        obj = asdict(obj)
    return json.dumps(obj, ensure_ascii=False, indent=2)


def _contexto_familia() -> str:
    """Quem é quem, tirado de dados/cenario_marina.json, para a IA usar os
    mesmos nomes e ids do cenário ("meu pai" -> José; irmão -> "joao").
    Sem isso a IA devolve "Pai" e ids que não batem com as autorizações."""
    try:
        from dados import carregar_cenario

        c = carregar_cenario()
        cuidadora = next(p.nome for p in c.pessoas if p.papel == "cuidadora")
        apoio = ", ".join(f'{p.nome} (id "{p.id}")' for p in c.pessoas if p.papel == "apoio")
        exemplos = {}
        for t in c.tarefas:  # um exemplo de relato por pessoa cuidada
            if t.pessoa_cuidada != cuidadora and t.origem:
                exemplos.setdefault(t.pessoa_cuidada, t.origem)
        cuidados = "\n".join(f'- {nome}: "{origem}"' for nome, origem in exemplos.items())
        return (f"Cuidadora: {cuidadora}\nRede de apoio: {apoio}\n"
                f"Quem recebe cuidado (com um trecho de relato anterior):\n{cuidados}")
    except Exception:
        return "Cuidadora: Marina"


def _tarefas_do_cenario() -> set[tuple]:
    """(pessoa cuidada, dia, início) de cada tarefa com horário no cenário."""
    try:
        from dados import carregar_cenario

        return {(_slug(t.pessoa_cuidada), t.dia, t.inicio) for t in carregar_cenario().tarefas if t.inicio}
    except Exception:
        return set()


def _ids_conhecidos() -> set[str]:
    """Ids de tarefas citados no cenário: os das tarefas e os das autorizações."""
    try:
        from dados import carregar_cenario

        c = carregar_cenario()
        return {t.id for t in c.tarefas} | {a for p in c.pessoas for a in p.autorizacoes}
    except Exception:
        return set()


def _citada(pessoa, texto_relato: str) -> bool:
    """A pessoa aparece no relato? Compara o id e o primeiro nome, sem acento."""
    primeiro_nome = _slug(pessoa.nome).split("_")[0]
    palavras = set(texto_relato.split())
    return pessoa.id in palavras or primeiro_nome in palavras


# Palavras de perguntas sobre disponibilidade/autorização, que são das regras.
_SO_REGRAS = ("pode ajudar", "pode levar", "pode buscar", "vai poder", "consegue",
              "disponivel", "disponibilidade", "autoriza", "livre")


def _pergunta_das_regras(pergunta: str) -> bool:
    texto = _slug(pergunta).replace("_", " ")
    return any(chave in texto for chave in _SO_REGRAS)


def _slug(texto: str) -> str:
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "_", t).strip("_")


def _id(texto: str) -> str:
    """Id curto para tarefas: slug com no máximo 30 caracteres."""
    return _slug(texto)[:30]


# ---------------------------------------------------------------------------


def extrair_tarefas(relato: str) -> Extracao:
    """Relato -> tarefas (com o trecho de origem), pessoas e perguntas de esclarecimento."""

    def real() -> dict:
        # Vai junto quem é quem na família, para a IA usar os nomes e ids do
        # cenário (pessoa_cuidada "José", pessoas "joao"/"ana").
        r = _chamar(prompts.EXTRAIR, f"{_contexto_familia()}\n\nRelato de hoje:\n{relato}", schemas.ExtracaoIA)
        tarefas, usados = [], set()
        for t in r.tarefas:
            # id no padrão do cenário (ex.: "exame_jose_qui"), sugerido pela IA e
            # normalizado aqui; se vier vazio, monta a partir do título e do dia.
            base = _id(t.id) or _id(f"{t.titulo} {t.dia or ''}") or "tarefa"
            tid, n = base, 2
            while tid in usados:
                tid, n = f"{base}_{n}", n + 1
            usados.add(tid)
            tarefas.append({
                **t.model_dump(),
                "id": tid,
                "dia": t.dia or "",  # contrato pede str; vazio = perguntar
                "duracao_min": t.duracao_min or 0,  # 0 = não informado
                "confirmada": False, "adiada": False,
                "status": "so_dela", "responsavel": None,
            })
        # Tarefa repetida: o relato pode repetir algo que já está no cenário (o
        # trabalho de quinta). Se o cenário já tem tarefa com a mesma pessoa,
        # dia e horário, ela não entra de novo (senão os choques dobram).
        ja_tem = _tarefas_do_cenario()
        tarefas = [t for t in tarefas
                   if (_slug(t["pessoa_cuidada"]), t["dia"], t["inicio"]) not in ja_tem]

        # Ids conhecidos: a IA às vezes varia o nome ("escola_leo_qui" em vez de
        # "buscar_leo_qui") e a autorização da Ana deixa de valer. Se houver UM
        # id do cenário/autorizações com a mesma pessoa cuidada e o mesmo dia,
        # usamos esse id. Assim não dependemos do modelo acertar o padrão.
        conhecidos = _ids_conhecidos()
        for t in tarefas:
            if t["id"] in conhecidos or not t["dia"]:
                continue
            fim = f'_{_slug(t["pessoa_cuidada"])}_{t["dia"]}'
            mesmos = [k for k in conhecidos if k.endswith(fim)]
            outras = [o for o in tarefas if o is not t and o["dia"] == t["dia"]
                      and _slug(o["pessoa_cuidada"]) == _slug(t["pessoa_cuidada"])]
            if len(mesmos) == 1 and not outras and mesmos[0] not in usados:
                usados.discard(t["id"])
                t["id"] = mesmos[0]
                usados.add(t["id"])

        # Filtro 1 (Carlos): a IA às vezes lista gente do contexto da família que
        # nem aparece no relato. Fica só quem foi citado de fato no relato de hoje.
        texto = _slug(relato).replace("_", " ")
        citadas = [p for p in r.pessoas if _citada(p, texto)]
        ids = {p.id for p in citadas}
        for t in tarefas:
            t["quem_pode"] = [i for i in t["quem_pode"] if i in ids]
        pessoas = [{"id": p.id, "nome": p.nome, "papel": "apoio"} for p in citadas]
        # Filtro 2 (pergunta repetida): disponibilidade e autorização de quem ajuda
        # são dados do cenário e decididos em logica/; a IA não deve perguntar isso.
        perguntas = [q for q in r.perguntas if not _pergunta_das_regras(q)]
        return {"tarefas": tarefas, "pessoas": pessoas, "perguntas": perguntas}

    return Extracao.de_dict(_responder("extrair_tarefas", real))


def conduzir_checkin(checkin: CheckIn, tarefas: list[Tarefa]) -> str:
    """Respostas do check-in -> id da tarefa escolhida para delegar.

    A tela deve chamar logica.sinal_de_crise ANTES desta função.
    """

    def real() -> dict:
        entrada = f"Check-in:\n{_json(checkin.respostas)}\n\nTarefas:\n{_json(tarefas)}"
        r = _chamar(prompts.CHECKIN, entrada, schemas.EscolhaIA)
        if r.tarefa_id not in {t.id for t in tarefas}:
            raise ValueError(f"id fora da lista: {r.tarefa_id}")  # nunca confiar num id inventado
        return {"tarefa_escolhida": r.tarefa_id}

    return _responder("conduzir_checkin", real)["tarefa_escolhida"]


def escrever_pedido(tarefa: Tarefa, pessoa: Pessoa) -> Pedido:
    """Tarefa + pessoa apta -> mensagem curta com dia, hora, duração e sim ou não."""

    def real() -> dict:
        entrada = f"Tarefa:\n{_json(tarefa)}\n\nPara: {pessoa.nome}"
        r = _chamar(prompts.PEDIDO, entrada, schemas.MensagemIA)
        return {
            "id": f"pedido_{tarefa.id}_{pessoa.id}", "tarefa_id": tarefa.id,
            "pessoa_id": pessoa.id, "mensagem": r.mensagem,
            "aprovado": False, "resposta": "pendente",
        }

    return Pedido.de_dict(_responder("escrever_pedido", real))


def montar_guia(tarefa: Tarefa, pessoa: Pessoa) -> Guia:
    """Tarefa + o que a cuidadora informou -> passos, cuidados e checklist. Não inventa.

    As respostas às lacunas entram em `tarefa.informacoes` antes de remontar.
    """

    def real() -> dict:
        entrada = (
            f"Tarefa:\n{_json(tarefa)}\n\n"
            f"O que a cuidadora informou:\n{_json(tarefa.informacoes)}\n\n"
            f"Quem vai cobrir: {pessoa.nome}"
        )
        r = _chamar(prompts.GUIA, entrada, schemas.GuiaIA)
        if len(r.passos) < 3:
            # O gemini-3.5-flash-lite às vezes devolve só 1 ou 2 passos, mesmo o
            # prompt pedindo de 3 a 6. Tenta UMA vez de novo, lembrando a regra,
            # e fica com a resposta que tiver mais passos.
            r2 = _chamar(prompts.GUIA, entrada + "\n\nAtenção: escreva de 3 a 6 passos.", schemas.GuiaIA)
            if len(r2.passos) > len(r.passos):
                r = r2
        return {
            "tarefa_id": tarefa.id, "pessoa_id": pessoa.id,
            "janela": {"dia": tarefa.dia, "inicio": r.inicio, "fim": r.fim},
            "passos": r.passos,
            "cuidados": [c.model_dump() for c in r.cuidados],
            "checklist": r.checklist, "lacunas": [],
        }

    return Guia.de_dict(_responder("montar_guia", real))


def substituto_simulado(guia: Guia) -> list[Lacuna]:
    """Só o guia -> perguntas que travariam quem recebe."""

    def real() -> dict:
        # Só o guia: sem relato e sem ids internos, como uma pessoa real veria.
        g = asdict(guia)
        visivel = {k: g[k] for k in ("janela", "passos", "cuidados", "checklist", "lacunas")}
        # Modelo mais forte só aqui: é o momento principal da demo (ver ia/config.py).
        # Se ele estiver sobrecarregado, tenta o modelo padrão antes do modo falso.
        try:
            r = _chamar(prompts.SUBSTITUTO, _json(visivel), schemas.DuvidasIA,
                        MODELO_GEMINI_SUBSTITUTO, LIMITE_SUBSTITUTO_S)
        except Exception as erro:
            if PROVEDOR != "gemini":
                raise
            avisos.append(f"Substituto: {MODELO_GEMINI_SUBSTITUTO} indisponível ({type(erro).__name__}); "
                          "usando o modelo padrão.")
            r = _chamar(prompts.SUBSTITUTO, _json(visivel), schemas.DuvidasIA)
        return {"lacunas": [{"pergunta": p, "resposta": "", "fonte": "cuidadora"} for p in r.perguntas]}

    lacunas = _responder("substituto_simulado", real)["lacunas"]
    return [Lacuna(**{k: v for k, v in lac.items() if k != "se_tiver"})
            for lac in lacunas if _cabe_no_guia(lac, guia)]


def _cabe_no_guia(lacuna: dict, guia: Guia) -> bool:
    """Modo falso: uma pergunta com `se_tiver` só vale se o guia falar de uma dessas palavras."""
    palavras = lacuna.get("se_tiver")
    if not palavras:
        return True
    texto = _sem_acento(" ".join(guia.passos + guia.checklist + [c.texto for c in guia.cuidados]))
    return any(_sem_acento(p) in texto for p in palavras)


def _sem_acento(texto: str) -> str:
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()


def ler_foto(imagem: bytes) -> list[str]:
    """Foto de documento impresso -> informações extraídas. Só se der tempo."""

    def real() -> dict:
        tipo = "image/png" if imagem[:8] == b"\x89PNG\r\n\x1a\n" else "image/jpeg"
        conteudo = [
            {"type": "image", "source": {"type": "base64", "media_type": tipo,
                                         "data": base64.standard_b64encode(imagem).decode()}},
            {"type": "text", "text": "Extraia as instruções práticas deste documento."},
        ]
        return {"informacoes": _chamar(prompts.FOTO, conteudo, schemas.FotoIA).informacoes}

    return _responder("ler_foto", real)["informacoes"]


# Formatos que o Gemini aceita como áudio. O st.audio_input grava em WAV.
TIPOS_DE_AUDIO = {"audio/wav", "audio/x-wav", "audio/mp3", "audio/mpeg", "audio/ogg", "audio/webm",
                  "audio/aac", "audio/flac", "audio/m4a", "audio/mp4"}
LIMITE_AUDIO_BYTES = 18 * 1024 * 1024  # o Gemini aceita até ~20 MB por pedido com o áudio junto


def transcrever(audio: bytes, mime: str = "audio/wav") -> str:
    """Áudio da cuidadora -> texto literal, para ela conferir antes de organizar.

    Sempre usa o Gemini, porque a API do Claude não recebe áudio.
    Diferente das outras funções, NÃO cai no relato falso quando a IA falha:
    trocar a fala da pessoa por um texto de exemplo seria inventar o que ela
    disse. Na falha, devolve "" e registra o motivo em `avisos`; a tela pede
    para escrever. O relato falso só aparece com IA_FAKE=1.
    """
    if modo_falso():
        return carregar_falso("transcrever")["texto"]
    if not audio:
        return ""
    if mime not in TIPOS_DE_AUDIO:
        avisos.append(f"Transcrição: formato de áudio não aceito ({mime}).")
        return ""
    if len(audio) > LIMITE_AUDIO_BYTES:
        avisos.append("Transcrição: áudio longo demais. Grave até uns 2 minutos.")
        return ""
    try:
        from ia import provedor_gemini

        conteudo = [
            {"type": "audio", "source": {"type": "base64", "media_type": mime,
                                         "data": base64.standard_b64encode(audio).decode()}},
            {"type": "text", "text": "Transcreva este áudio."},
        ]
        return provedor_gemini.chamar(prompts.TRANSCREVER, conteudo, schemas.TranscricaoIA).texto.strip()
    except Exception as erro:  # sem chave, sem internet, limite do plano gratuito...
        avisos.append(f"Transcrição indisponível ({type(erro).__name__}: {erro}).")
        return ""
