from html import escape

import streamlit as st

from app import ficha, ui
from app.estado import db
from app.guia import formatar_tel

CORES = [("#0F5132", "#FAF9F4"), ("#B7D9C1", "#0F3D26"), ("#D6D3C8", "#2A2A24"), ("#7FAF8F", "#0F2A1C")]


def _lista(rotulo: str, valor: str) -> list[str]:
    return [x.strip() for x in valor.split(",") if x.strip()]


def _ficha(p: dict) -> None:
    a, b = st.columns([1.2, 1], gap="large")
    with a:
        with st.container(border=True, key=f"card_saude_{p['id']}"):
            ui.rotulo("01", "Saúde")
            st.html(f'<p style="margin:0 0 4px;color:#6B7069;font-size:.8rem">CONDIÇÕES</p>{ui.chips(p["condicoes"])}'
                    f'<p style="margin:10px 0 4px;color:#6B7069;font-size:.8rem">ALERGIAS</p>'
                    f'{ui.chips(p["alergias"], "alergia") or ui.chips(["Nenhuma informada"])}')
        with st.container(border=True, key=f"card_rem_{p['id']}"):
            ui.rotulo("02", "Remédios")
            for r in p["remedios"]:
                hs = " · ".join(r["horarios"]) or "se precisar"
                st.html(f'<div class="qa-linha"><div class="h" style="min-width:110px;font-size:1rem">{hs}</div>'
                        f'<div class="t"><b>{escape(r["nome"])} · {escape(r["dose"])}</b>'
                        f'<span>{escape(r["como"])} · estoque para {r["estoque_dias"]} dias</span></div></div>')
    with b:
        with st.container(border=True, key=f"card-menta_cuid_{p['id']}"):
            ui.rotulo("03", "O que quem substitui precisa saber")
            st.html("".join(f'<div class="qa-linha"><div class="t"><b style="font-weight:500">{escape(x)}</b></div></div>'
                            for x in p["cuidados"]) or '<p class="qa-apoio">Nada cadastrado ainda. Use "Editar ficha".</p>')
        with st.container(border=True, key=f"card_cont_{p['id']}"):
            ui.rotulo("04", "Contatos de saúde")
            for c in p["contatos"]:
                st.markdown(f"**{c['nome']}**  \n{formatar_tel(c['telefone'])}")
    st.download_button("Baixar ficha completa (.docx)", ficha.docx(db(), p), file_name=f"ficha_{p['id']}.docx",
                       mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                       key=f"docx_{p['id']}", icon=":material/description:")
    with st.expander("Ficha detalhada"):
        for s in p.get("ficha", []):
            st.markdown(f"**{s['titulo']}**\n" + "\n".join(f"- {i}" for i in s["itens"]))
    with st.expander("Editar ficha"):
        with st.form(f"editar_{p['id']}", border=False):
            cond = st.text_input("Condições (separe por vírgula)", ", ".join(p["condicoes"]))
            alerg = st.text_input("Alergias (separe por vírgula)", ", ".join(p["alergias"]))
            cuid = st.text_area("Cuidados importantes (um por linha)", "\n".join(p["cuidados"]))
            if st.form_submit_button("Salvar ficha", type="primary"):
                p["condicoes"], p["alergias"] = _lista("", cond), _lista("", alerg)
                p["cuidados"] = [x.strip() for x in cuid.splitlines() if x.strip()]
                st.rerun()


def pagina() -> None:
    dados = db()
    ui.titulo("Pessoas cuidadas", "A ficha que hoje está espalhada em caderno, receita e cabeça.")
    st.write("")
    abas = st.tabs([p["nome"] for p in dados["pessoas"]] + ["+ Nova pessoa"])
    for aba, p in zip(abas, dados["pessoas"]):
        with aba:
            st.html(f'<p class="qa-sub">{escape(p["relacao"])} · {p["idade"]} anos</p>')
            _ficha(p)
    with abas[-1], st.container(border=True, key="card_nova"):
        with st.form("nova_pessoa", border=False, clear_on_submit=True):
            c1, c2, c3 = st.columns([2, 1.2, 0.8])
            nome = c1.text_input("Nome")
            rel = c2.text_input("Relação (ex.: Mãe, Tia)")
            idade = c3.number_input("Idade", 0, 120, 70)
            cond = st.text_input("Condições (separe por vírgula)", placeholder="Ex.: Tetraplegia, Diabetes")
            alerg = st.text_input("Alergias (separe por vírgula)")
            if st.form_submit_button("Adicionar", type="primary") and nome:
                cor, texto = CORES[len(dados["pessoas"]) % len(CORES)]
                pid = "".join(ch for ch in nome.lower() if ch.isalnum()) or f"p{len(dados['pessoas'])}"
                dados["pessoas"].append({"id": pid, "nome": nome, "relacao": rel, "idade": int(idade), "cor": cor,
                                         "texto": texto, "condicoes": _lista("", cond), "alergias": _lista("", alerg),
                                         "remedios": [], "cuidados": [], "contatos": []})
                st.rerun()
