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
