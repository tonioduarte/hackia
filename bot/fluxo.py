"""Chatbot do cuidAI no WhatsApp: o fluxo inteiro, sem depender do canal.

A Marina manda uma mensagem contando o que precisa. O bot:
1. entende a tarefa (IA: ia.extrair_tarefas / ia.conduzir_checkin);
2. escolhe quem pode, pelas regras (logica.pessoas_aptas), sem perguntar à Marina;
3. manda o pedido para essa pessoa (IA: ia.escrever_pedido), com "SIM ou NÃO";
4. se ela recusa, tenta a próxima apta; se ninguém pode, avisa a Marina;
5. se ela aceita, monta o guia (IA: ia.montar_guia) e o substituto simulado
   procura o que falta (IA: ia.substituto_simulado);
6. pergunta à Marina SÓ as lacunas, uma por vez;
7. quando não sobra lacuna (logica.guia_pronto), manda o guia e mostra à Marina
   o termômetro antes/depois (logica.calcular_carga).

A IA interpreta e escreve; quem decide a quem pedir são as regras (AGENTS.md).
O canal (Twilio ou console) só entrega e recebe texto: ver bot/whatsapp.py.
"""

from __future__ import annotations

import unicodedata
from collections.abc import Callable
from dataclasses import dataclass, field

import ia
from contratos import CheckIn, Guia, Pedido, Pessoa, RespostaCheckIn, Tarefa
from dados import carregar_cenario
from logica import (
    MENSAGEM_DE_APOIO,
    MENSAGEM_DE_DESABAFO,
    calcular_carga,
    guia_pronto,
    juntar_tarefas,
    pessoas_aptas,
    registrar_resposta,
    sinal_de_crise,
    sinal_de_desabafo,
)

# Textos fixos (sem IA), os mesmos combinados para as telas.
SEM_NINGUEM_APTO = (
    "Ninguém da sua rede está livre e autorizado nesse horário. Você pode mudar o horário, se der, "
    "ou pedir a alguém de confiança que ainda não está na sua lista. Se a semana estiver pesada "
    "demais, a UBS e o CRAS do seu bairro podem orientar sobre apoio para quem cuida."
)
TODOS_RECUSARAM = (
    "Quem podia ajudar desta vez não conseguiu. A tarefa continua com você e fica em destaque "
    "para você decidir com calma: mudar o horário, pedir a outra pessoa ou deixar para outro dia."
)
SE_TIVER_DUVIDA = (
    "Se tiver dúvida: não improvise com remédio, comida ou exame; na dúvida, espere. "
    "Fale com a Marina. Em emergência, SAMU 192."
)
AJUDA = (
    "Oi! Sou o assistente do cuidAI. Me conte o que você precisa, do seu jeito, por exemplo: "
    "\"quinta meu pai tem exame de sangue às oito, em jejum, e eu trabalho\". "
    "Eu vejo quem pode ajudar e já peço. Para recomeçar, mande \"reiniciar\"."
)

DIAS = {"seg": "segunda", "ter": "terça", "qua": "quarta", "qui": "quinta",
        "sex": "sexta", "sab": "sábado", "dom": "domingo"}


def _norm(texto: str) -> str:
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower().strip()


def _sim_ou_nao(texto: str) -> str | None:
    t = _norm(texto).strip(" .!?")
    if t in {"sim", "s", "pode", "posso", "consigo", "claro", "ok", "beleza", "bora", "aceito"} or t.startswith("sim"):
        return "aceito"
    if t in {"nao", "n", "nao posso", "nao consigo", "infelizmente nao"} or t.startswith("nao"):
        return "recusado"
    return None


def _quando(t: Tarefa) -> str:
    dia = DIAS.get(t.dia, t.dia)
    return f"{dia} às {t.inicio}" if t.inicio else dia


def _termometro(tarefas: list[Tarefa]) -> str:
    c = calcular_carga(tarefas)
    horas = f"{round(c.horas_semana, 1):g}".replace(".", ",")
    return (f"{horas} h de cuidado · {c.tarefas_so_dela} de {c.total_tarefas} só suas · "
            f"{c.choques} choque(s) com seus compromissos")


def texto_do_guia(guia: Guia, tarefa: Tarefa) -> str:
    titulo = tarefa.titulo[:1].lower() + tarefa.titulo[1:]  # "Levar José..." -> "levar José..."
    linhas = [f"Guia para {titulo} ({_quando(tarefa)}):"]
    linhas += [f"{i}. {p}" for i, p in enumerate(guia.passos, 1)]
    if guia.cuidados:
        linhas.append("Cuidados: " + "; ".join(c.texto for c in guia.cuidados))
    if guia.checklist:
        linhas.append("Levar/conferir: " + "; ".join(guia.checklist))
    respondidas = [lac for lac in guia.lacunas if not lac.aberta]
    if respondidas:
        linhas.append("Respostas da Marina:")
        linhas += [f"- {lac.pergunta} {lac.resposta}" for lac in respondidas]
    linhas.append(SE_TIVER_DUVIDA)
    return "\n".join(linhas)


@dataclass
class Conversa:
    """Estado de UM pedido em andamento. A demo tem uma família, então um só."""

    etapa: str = "livre"  # livre | aguardando_resposta | lacunas
    semana: list[Tarefa] = field(default_factory=list)
    tarefa: Tarefa | None = None
    candidatas: list[Pessoa] = field(default_factory=list)  # aptas ainda não perguntadas
    pessoa: Pessoa | None = None
    pedido: Pedido | None = None
    guia: Guia | None = None
    antes: str = ""


class Bot:
    """`enviar(papel, texto)` entrega a mensagem; papel é "marina", "joao", "ana"..."""

    def __init__(self, enviar: Callable[[str, str], None], contatos: set[str]):
        self.enviar = enviar
        self.contatos = contatos  # papéis com número configurado (só esses recebem pedido)
        self.cenario = carregar_cenario()
        self.c = Conversa()

    # ---- entrada ----------------------------------------------------------
    def receber(self, papel: str, texto: str) -> None:
        if _norm(texto) in {"reiniciar", "recomecar", "reset"}:
            self.c = Conversa()
            self.enviar(papel, "Recomecei. " + AJUDA if papel == "marina" else "Ok.")
            return
        if papel == "marina":
            self._da_marina(texto)
        elif self.c.etapa == "aguardando_resposta" and self.c.pessoa and papel == self.c.pessoa.id:
            self._resposta_do_pedido(texto)
        else:
            nome = next((p.nome for p in self.cenario.pessoas if p.id == papel), "")
            self.enviar(papel, f"Oi{', ' + nome if nome else ''}! Você está na rede de apoio da Marina. "
                               "Quando ela precisar, eu te mando o pedido por aqui.")

    # ---- Marina -----------------------------------------------------------
    def _da_marina(self, texto: str) -> None:
        if self.c.etapa == "lacunas":
            self._resposta_da_lacuna(texto)
            return
        if self.c.etapa == "aguardando_resposta":
            self.enviar("marina", f"Ainda estou esperando a resposta de {self.c.pessoa.nome}. "
                                  "Se quiser outro pedido, mande \"reiniciar\".")
            return
        if _norm(texto) in {"oi", "ola", "bom dia", "boa tarde", "boa noite", "ajuda", "menu"}:
            self.enviar("marina", AJUDA)
            return
        if sinal_de_crise(texto):  # regra fixa, sem IA: para tudo
            self.enviar("marina", MENSAGEM_DE_APOIO)
            return
        if sinal_de_desabafo(texto):
            self.enviar("marina", MENSAGEM_DE_DESABAFO)
        self._novo_pedido(texto)

    def _novo_pedido(self, relato: str) -> None:
        ex = ia.extrair_tarefas(relato)
        semana = juntar_tarefas(self.cenario.tarefas, ex.tarefas)
        candidatas = [t for t in ex.tarefas if t.pessoa_cuidada.casefold() != "marina" and t.dia]
        if not candidatas:
            pergunta = ex.perguntas[0] if ex.perguntas else "Para qual dia e horário você precisa de ajuda?"
            self.enviar("marina", f"Não consegui entender a tarefa. {pergunta}")
            return
        if len(candidatas) > 1:
            tid = ia.conduzir_checkin(CheckIn([RespostaCheckIn("O que mais pesa esta semana?", relato)]), candidatas)
            tarefa = next((t for t in candidatas if t.id == tid), candidatas[0])
        else:
            tarefa = candidatas[0]
        tarefa = next((t for t in semana if t.id == tarefa.id), tarefa)

        aptas = [p for p in pessoas_aptas(tarefa, self.cenario.pessoas) if p.id in self.contatos]
        self.c = Conversa(semana=semana, tarefa=tarefa, antes=_termometro(semana))
        self.enviar("marina", f"Entendi: {tarefa.titulo} ({_quando(tarefa)}).\nSua semana agora: {self.c.antes}.")
        if not aptas:
            self.enviar("marina", SEM_NINGUEM_APTO)
            self.c = Conversa()
            return
        self.c.candidatas = aptas
        self._pedir_ao_proximo()

    def _pedir_ao_proximo(self) -> None:
        c = self.c
        c.pessoa = c.candidatas.pop(0)
        c.pedido = ia.escrever_pedido(c.tarefa, c.pessoa)
        c.etapa = "aguardando_resposta"
        self.enviar(c.pessoa.id, f"{c.pedido.mensagem}\n\nResponda SIM ou NÃO.")
        self.enviar("marina", f"Pedi a {c.pessoa.nome}, que está livre e autorizado(a). "
                              "Te aviso quando responder.")

    # ---- pessoa da rede ---------------------------------------------------
    def _resposta_do_pedido(self, texto: str) -> None:
        c = self.c
        resposta = _sim_ou_nao(texto)
        if resposta is None:
            self.enviar(c.pessoa.id, "Não entendi. Você consegue? Responda SIM ou NÃO.")
            return
        c.semana = registrar_resposta(c.pedido, resposta, c.semana)
        if resposta == "recusado":
            self.enviar(c.pessoa.id, "Tudo bem, obrigado por responder!")
            if c.candidatas:
                self.enviar("marina", f"{c.pessoa.nome} não pode desta vez. Vou pedir à próxima pessoa.")
                self._pedir_ao_proximo()
            else:
                self.enviar("marina", f"{c.pessoa.nome} não pode desta vez. {TODOS_RECUSARAM}")
                self.c = Conversa()
            return
        self.enviar(c.pessoa.id, "Obrigado! Vou te mandar um guia com tudo o que precisa saber.")
        self.enviar("marina", f"{c.pessoa.nome} aceitou! Estou preparando o guia e testando se falta algo.")
        c.guia = ia.montar_guia(c.tarefa, c.pessoa)
        c.guia.lacunas = ia.substituto_simulado(c.guia)
        c.etapa = "lacunas"
        self._proxima_lacuna()

    # ---- lacunas do guia --------------------------------------------------
    def _proxima_lacuna(self) -> None:
        c = self.c
        aberta = next((lac for lac in c.guia.lacunas if lac.aberta), None)
        if aberta:
            self.enviar("marina", f"Antes de mandar o guia, {c.pessoa.nome} travaria aqui:\n"
                                  f"❓ {aberta.pergunta}\nMe responda e eu completo o guia.")
            return
        if not guia_pronto(c.guia):  # regra: só envia sem lacuna aberta
            return
        self.enviar(c.pessoa.id, texto_do_guia(c.guia, c.tarefa))
        self.enviar("marina", f"Guia enviado para {c.pessoa.nome}. ✅\n"
                              f"Antes: {c.antes}.\nAgora: {_termometro(c.semana)}.")
        self.c = Conversa()

    def _resposta_da_lacuna(self, texto: str) -> None:
        aberta = next(lac for lac in self.c.guia.lacunas if lac.aberta)
        aberta.resposta = texto.strip()
        self._proxima_lacuna()
