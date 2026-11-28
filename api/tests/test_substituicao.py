import json
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app

DEMO = json.loads((Path(__file__).resolve().parents[2] / "mobile" / "assets" / "demo.json").read_text())


def _testar_e_responder(monkeypatch, contato_id, pessoas, inicio, fim):
    monkeypatch.setenv("IA_FAKE", "1")
    c = TestClient(app)
    sub = {"id": "s1", "contato_id": contato_id, "contato_nome": contato_id.title(), "telefone": "5511999999999",
           "dia": "qui", "inicio": inicio, "fim": fim, "pessoas": pessoas}
    r = c.post("/api/testar_guia", json={"dados": DEMO, "sub": sub}).json()
    assert r["lacunas"] and not r["pronto"] and r["whatsapp"] is None
    sub = r["sub"]
    for i in range(len(sub["lacunas"])):
        r = c.post("/api/responder_lacuna", json={"dados": DEMO, "sub": sub, "indice": i, "resposta": "ok"}).json()
        sub = r["sub"]
    return r


def test_joao_no_exame_libera_depois_das_respostas(monkeypatch):
    r = _testar_e_responder(monkeypatch, "joao", ["jose", "rafael"], "07:00", "12:00")
    assert r["pronto"] and r["whatsapp"] and not r["sem_autorizacao"]


def test_cida_sem_autorizacao_para_o_leo_continua_travada(monkeypatch):
    r = _testar_e_responder(monkeypatch, "cida", ["leo"], "11:00", "13:00")
    assert r["sem_autorizacao"] and not r["pronto"] and r["whatsapp"] is None
    assert any("autorização" in x for x in r["impedimentos"])


def test_previa_responde_com_o_que_foi_preenchido_nas_lacunas():
    from app import guia
    sub = {"id": "s1", "contato_id": "joao", "contato_nome": "João", "telefone": "", "dia": "qui",
           "inicio": "07:00", "fim": "12:00", "pessoas": ["jose"],
           "lacunas": [{"pergunta": "Qual laboratório?", "resposta": "Lab Vida, Rua das Flores 120"}]}
    assert "Rua das Flores" in guia.responder(DEMO, sub, "Onde fica o laboratório?")


def test_lacuna_respondida_nao_esconde_o_cadastro():
    from app import guia
    sub = {"id": "s1", "contato_id": "ana", "contato_nome": "Ana", "telefone": "", "dia": "qui",
           "inicio": "11:00", "fim": "13:00", "pessoas": ["leo"],
           "lacunas": [{"pergunta": "A escola já sabe que sou eu quem vai buscar?", "resposta": "Sim, leve RG"}]}
    assert "leve RG" not in guia.responder(DEMO, sub, "Qual o telefone da escola?")
