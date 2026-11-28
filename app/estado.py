"""Estado da demo do front (session_state). Dados fictícios.

Tudo que a cuidadora cadastra mora aqui, num lugar só: pessoas cuidadas,
remédios, rotina e contatos de substituição. As telas leem e escrevem neste
dicionário; os eventos da agenda são derivados dele (app/agenda.py).
"""

import copy


from app.fichas_demo import CONTATOS_EXTRA, FICHAS

DIAS = ["seg", "ter", "qua", "qui", "sex", "sab", "dom"]
DIAS_NOME = {"seg": "Segunda", "ter": "Terça", "qua": "Quarta", "qui": "Quinta",
             "sex": "Sexta", "sab": "Sábado", "dom": "Domingo"}
UTEIS = DIAS[:5]

# Telefones de exemplo: números INVÁLIDOS de propósito ((11) 0000-00xx). Números
# com formato real (ex.: 11 98888-7777) podem ser de pessoas reais, e o botão
# "Enviar pelo WhatsApp" mandaria a mensagem para um desconhecido. Para a demo,
# troque os do João e da Ana pelos celulares da equipe na tela Perfil.
DEMO = {
    "cuidadora": {
        "nome": "Marina Souza",
        "telefone": "551100000001",
        "cidade": "São Paulo, SP",
        "trabalho": {"dias": UTEIS, "inicio": "07:00", "fim": "14:00"},
        # Compromissos da própria Marina (autocuidado). `adiada` conta no termômetro.
        "compromissos": [
            {"id": "consulta_marina_qua", "titulo": "Sua consulta com a clínica geral", "dia": "qua",
             "inicio": "15:30", "fim": "16:30", "adiada": True},
        ],
    },
    "pessoas": [
        {
            "id": "jose", "nome": "José", "relacao": "Pai", "idade": 78,
            "cor": "#0F5132", "texto": "#FAF9F4",
            "condicoes": ["Diabetes tipo 2", "Hipertensão", "Mobilidade reduzida (usa andador)"],
            "alergias": ["Dipirona"],
            "remedios": [
                {"nome": "Metformina 850 mg", "dose": "1 comprimido", "horarios": ["08:00", "20:00"],
                 "como": "Depois do café e do jantar", "estoque_dias": 12},
                {"nome": "Losartana 50 mg", "dose": "1 comprimido", "horarios": ["08:00"],
                 "como": "Com água, em jejum ou não", "estoque_dias": 5},
            ],
            "cuidados": [
                "Medir a glicemia antes do café e anotar no caderno azul.",
                "Fica agitado depois das 18h; ajuda colocar o rádio.",
                "Cartão do SUS e documentos na gaveta da cozinha.",
            ],
            "contatos": [{"nome": "Dra. Helena (geriatra, UBS Vila Mariana)", "telefone": "1100000011"}],
        },
        {
            "id": "rafael", "nome": "Rafael", "relacao": "Irmão", "idade": 34,
            "cor": "#B7D9C1", "texto": "#0F3D26",
            "condicoes": ["Tetraplegia (lesão C5)", "Usa cadeira de rodas", "Bexiga neurogênica"],
            "alergias": ["Látex"],
            "remedios": [
                {"nome": "Baclofeno 10 mg", "dose": "1 comprimido", "horarios": ["08:00", "14:00", "20:00"],
                 "como": "Conforme receita", "estoque_dias": 20},
                {"nome": "Oxibutinina 5 mg", "dose": "1 comprimido", "horarios": ["08:00", "20:00"],
                 "como": "Conforme receita", "estoque_dias": 3},
            ],
            "cuidados": [
                "Mudar de posição a cada 2 horas.",
                "Usar só luvas sem látex (caixa azul no banheiro).",
                "Orientação da equipe de reabilitação: dor de cabeça forte com suor e rosto vermelho "
                "é sinal de alerta. Ligar para o SAMU (192).",
            ],
            "contatos": [{"nome": "Centro de Reabilitação Lucy", "telefone": "1100000012"}],
        },
        {
            "id": "leo", "nome": "Léo", "relacao": "Filho", "idade": 7,
            "cor": "#D6D3C8", "texto": "#2A2A24",
            "condicoes": ["Autismo (TEA, nível 1)", "Seletividade alimentar", "Hiperfoco em dinossauros", "Asma leve"],
            "alergias": ["Amendoim"],
            "remedios": [
                {"nome": "Salbutamol spray", "dose": "2 jatos", "horarios": [],
                 "como": "Só em crise, conforme receita (bombinha na mochila)", "estoque_dias": 30},
            ],
            "cuidados": [
                "Escola EMEF Jardim; sai ao meio-dia.",
                "Pode buscar na escola: Ana (já autorizada).",
                "Nada com amendoim no lanche.",
                "Avisar antes de qualquer mudança; quadro de rotina na geladeira.",
                "Em crise: lugar calmo, abafador de ruído e o dinossauro Rex.",
                "Só come alimentos separados no prato azul; não forçar.",
            ],
            "contatos": [{"nome": "Secretaria da EMEF Jardim", "telefone": "1100000013"}],
        },
    ],
    # Semana de exemplo alinhada ao roteiro da demo e a dados/LEIAME.md:
    # 12 tarefas de cuidado (23 h), 9 só da Marina, 3 já cobertas, 2 choques com
    # o trabalho (exame do José às 8h e busca do Léo ao meio-dia, na quinta) e
    # 1 consulta dela adiada. Para mudar, confira o termômetro de novo: tarefas
    # que continuam com ela e ficam a menos de 30 min uma da outra contam choque.
    "rotina": [
        {"id": "r1", "pessoa": "leo", "titulo": "Buscar o Léo na escola", "dias": ["qui"],
         "inicio": "12:00", "fim": "12:30", "detalhes": "EMEF Jardim, sai ao meio-dia."},
        # Exame sem as horas de jejum, sem laboratório e sem pedido médico DE PROPÓSITO:
        # é o que o substituto simulado deve perguntar na demo (o diferencial).
        {"id": "r2", "pessoa": "jose", "titulo": "Exame de sangue", "dias": ["qui"],
         "inicio": "08:00", "fim": "09:30", "detalhes": "Exame de sangue em jejum."},
        {"id": "r3", "pessoa": "jose", "titulo": "Preparar as marmitas da semana", "dias": ["dom"],
         "inicio": "10:00", "fim": "13:00", "detalhes": ""},
        {"id": "r4", "pessoa": "jose", "titulo": "Levar à fisioterapia", "dias": ["seg"],
         "inicio": "15:00", "fim": "17:00", "detalhes": ""},
        {"id": "r5", "pessoa": "jose", "titulo": "Ajudar no banho e na rotina da noite", "dias": ["seg"],
         "inicio": "19:00", "fim": "20:30", "detalhes": ""},
        {"id": "r6", "pessoa": "rafael", "titulo": "Fisioterapia", "dias": ["ter"],
         "inicio": "15:00", "fim": "18:00", "detalhes": "Centro de Reabilitação Lucy. Transporte às 14h30."},
        {"id": "r7", "pessoa": "leo", "titulo": "Levar ao futebol", "dias": ["qua"],
         "inicio": "14:30", "fim": "16:30", "detalhes": ""},
        {"id": "r8", "pessoa": "jose", "titulo": "Compras do mercado", "dias": ["qua"],
         "inicio": "19:00", "fim": "21:00", "detalhes": ""},
        {"id": "r9", "pessoa": "leo", "titulo": "Reunião na escola", "dias": ["sex"],
         "inicio": "15:00", "fim": "16:30", "detalhes": ""},
        {"id": "r10", "pessoa": "leo", "titulo": "Pagar o passeio da escola (R$ 150)", "dias": ["sex"],
         "inicio": "20:00", "fim": "20:10", "detalhes": "Prazo: até sexta."},
        {"id": "r11", "pessoa": "jose", "titulo": "Cortar o cabelo e passear", "dias": ["sab"],
         "inicio": "09:00", "fim": "11:00", "detalhes": ""},
        {"id": "r12", "pessoa": "jose", "titulo": "Tarde com o José: glicemia, lanche e caminhada", "dias": ["sab"],
         "inicio": "14:00", "fim": "17:50",
         "detalhes": "Medir a glicemia às 16h e anotar no caderno azul; lanche sem açúcar; "
                     "caminhada curta com o andador no quarteirão."},
    ],
    # Tarefas que já têm alguém cobrindo (formato de app/ponte.py: "<id>_<dia>").
    "coberturas": {
        "r5_seg": {"status": "coberta", "responsavel": "ana"},
        "r7_qua": {"status": "coberta", "responsavel": "ana"},
        "r11_sab": {"status": "coberta", "responsavel": "joao"},
    },
    "contatos": [
        # `janelas` e `autoriza` (pessoas cuidadas) alimentam as regras de logica/ via app/ponte.py.
        # João: pode com o pai (exame às 8h). Ana: autorizada para o Léo e livre na
        # quinta das 11h às 18h, então é sugerida para buscá-lo ao meio-dia (e recusa
        # na demo). Cida não tem autorização para o Léo (segurança da criança, caso 8).
        {"id": "joao", "nome": "João Souza", "relacao": "Irmão", "telefone": "551100000002",
         "disponibilidade": "Quinta, 7h às 12h; sábado, 8h às 12h",
         "janelas": [{"dia": "qui", "inicio": "07:00", "fim": "12:00"},
                     {"dia": "sab", "inicio": "08:00", "fim": "12:00"}], "autoriza": ["jose"]},
        {"id": "ana", "nome": "Ana Souza", "relacao": "Irmã", "telefone": "551100000003",
         "disponibilidade": "Segunda à noite, quarta à tarde e quinta das 11h às 18h",
         "janelas": [{"dia": "seg", "inicio": "18:30", "fim": "21:00"},
                     {"dia": "qua", "inicio": "14:00", "fim": "17:00"},
                     {"dia": "qui", "inicio": "11:00", "fim": "18:00"}], "autoriza": ["leo"]},
        {"id": "cida", "nome": "Cida Almeida", "relacao": "Cuidadora diarista", "telefone": "551100000004",
         "disponibilidade": "Sábados",
         "janelas": [{"dia": "sab", "inicio": "08:00", "fim": "18:00"}], "autoriza": []},
    ],
    "substituicoes": [],
    "notificacoes": {"remedios": True, "compromissos": True, "resumo": False},
    "dados_hoje": [],
}

for _p in DEMO["pessoas"]:
    _p["ficha"] = FICHAS.get(_p["id"], [])
    _p["contatos"] += CONTATOS_EXTRA.get(_p["id"], [])


def db() -> dict:
    import streamlit as st  # só o site usa; a API (api/main.py) roda sem streamlit

    if "db" not in st.session_state:
        st.session_state.db = copy.deepcopy(DEMO)
    return st.session_state.db


def resetar() -> None:
    """Volta aos dados de exemplo, mantendo a pessoa logada."""
    import streamlit as st

    usuario = st.session_state.get("usuario")
    st.session_state.clear()
    st.session_state.db = copy.deepcopy(DEMO)
    if usuario:
        st.session_state.usuario = usuario
        st.session_state.db["cuidadora"]["nome"] = usuario["nome"]


def pessoa(dados: dict, pid: str) -> dict | None:
    return next((p for p in dados["pessoas"] if p["id"] == pid), None)


def novo_id(prefixo: str, itens: list[dict]) -> str:
    usados = {i["id"] for i in itens}
    n = len(itens) + 1
    while f"{prefixo}{n}" in usados:
        n += 1
    return f"{prefixo}{n}"
