"""Casos da demo. Falham até a pessoa 3 implementar cada regra."""

from contratos import Guia, Janela, Lacuna, Pedido
from logica import detectar_choques, guia_pronto, pessoas_aptas, registrar_resposta, sinal_de_crise
from logica.tests.conftest import por_id


def guia_com(lacunas: list[Lacuna]) -> Guia:
    return Guia(tarefa_id="exame_jose_qui", pessoa_id="joao", janela=Janela("qui", "07:30", "09:30"), lacunas=lacunas)


def test_guia_com_lacuna_aberta_nao_sai():
    assert not guia_pronto(guia_com([Lacuna("Jejum de quantas horas?")]))


def test_guia_sem_lacuna_aberta_sai():
    assert guia_pronto(guia_com([Lacuna("Jejum de quantas horas?", "8 horas")]))


def test_exame_e_leo_chocam_com_o_trabalho(tarefas_quinta):
    choques = {frozenset(par) for par in detectar_choques(tarefas_quinta, folga_min=30)}
    assert frozenset({"trabalho_qui", "exame_jose_qui"}) in choques
    assert frozenset({"trabalho_qui", "buscar_leo_qui"}) in choques


def test_joao_e_sugerido_para_o_exame(tarefas_quinta, pessoas):
    aptas = pessoas_aptas(por_id(tarefas_quinta, "exame_jose_qui"), pessoas)
    assert "joao" in [p.id for p in aptas]


def test_joao_so_a_partir_das_9h_deixa_de_ser_sugerido(tarefas_quinta, pessoas):
    pessoas[0].disponibilidade = [Janela("qui", "09:00", "12:00")]
    aptas = pessoas_aptas(por_id(tarefas_quinta, "exame_jose_qui"), pessoas)
    assert "joao" not in [p.id for p in aptas]


def test_vizinho_sem_autorizacao_nao_busca_o_leo(tarefas_quinta, pessoas):
    aptas = [p.id for p in pessoas_aptas(por_id(tarefas_quinta, "buscar_leo_qui"), pessoas)]
    assert "ana" in aptas
    assert "carlos" not in aptas


def test_aceite_cobre_a_tarefa(tarefas_quinta):
    pedido = Pedido(id="p1", tarefa_id="exame_jose_qui", pessoa_id="joao", mensagem="", aprovado=True)
    tarefa = por_id(registrar_resposta(pedido, "aceito", tarefas_quinta), "exame_jose_qui")
    assert (tarefa.status, tarefa.responsavel) == ("coberta", "joao")


def test_recusa_deixa_sem_responsavel(tarefas_quinta):
    pedido = Pedido(id="p2", tarefa_id="buscar_leo_qui", pessoa_id="ana", mensagem="", aprovado=True)
    tarefa = por_id(registrar_resposta(pedido, "recusado", tarefas_quinta), "buscar_leo_qui")
    assert tarefa.status == "sem_responsavel"


def test_texto_comum_nao_e_crise():
    assert not sinal_de_crise("O exame do meu pai na quinta")
