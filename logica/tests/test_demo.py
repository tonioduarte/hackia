"""Números do termômetro na demo, com o cenário e a extração falsa (dados/LEIAME.md)."""

from contratos import Pedido, Tarefa
from dados import carregar_cenario, carregar_falso
from logica import calcular_carga, detectar_choques, registrar_resposta, sinal_de_crise


def semana_depois_do_relato() -> list[Tarefa]:
    extraidas = [Tarefa.de_dict(t) for t in carregar_falso("extrair_tarefas")["tarefas"]]
    return carregar_cenario().tarefas + extraidas


def test_termometro_depois_do_relato():
    carga = calcular_carga(semana_depois_do_relato())
    assert carga.horas_semana == 23
    assert (carga.tarefas_so_dela, carga.total_tarefas) == (9, 12)
    assert carga.choques == 2
    assert carga.autocuidado_adiado == 1


def test_termometro_depois_das_respostas():
    tarefas = semana_depois_do_relato()
    aceite = Pedido(id="p1", tarefa_id="exame_jose_qui", pessoa_id="joao", mensagem="", aprovado=True)
    recusa = Pedido(id="p2", tarefa_id="buscar_leo_qui", pessoa_id="ana", mensagem="", aprovado=True)
    tarefas = registrar_resposta(recusa, "recusado", registrar_resposta(aceite, "aceito", tarefas))
    carga = calcular_carga(tarefas)
    assert (carga.tarefas_so_dela, carga.total_tarefas) == (8, 12)
    assert detectar_choques(tarefas) == [("trabalho_qui", "buscar_leo_qui")]


def test_pedido_enviado_continua_com_ela():
    tarefas = semana_depois_do_relato()
    pedido = Pedido(id="p1", tarefa_id="exame_jose_qui", pessoa_id="joao", mensagem="", aprovado=True)
    carga = calcular_carga(registrar_resposta(pedido, "pendente", tarefas))
    assert (carga.tarefas_so_dela, carga.choques) == (9, 2)


def test_registrar_resposta_nao_altera_a_lista_recebida():
    tarefas = semana_depois_do_relato()
    pedido = Pedido(id="p1", tarefa_id="exame_jose_qui", pessoa_id="joao", mensagem="", aprovado=True)
    registrar_resposta(pedido, "aceito", tarefas)
    assert next(t for t in tarefas if t.id == "exame_jose_qui").status == "so_dela"


def test_frase_de_crise_com_acento_e_maiuscula():
    assert sinal_de_crise("Sinceramente, NÃO AGUENTO MAIS essa semana.")


def test_frase_parecida_nao_e_crise():
    assert not sinal_de_crise("Meu pai não quer mais o remédio da manhã")
