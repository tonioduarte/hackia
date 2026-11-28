from datetime import date
from html import escape

import streamlit as st

from app import ui
from app.agenda import grade_html, hhmm, minutos
from app.estado import DIAS, DIAS_NOME, db, novo_id

RELATO_EXEMPLO = (
    "Quinta eu trabalho das sete às duas. Meu pai tem exame de sangue às oito, em jejum. "
    "O Léo sai meio-dia, minha irmã Ana às vezes busca. A escola pediu cento e cinquenta "
    "reais pro passeio até sexta. E não sei se meu irmão João pode ajudar com o pai."
)


def _organizar(texto: str) -> None:
    """Texto (digitado ou transcrito) -> tarefas propostas, via ia.extrair_tarefas."""
    try:
        import ia

        ex = ia.extrair_tarefas(texto)
        st.session_state.proposta = {"tarefas": ex.tarefas, "perguntas": ex.perguntas}
    except Exception as erro:  # a tela não pode quebrar na demo
        st.session_state.proposta = {"tarefas": [], "perguntas": [], "erro": str(erro)}


def _pessoa_por_nome(dados: dict, nome: str) -> str:
    n = nome.lower()
    for p in dados["pessoas"]:
        if p["nome"].lower() in n or n in p["nome"].lower():
            return p["id"]
    return dados["pessoas"][0]["id"]


def _transcrever() -> None:
    """Callback do botão: áudio -> texto na caixa, para a cuidadora conferir antes de organizar."""
    import ia

    audio = st.session_state.get("gravacao")
    if audio is None:
        return
    n = len(ia.avisos)
    texto = ia.transcrever(audio.getvalue(), audio.type or "audio/wav")
    if texto:
        st.session_state.relato = texto
        st.session_state.transcricao_erro = None
    else:
        motivo = ia.avisos[-1] if len(ia.avisos) > n else "Não deu para entender o áudio."
        st.session_state.transcricao_erro = f"{motivo} Escreva o relato na caixa abaixo."


def _usar_exemplo() -> None:
    st.session_state.relato = RELATO_EXEMPLO
    st.session_state.transcricao_erro = None


def _entrada() -> None:
    dados = db()
    with st.container(border=True, key="card-menta_audio"):
        ui.rotulo("01", "Conte a rotina por áudio")
        st.caption("Fale do seu jeito, como mandaria no WhatsApp, em até uns 2 minutos. A IA transcreve, "
                   "você confere o texto e só então ela transforma em horários.")
        audio = st.audio_input("Gravar áudio", key="gravacao", label_visibility="collapsed")
        # Sem on_click de propósito: dentro de um callback o spinner não aparece, e a
        # tela parecia travada enquanto o Gemini transcrevia. Aqui a transcrição roda
        # antes da caixa de texto ser desenhada, então ainda dá para preencher `relato`.
        if st.button("Transcrever o áudio", disabled=audio is None, width="stretch", icon=":material/mic:"):
            with st.spinner("Transcrevendo o áudio…"):
                _transcrever()
        st.caption("O áudio é enviado ao Gemini (Google) só para transcrever e não é guardado.")
        if st.session_state.get("transcricao_erro"):
            st.warning(st.session_state.transcricao_erro, icon=":material/mic_off:")
        texto = st.text_area("Confira ou escreva o relato", key="relato", placeholder=RELATO_EXEMPLO, height=110)
        if st.button("Organizar tarefas", type="primary", width="stretch", disabled=not texto.strip()):
            st.session_state.transcricao = texto.strip()
            _organizar(st.session_state.transcricao)
        st.button("Usar relato de exemplo", on_click=_usar_exemplo, width="stretch")

    prop = st.session_state.get("proposta")
    if not prop:
        return
    with st.container(border=True, key="card_proposta"):
        ui.rotulo("02", "O que a IA entendeu")
        st.html(f'<p class="qa-sub"><i>“{escape(st.session_state.transcricao)}”</i></p>')
        if prop.get("erro"):
            st.error(f"A IA não respondeu: {prop['erro']}")
        escolhidas = []
        for t in prop["tarefas"]:
            quando = f"{DIAS_NOME.get(t.dia, 'Sem dia')} {t.inicio or '(sem horário)'}"
            if st.checkbox(f"**{t.titulo}** · {quando} · {t.pessoa_cuidada}", value=bool(t.inicio), key=f"p_{t.id}",
                           help=f"Origem: “{t.origem}”"):
                escolhidas.append(t)
            st.caption(f"Origem: “{t.origem}”")
        for q in prop["perguntas"]:
            st.html(f'<div class="qa-chip menta">Pergunta da IA: {escape(q)}</div>')
        if st.button("Adicionar à rotina", type="primary", disabled=not escolhidas or not dados["pessoas"],
                     help=None if dados["pessoas"] else "Cadastre uma pessoa primeiro"):
            for t in escolhidas:
                if not t.inicio or not t.dia:
                    continue
                dados["rotina"].append({
                    "id": novo_id("r", dados["rotina"]), "pessoa": _pessoa_por_nome(dados, t.pessoa_cuidada),
                    "titulo": t.titulo, "dias": [t.dia], "inicio": t.inicio,
                    "fim": hhmm(minutos(t.inicio) + (t.duracao_min or 60)),
                    "detalhes": "; ".join(t.informacoes) or t.origem})
            st.session_state.proposta = None
            st.toast("Adicionado à rotina.")
            st.rerun()


def _manual() -> None:
    dados = db()
    if not dados["pessoas"]:
        st.info("Cadastre uma pessoa em Pessoas cuidadas para montar a rotina.")
        return
    with st.expander("Adicionar item manualmente"):
        with st.form("novo_item", border=False, clear_on_submit=True):
            c1, c2 = st.columns([2, 1])
            titulo = c1.text_input("O quê")
            pid = c2.selectbox("Quem", [p["id"] for p in dados["pessoas"]],
                               format_func=lambda i: next(p["nome"] for p in dados["pessoas"] if p["id"] == i))
            dias = st.multiselect("Dias", DIAS, format_func=DIAS_NOME.get)
            c3, c4 = st.columns(2)
            ini = c3.time_input("Início", value=None, step=900)
            fim = c4.time_input("Fim", value=None, step=900)
            det = st.text_input("Detalhes para quem substitui")
            if st.form_submit_button("Salvar", type="primary") and titulo and dias and ini and fim:
                dados["rotina"].append({"id": novo_id("r", dados["rotina"]), "pessoa": pid, "titulo": titulo,
                                        "dias": dias, "inicio": ini.strftime("%H:%M"), "fim": fim.strftime("%H:%M"),
                                        "detalhes": det})
                st.rerun()


def pagina() -> None:
    dados = db()
    ui.titulo("Rotina", "Horários de cada pessoa e os remédios, juntos. Passe o mouse num bloco para ver detalhes.")
    st.write("")
    esq, dir_ = st.columns([2.5, 1], gap="large")
    with esq:
        f1, f2 = st.columns([1, 2])
        vis = f1.segmented_control("Ver", ["Semana", "Dia"], default="Semana", label_visibility="collapsed")
        nomes = {p["nome"]: p["id"] for p in dados["pessoas"]}
        so = f2.pills("Pessoas", list(nomes), selection_mode="multi", default=list(nomes),
                      label_visibility="collapsed")
        dias = DIAS
        if vis == "Dia":
            hoje = DIAS[date.today().weekday()]
            dias = [st.selectbox("Dia", DIAS, index=DIAS.index(hoje), format_func=DIAS_NOME.get)]
        legenda = " ".join(f'{ui.bolinha(p["cor"])}{escape(p["nome"])}&nbsp;&nbsp;' for p in dados["pessoas"])
        st.html(f'<div class="qa-apoio" style="margin-bottom:8px">{legenda} · contorno tracejado = remédio · '
                f'listrado = seu trabalho</div>')
        st.html(grade_html(dados, dias, px_hora=64 if len(dias) > 1 else 72,
                           so=[nomes[n] for n in so] or None))
        _manual()
    with dir_:
        _entrada()
