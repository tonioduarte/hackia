"""Semana do cuidador: demo do WhatsApp do lado de quem cobre a tarefa.

Simulação do WhatsApp (não é o WhatsApp real), com mensagens prontas para a
demo não depender de internet nem de conta. Quem opera clica em "Próximo
horário" e o "relógio" avança para a próxima tarefa da escala:

1. o cuidador (João) recebe a escala da quinta e a ficha do José;
2. na hora de cada tarefa chega o lembrete, com o que ele precisa saber;
3. o chat pergunta se deu certo; "Sim" ou "Não" marca a tarefa;
4. à direita, quem está longe (a Marina) vê tudo sendo marcado na hora.

As instruções das tarefas são o que a Marina informou ao responder as
lacunas do guia (substituto simulado). Nada aqui é orientação médica.
"""

from html import escape

import streamlit as st

from app import ficha, ui
from app.estado import db, pessoa

CUIDADOR = "João"

# Escala fictícia da quinta, com as respostas da Marina às lacunas do guia.
ESCALA = [
    {"hora": "07:30", "titulo": "Buscar o José em casa",
     "detalhe": "A chave reserva fica com a vizinha do 12. Ele já sabe que você vem."},
    {"hora": "08:00", "titulo": "Levar o José ao exame de sangue",
     "detalhe": "Laboratório Vida, Rua das Flores, 120. Ele está em jejum desde a meia-noite (só água). "
                "Leve o pedido médico e o cartão do SUS, que estão na gaveta da cozinha."},
    {"hora": "09:30", "titulo": "Dar o café da manhã ao José",
     "detalhe": "Só depois da coleta. Os remédios da manhã ficam para depois do café, como a Marina "
                "combinou com a médica dele."},
    {"hora": "12:00", "titulo": "Esquentar o almoço do José",
     "detalhe": "A marmita está na geladeira, já sem sal. Dois minutos no micro-ondas."},
    {"hora": "17:00", "titulo": "Fazer a caminhada curta com o José",
     "detalhe": "Com o andador, na rua de casa, uns 15 minutos."},
]

ICONE = {"pendente": "⏳", "agora": "⏰", "feito": "✅", "nao": "❌"}
QUEM = {"pendente": f"com o {CUIDADOR}", "agora": f"{CUIDADOR}, agora", "feito": f"feito pelo {CUIDADOR}",
        "nao": "não deu: voltou para a Marina"}
# Palavras que bastam numa frase livre ("ele comeu tudo, sim" = feito).
SIM = {"sim", "s", "fiz", "feito", "feita", "consegui", "ok", "pronto", "pronta", "ja", "já", "certo", "levei", "dei"}
NAO = {"nao", "não", "n", "deu ruim", "esqueci"}


def _minuscula(texto: str) -> str:
    """"Levar o José..." -> "levar o José..." (só a primeira letra)."""
    return texto[:1].lower() + texto[1:]


def _sim_ou_nao(texto: str) -> str | None:
    palavras = set(texto.lower().replace(",", " ").replace(".", " ").replace("!", " ").split())
    if palavras & NAO:
        return "nao"
    if palavras & SIM:
        return "feito"
    return None


def _estado() -> dict:
    if "cuid" not in st.session_state:
        st.session_state.cuid = {"msgs": [], "prox": 0, "aguardando": None,
                                 "status": ["pendente"] * len(ESCALA), "hora": "07:00", "recados": []}
        _boas_vindas(st.session_state.cuid)
    return st.session_state.cuid


def _bot(e: dict, texto: str) -> None:
    e["msgs"].append(("bot", texto))


def _boas_vindas(e: dict) -> None:
    escala = "\n".join(f"• {t['hora']} {t['titulo']}" for t in ESCALA)
    _bot(e, f"Oi, {CUIDADOR}! 👋 Aqui é o cuidAI, em nome da Marina.\n"
            f"Nesta quinta você cuida do José. Sua escala:\n{escala}\n\n"
            "Vou te avisar na hora de cada tarefa e perguntar se deu certo. A Marina acompanha de longe.")
    _bot(e, "📄 Ficha do José: cuidados, contatos e rotina (arquivo logo abaixo do celular).")


def _proximo(e: dict) -> None:
    if e["aguardando"] is not None:
        t = ESCALA[e["aguardando"]]
        _bot(e, f"Antes de seguir: você conseguiu {_minuscula(t['titulo'])}?")
        return
    if e["prox"] >= len(ESCALA):
        return
    i = e["prox"]
    t = ESCALA[i]
    e["hora"], e["prox"], e["aguardando"] = t["hora"], i + 1, i
    e["status"][i] = "agora"
    _bot(e, f"⏰ {t['hora']} · {t['titulo']}\n{t['detalhe']}")
    _bot(e, f"Quando terminar, me conta: você conseguiu {_minuscula(t['titulo'])}?")


def _responder(e: dict, texto: str) -> None:
    e["msgs"].append(("eu", texto))
    i = e["aguardando"]
    if i is None:
        e["recados"].append(texto)
        _bot(e, "Anotei e passei para a Marina. 💚")
        return
    resposta = _sim_ou_nao(texto)
    if resposta == "feito":
        e["status"][i], e["aguardando"] = "feito", None
        _bot(e, "Anotado ✅ A Marina já está vendo.")
    elif resposta == "nao":
        e["status"][i], e["aguardando"] = "nao", None
        _bot(e, "Tudo bem, obrigado por avisar. Já contei para a Marina, ela decide o que fazer.")
    else:
        e["recados"].append(texto)
        _bot(e, "Anotei o recado para a Marina. E a tarefa, deu certo? Responda SIM ou NÃO.")
        return
    if e["prox"] >= len(ESCALA) and e["aguardando"] is None:
        feitas = e["status"].count("feito")
        _bot(e, f"Dia encerrado! Você fez {feitas} de {len(ESCALA)} tarefas. Obrigado, {CUIDADOR}! 💚")


def _celular(e: dict) -> None:
    bolhas = "".join(f'<div class="qa-bal {quem}">{escape(txt)}</div>' for quem, txt in e["msgs"])
    st.html(f'<div class="qa-cel"><div class="qa-cel-top">cuidAI<small>simulação do WhatsApp do {CUIDADOR}'
            f' · {e["hora"]}</small></div><div class="qa-cel-msgs">{bolhas}</div></div>')


def _painel(e: dict) -> None:
    feitas = e["status"].count("feito")
    st.html(f'<p class="qa-sub">Agora são <b>{e["hora"]}</b> · {feitas} de {len(ESCALA)} tarefas feitas</p>')
    st.progress(feitas / len(ESCALA))
    for t, s in zip(ESCALA, e["status"]):
        st.markdown(f"{ICONE[s]} **{t['hora']}** · {t['titulo']}  \n<small>{QUEM[s]}</small>", unsafe_allow_html=True)
    for t, s in zip(ESCALA, e["status"]):
        if s == "nao":
            st.warning(f"{CUIDADOR} não conseguiu {_minuscula(t['titulo'])}. A tarefa voltou para você.",
                       icon=":material/error:")
    for r in e["recados"]:
        st.info(f"Recado do {CUIDADOR}: “{r}”", icon=":material/chat:")


def pagina() -> None:
    ui.titulo("Semana do cuidador", "O WhatsApp de quem cobre, e o que a família vê de longe.")
    e = _estado()
    dados = db()
    cel, painel = st.columns([1, 1.1], gap="large")
    with cel:
        ui.rotulo("01", f"WhatsApp do {CUIDADOR} (simulação)")
        _celular(e)
        if e["aguardando"] is not None:
            c1, c2 = st.columns(2)
            if c1.button("✅ Sim, fiz", width="stretch"):
                _responder(e, "Sim, fiz")
                st.rerun()
            if c2.button("❌ Não consegui", width="stretch"):
                _responder(e, "Não consegui")
                st.rerun()
        digitado = st.chat_input(f"Responder como {CUIDADOR}…", key="cuid_chat")
        if digitado:
            _responder(e, digitado)
            st.rerun()
        jose = pessoa(dados, "jose")
        if jose:
            st.download_button("📄 Ficha do José", ficha.markdown(dados, jose), file_name="ficha_jose.md",
                               mime="text/markdown", width="stretch")
    with painel:
        ui.rotulo("02", "Marina acompanhando de longe")
        with st.container(border=True):
            _painel(e)
        c1, c2 = st.columns(2)
        fim = e["prox"] >= len(ESCALA) and e["aguardando"] is None
        if c1.button("⏰ Próximo horário", type="primary", width="stretch", disabled=fim):
            _proximo(e)
            st.rerun()
        if c2.button("Recomeçar a demo", width="stretch"):
            st.session_state.pop("cuid", None)
            st.rerun()
