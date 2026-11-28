from api.leitor import ler

PESSOAS = [{"id": "a", "nome": "Zé", "relacao": "Pai"}, {"id": "b", "nome": "Davi", "relacao": "Filho"}]


def test_le_dia_horario_e_pessoa():
    itens, perguntas = ler("Meu pai tem exame quinta às oito. O Davi tem natação segunda e quarta às 4 da tarde.", PESSOAS)
    assert [(i["pessoa"], i["dias"], i["inicio"]) for i in itens] == [("a", ["qui"], "08:00"), ("b", ["seg", "qua"], "16:00")]
    assert perguntas == []


def test_pergunta_quando_falta_informacao():
    itens, perguntas = ler("Buscar remédio do Davi sexta. A Ana tem consulta terça às 9h.", PESSOAS)
    assert itens == []
    assert len(perguntas) == 2


def test_extrair_sem_ia_local_usa_leitor(monkeypatch):
    from api import llm_local
    from api.main import Relato, extrair

    monkeypatch.setenv("IA_FAKE", "1")
    monkeypatch.setattr(llm_local, "disponivel", lambda: False)
    dados = {"pessoas": [{"id": "p1", "nome": "Maria", "relacao": "Mãe", "idade": 80}]}
    r = extrair(Relato(dados=dados, relato="Minha mãe tem dentista terça às 14h."))
    assert r["fonte"] == "leitor"
    assert [(i["pessoa"], i["dias"], i["inicio"]) for i in r["itens"]] == [("p1", ["ter"], "14:00")]


def test_dia_dito_antes_vale_para_a_frase_seguinte():
    from api.leitor import ler

    itens, perguntas = ler(
        "Quinta eu trabalho das sete às duas. Meu pai tem exame de sangue às oito, em jejum.",
        [{"id": "jose", "nome": "José", "relacao": "Pai", "idade": 78}],
    )
    assert perguntas == []
    assert [(i["pessoa"], i["dias"], i["inicio"]) for i in itens] == [("jose", ["qui"], "08:00")]
