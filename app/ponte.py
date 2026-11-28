"""Ponte entre o estado das telas (app/estado.py) e as regras (logica/) e a IA (ia/).

As telas guardam a rotina no formato delas (um item com vários dias). Aqui ela
vira a lista de `Tarefa` de contratos.py, uma por dia, para as regras calcularem
o termômetro, os choques e quem pode assumir. Nada de conta é feito nas telas.
"""

from contratos import Carga, Guia, Janela, Lacuna, Pedido, Pessoa, Tarefa
from logica import calcular_carga, detectar_choques, pessoas_aptas, registrar_resposta, tarefa_com_crianca

from app.agenda import minutos
from app.estado import DIAS, pessoa

COM_ELA = {"so_dela", "aguardando", "sem_responsavel"}


def primeiro_nome(dados: dict) -> str:
    return dados["cuidadora"]["nome"].split()[0]


def _coberturas(dados: dict) -> dict:
    return dados.setdefault("coberturas", {})


def _coberta_por_substituicao(dados: dict, dia: str, ini: int, fim: int, pid: str) -> str | None:
    """Contato de uma substituição combinada que cobre a tarefa inteira, se houver."""
    for s in dados.get("substituicoes", []):
        if (s["dia"] == dia and pid in s["pessoas"]
                and minutos(s["inicio"]) <= ini and fim <= minutos(s["fim"])):
            return s["contato_id"]
    return None


def tarefas(dados: dict) -> list[Tarefa]:
    """Rotina + trabalho da cuidadora, uma `Tarefa` por dia."""
    lista: list[Tarefa] = []
    eu = primeiro_nome(dados)
    trab = dados["cuidadora"].get("trabalho")
    if trab:
        dur = minutos(trab["fim"]) - minutos(trab["inicio"])
        for d in trab["dias"]:
            lista.append(Tarefa(id=f"trabalho_{d}", titulo="Seu trabalho", pessoa_cuidada=eu,
                                de_quem="cuidadora", dia=d, inicio=trab["inicio"], duracao_min=dur,
                                responsavel="cuidadora", confirmada=True))
    # Compromissos da própria cuidadora (ex.: consulta dela). Ficam fora das horas
    # de cuidado; `adiada` entra no "autocuidado adiado" do termômetro.
    for c in dados["cuidadora"].get("compromissos", []):
        lista.append(Tarefa(id=c["id"], titulo=c["titulo"], pessoa_cuidada=eu, de_quem="cuidadora",
                            dia=c["dia"], inicio=c["inicio"],
                            duracao_min=max(minutos(c["fim"]) - minutos(c["inicio"]), 0),
                            adiada=c.get("adiada", False), responsavel="cuidadora", confirmada=True))
    cob = _coberturas(dados)
    for r in dados["rotina"]:
        p = pessoa(dados, r["pessoa"])
        if not p:
            continue
        ini, fim = minutos(r["inicio"]), minutos(r["fim"])
        for d in r["dias"]:
            tid = f"{r['id']}_{d}"
            t = Tarefa(id=tid, titulo=r["titulo"], pessoa_cuidada=p["nome"], de_quem="cuidadora", dia=d,
                       inicio=r["inicio"], duracao_min=max(fim - ini, 0),
                       informacoes=[r["detalhes"]] if r.get("detalhes") else [],
                       origem=r.get("detalhes", ""), confirmada=True)
            if tid in cob:
                t.status, t.responsavel = cob[tid]["status"], cob[tid].get("responsavel")
            elif quem := _coberta_por_substituicao(dados, d, ini, fim, r["pessoa"]):
                t.status, t.responsavel = "coberta", quem
            lista.append(t)
    return sorted(lista, key=lambda t: (DIAS.index(t.dia), t.inicio or ""))


def rede(dados: dict) -> list[Pessoa]:
    """Contatos de substituição como `Pessoa`, com janelas e autorizações.

    `autoriza` no contato é uma lista de pessoas cuidadas (ex.: ["leo"]): vira
    autorização para todas as tarefas daquela pessoa. Contato sem `janelas`
    nunca aparece como apto (não sabemos quando pode).
    """
    ids_por_pessoa: dict[str, list[str]] = {}
    for r in dados["rotina"]:
        ids_por_pessoa.setdefault(r["pessoa"], []).extend(f"{r['id']}_{d}" for d in r["dias"])
    return [
        Pessoa(id=c["id"], nome=c["nome"], papel="apoio",
               disponibilidade=[Janela(**j) for j in c.get("janelas", [])],
               autorizacoes=[tid for pid in c.get("autoriza", []) for tid in ids_por_pessoa.get(pid, [])])
        for c in dados["contatos"]
    ]


def carga(dados: dict) -> tuple[Carga, list[tuple[str, str]]]:
    ts = tarefas(dados)
    eu = primeiro_nome(dados)
    return calcular_carga(ts, cuidadora=eu), detectar_choques(ts, cuidadora=eu)


def pendentes(dados: dict) -> list[Tarefa]:
    """Tarefas de cuidado que ainda estão com a cuidadora."""
    eu = primeiro_nome(dados).casefold()
    return [t for t in tarefas(dados) if t.pessoa_cuidada.casefold() != eu and t.status in COM_ELA]


def aptas(dados: dict, tarefa: Tarefa) -> list[Pessoa]:
    return pessoas_aptas(tarefa, rede(dados))


def responder_pedido(dados: dict, tarefa: Tarefa, pessoa_id: str, resposta: str) -> None:
    """Grava a resposta (aceito, recusado, pendente) usando as regras."""
    pedido = Pedido(id=f"pedido_{tarefa.id}_{pessoa_id}", tarefa_id=tarefa.id, pessoa_id=pessoa_id,
                    mensagem="", aprovado=True)
    nova = next(t for t in registrar_resposta(pedido, resposta, [tarefa]) if t.id == tarefa.id)
    _coberturas(dados)[tarefa.id] = {"status": nova.status, "responsavel": nova.responsavel}


def impedimentos(dados: dict, sub: dict) -> tuple[list[str], bool]:
    """Tarefas do período que o contato não pode assumir, pelas regras.

    Devolve (avisos, sem_autorizacao). Só a falta de autorização para tarefa com criança
    trava o envio; falta de horário só avisa (contato novo não tem janelas cadastradas).
    """
    nomes = {p["nome"] for p in dados["pessoas"] if p["id"] in sub["pessoas"]}
    contato = next((p for p in rede(dados) if p.id == sub["contato_id"]), None)
    a, b = minutos(sub["inicio"]), minutos(sub["fim"])
    avisos, sem_autorizacao = [], False
    for t in tarefas(dados):
        if t.dia != sub["dia"] or t.pessoa_cuidada not in nomes or not t.inicio:
            continue
        if not (minutos(t.inicio) < b and minutos(t.inicio) + t.duracao_min > a):
            continue
        if sub["contato_id"] in [p.id for p in aptas(dados, t)]:
            continue
        if tarefa_com_crianca(t) and (contato is None or t.id not in contato.autorizacoes):
            sem_autorizacao = True
            motivo = "não tem autorização (criança)"
        else:
            motivo = "não está livre nesse horário"
        avisos.append(f"{t.inicio} {t.titulo} ({t.pessoa_cuidada}): {motivo}")
    return avisos, sem_autorizacao


def guia_da_substituicao(sub: dict, texto: str) -> Guia:
    """O guia de texto das telas no formato que o substituto simulado lê."""
    passos = [linha.strip("• ").strip() for linha in texto.splitlines() if linha.strip()]
    lacunas = [Lacuna(pergunta=lac["pergunta"], resposta=lac.get("resposta", ""))
               for lac in sub.get("lacunas") or []]
    return Guia(tarefa_id=sub["id"], pessoa_id=sub["contato_id"],
                janela=Janela(sub["dia"], sub["inicio"], sub["fim"]), passos=passos, lacunas=lacunas)
