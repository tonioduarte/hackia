"""Estado da demo do front (session_state). Dados fictícios.

Tudo que a cuidadora cadastra mora aqui, num lugar só: pessoas cuidadas,
remédios, rotina e contatos de substituição. As telas leem e escrevem neste
dicionário; os eventos da agenda são derivados dele (app/agenda.py).
"""

import copy

import streamlit as st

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
                "Podem buscar na escola: Ana e João (já autorizados).",
                "Nada com amendoim no lanche.",
                "Avisar antes de qualquer mudança; quadro de rotina na geladeira.",
                "Em crise: lugar calmo, abafador de ruído e o dinossauro Rex.",
                "Só come alimentos separados no prato azul; não forçar.",
            ],
            "contatos": [{"nome": "Secretaria da EMEF Jardim", "telefone": "1100000013"}],
        },
    ],
    "rotina": [
        {"id": "r1", "pessoa": "leo", "titulo": "Escola", "dias": UTEIS, "inicio": "07:30", "fim": "12:00",
         "detalhes": "Levar às 7h20; buscar ao meio-dia."},
        {"id": "r2", "pessoa": "jose", "titulo": "Glicemia", "dias": DIAS, "inicio": "07:30", "fim": "07:45",
         "detalhes": "Antes do café. Anotar no caderno azul."},
        {"id": "r3", "pessoa": "rafael", "titulo": "Banho e higiene", "dias": DIAS, "inicio": "06:30", "fim": "07:30",
         "detalhes": "Com a cadeira de banho."},
        {"id": "r4", "pessoa": "rafael", "titulo": "Fisioterapia", "dias": ["ter", "qui"], "inicio": "15:00",
         "fim": "16:00", "detalhes": "Centro de Reabilitação Lucy. Transporte às 14h30."},
        {"id": "r5", "pessoa": "jose", "titulo": "Exame de sangue", "dias": ["qui"], "inicio": "08:00",
         "fim": "09:30", "detalhes": "Jejum de 8 horas: nada depois da meia-noite. Levar pedido médico."},
        {"id": "r6", "pessoa": "leo", "titulo": "Natação", "dias": ["sab"], "inicio": "10:00", "fim": "11:00",
         "detalhes": "Levar a bombinha."},
        {"id": "r8", "pessoa": "leo", "titulo": "Terapia ocupacional", "dias": ["qua"], "inicio": "16:00",
         "fim": "17:00", "detalhes": "Clínica Crescer. Levar o abafador."},
        {"id": "r9", "pessoa": "leo", "titulo": "Fonoaudiologia", "dias": ["sex"], "inicio": "15:00",
         "fim": "15:45", "detalhes": "Clínica Crescer."},
        {"id": "r7", "pessoa": "jose", "titulo": "Caminhada curta", "dias": ["seg", "qua", "sex"],
         "inicio": "17:00", "fim": "17:30", "detalhes": "Com o andador, na rua de casa."},
    ],
    "contatos": [
        # `janelas` e `autoriza` (pessoas cuidadas) alimentam as regras de logica/ via app/ponte.py.
        {"id": "joao", "nome": "João Souza", "relacao": "Irmão", "telefone": "551100000002",
         "disponibilidade": "Quinta, 7h às 12h",
         "janelas": [{"dia": "qui", "inicio": "07:00", "fim": "12:00"}], "autoriza": ["leo"]},
        {"id": "ana", "nome": "Ana Souza", "relacao": "Irmã", "telefone": "551100000003",
         "disponibilidade": "Dias úteis depois das 16h",
         "janelas": [{"dia": d, "inicio": "16:00", "fim": "21:00"} for d in UTEIS], "autoriza": ["leo"]},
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
    if "db" not in st.session_state:
        st.session_state.db = copy.deepcopy(DEMO)
    return st.session_state.db


def resetar() -> None:
    """Volta aos dados de exemplo, mantendo a pessoa logada."""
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
