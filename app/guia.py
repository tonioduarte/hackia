"""Guia de substituição: texto para o WhatsApp e respostas às perguntas do substituto.

As respostas vêm SÓ do cadastro da cuidadora (nada inventado). Esta é a versão
local da demo; a versão com Claude entra em ia/ e o envio real pelo WhatsApp
Business Cloud API (webhook).
"""

import os
import re
import unicodedata
from urllib.parse import quote

from app.agenda import eventos_janela
from app.estado import DIAS_NOME, pessoa


def _norm(t: str) -> str:
    return unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()


def pessoas_da(dados: dict, sub: dict) -> list[dict]:
    return [p for pid in sub["pessoas"] if (p := pessoa(dados, pid))]


def agenda_da(dados: dict, sub: dict) -> list[dict]:
    return eventos_janela(dados, sub["dia"], sub["inicio"], sub["fim"], sub["pessoas"])


def texto_guia(dados: dict, sub: dict) -> str:
    c = dados["cuidadora"]
    linhas = [f"Oi, {sub['contato_nome'].split()[0]}! Aqui é o guia que a {c['nome'].split()[0]} preparou para "
              f"{DIAS_NOME[sub['dia']].lower()}, das {sub['inicio']} às {sub['fim']}.", ""]
    linhas.append("AGENDA")
    for e in agenda_da(dados, sub):
        p = pessoa(dados, e["pessoa"])
        linhas.append(f"• {e['inicio']} {e['titulo']} ({p['nome']}). {e['detalhes']}")
    for p in pessoas_da(dados, sub):
        linhas += ["", f"{p['nome'].upper()} ({p['relacao']}, {p['idade']} anos)",
                   f"Condições: {', '.join(p['condicoes'])}",
                   f"ALERGIAS: {', '.join(p['alergias']) or 'nenhuma informada'}"]
        linhas += [f"Atenção: {x}" for x in p["cuidados"]]
    if sub.get("observacao"):
        linhas += ["", f"Recado da {c['nome'].split()[0]}: {sub['observacao']}"]
    respondidas = [lac for lac in sub.get("lacunas") or [] if lac.get("resposta", "").strip()]
    if respondidas:
        linhas += ["", "O QUE FALTAVA NO GUIA"]
        linhas += [f"• {lac['pergunta']} {lac['resposta']}" for lac in respondidas]
    linhas += ["", f"Dúvidas? Pergunte aqui (ex.: \"quais as alergias?\"). Emergência: SAMU 192. "
                   f"{c['nome'].split()[0]}: {formatar_tel(c['telefone'])}."]
    return "\n".join(linhas)


def mensagem_convite(dados: dict, sub: dict) -> str:
    nomes = ", ".join(p["nome"] for p in pessoas_da(dados, sub))
    return texto_guia(dados, sub) if len(texto_guia(dados, sub)) < 1800 else (
        f"Oi, {sub['contato_nome'].split()[0]}! Você vai cuidar de {nomes} {DIAS_NOME[sub['dia']].lower()}, "
        f"das {sub['inicio']} às {sub['fim']}. O guia completo está nesta conversa; pode me perguntar o que precisar."
    )


def link_whatsapp(telefone: str, texto: str) -> str:
    """Link que abre o WhatsApp com a mensagem pronta; quem aperta enviar é a cuidadora.

    Padrão: wa.me (funciona no celular e no computador, mas no computador pode
    mostrar uma página "Continuar para o chat" antes).
    Com WHATSAPP_WEB=1 no ambiente: abre direto no WhatsApp Web já logado no
    navegador, sem a página intermediária. Use no notebook da demo:
        WHATSAPP_WEB=1 streamlit run streamlit_app.py
    """
    numero = re.sub(r"\D", "", telefone)
    if len(numero) in (10, 11):  # só DDD + número (como pede o campo): falta o 55 do Brasil
        numero = "55" + numero
    if os.getenv("WHATSAPP_WEB") == "1":
        return f"https://web.whatsapp.com/send?phone={numero}&text={quote(texto)}"
    return f"https://wa.me/{numero}?text={quote(texto)}"


def formatar_tel(t: str) -> str:
    d = re.sub(r"\D", "", t)
    if d.startswith("55") and len(d) >= 12:
        d = d[2:]
    return f"({d[:2]}) {d[2:-4]}-{d[-4:]}" if len(d) >= 10 else d


_TEMAS_FICHA = [
    (r"asma|chiado|falta de ar|tosse", "asma"),
    (r"crise|nervos|agitad|chor|birra|acalm|surt", "crise"),
    (r"come|comida|almoc|janta|lanche|aliment|fome|prato", "aliment"),
    (r"dorm|sono|deitar|noite", "sono"),
    (r"gosta|brincar|interesse|hiperfoco|dinoss|distrair", "hiperfoco"),
    (r"gosta|brincar|distrair|preferenc", "preferenc"),
    (r"barulho|sensorial|abafador", "sensorial"),
    (r"falar|comunic|conversar|entend", "comunic"),
    (r"andar|cadeira|transfer|queda|posicao", "mobilidade"),
    (r"sonda|cateter|bexiga|xixi|banheiro", "bexiga"),
    (r"documento|cartao do sus|laudo|receita", "identific"),
]


def responder(dados: dict, sub: dict, pergunta: str) -> str:
    q = _norm(pergunta)
    alvo = [p for p in pessoas_da(dados, sub) if _norm(p["nome"]) in q] or pessoas_da(dados, sub)
    marina = dados["cuidadora"]["nome"].split()[0]
    fonte = f"\n\n_Fonte: cadastro da {marina}._"

    if re.search(r"emergenc|samu|urgent|pass\w* mal|mal estar|caiu|queda|desmai|nao respira|sangr", q):
        alertas = [f"• {p['nome']}: {x}" for p in alvo for x in p["cuidados"] if "alerta" in _norm(x)]
        return ("Em emergência, ligue agora para o SAMU: 192.\n"
                + ("\n".join(alertas) + "\n" if alertas else "")
                + f"Depois avise a {marina}: {formatar_tel(dados['cuidadora']['telefone'])}." + fonte)
    perigo = [(p["nome"], a) for p in pessoas_da(dados, sub) for a in p["alergias"] if _norm(a) in q]
    if perigo:
        return ("Atenção: " + "; ".join(f"{n} tem alergia a {a}" for n, a in perigo)
                + f". Não dê nem deixe ter contato. Para qualquer remédio fora do guia, ligue para a {marina}: "
                + f"{formatar_tel(dados['cuidadora']['telefone'])}." + fonte)
    if "alergi" in q:
        return "\n".join(f"• {p['nome']}: {', '.join(p['alergias']) or 'nenhuma alergia informada'}"
                         for p in alvo) + fonte
    if re.search(r"remedio|medicament|dose|comprimid|spray|bombinha|tomar", q):
        partes = []
        for p in alvo:
            for r in p["remedios"]:
                hs = ", ".join(r["horarios"]) or "só quando precisar"
                partes.append(f"• {p['nome']}: {r['nome']}, {r['dose']} ({hs}). {r['como']}.")
        return ("\n".join(partes) or "Não há remédios cadastrados.") + fonte
    if re.search(r"medico|doutor|dra|telefone|contato|ligar", q):
        partes = [f"• {p['nome']}: {c['nome']}, {formatar_tel(c['telefone'])}" for p in alvo for c in p["contatos"]]
        partes.append(f"• {marina}: {formatar_tel(dados['cuidadora']['telefone'])}")
        return "\n".join(partes) + fonte
    if re.search(r"condic|doenc|diagnost|problema|o que ele tem|o que ela tem|saude|deficien", q):
        return "\n".join(f"• {p['nome']}: {', '.join(p['condicoes'])}" for p in alvo) + fonte
    for padrao, chave in _TEMAS_FICHA:
        if re.search(padrao, q):
            achados = [f"{p['nome']} · {s['titulo']}:\n" + "\n".join(f"• {i}" for i in s["itens"])
                       for p in alvo for s in p.get("ficha", []) if chave in _norm(s["titulo"])]
            if achados:
                return "\n\n".join(achados) + fonte
    if re.search(r"horario|rotina|agenda|fazer|agora|proxim|hoje|que horas|compromisso|programa", q):
        evs = [e for e in agenda_da(dados, sub) if e["pessoa"] in {p["id"] for p in alvo}]
        linhas = [f"• {e['inicio']} {e['titulo']} ({pessoa(dados, e['pessoa'])['nome']}). {e['detalhes']}"
                  for e in evs]
        return ("\n".join(linhas) or "Nada marcado nesse período.") + fonte
    if re.search(r"cuidado|atencao|cuidar|import|dica|evitar|comer|lanche|comida", q):
        return "\n".join(f"• {p['nome']}: {x}" for p in alvo for x in p["cuidados"]) + fonte
    palavras = {w for w in re.findall(r"\w+", q) if len(w) >= 5}
    resp = [f"• {lac['pergunta']} {lac['resposta']}" for lac in sub.get("lacunas") or []
            if lac.get("resposta", "").strip() and palavras & set(re.findall(r"\w+", _norm(lac["pergunta"])))]
    if resp:
        return "\n".join(resp) + f"\n\n_Fonte: resposta da {marina} no teste do guia._"
    return (f"Não encontrei isso no guia da {marina}, então não vou chutar. "
            f"Ligue para ela: {formatar_tel(dados['cuidadora']['telefone'])}. Em emergência: SAMU 192.")
