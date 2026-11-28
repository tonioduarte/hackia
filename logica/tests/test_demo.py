"""Números do termômetro na demo, com o cenário e a extração falsa (dados/LEIAME.md)."""

from dataclasses import replace

from contratos import Pedido, Tarefa
from dados import carregar_cenario, carregar_falso
from logica import calcular_carga, detectar_choques, juntar_tarefas, registrar_resposta, sinal_de_crise


def extraidas_do_relato() -> list[Tarefa]:
    return [Tarefa.de_dict(t) for t in carregar_falso("extrair_tarefas")["tarefas"]]


def semana_depois_do_relato() -> list[Tarefa]:
    return juntar_tarefas(carregar_cenario().tarefas, extraidas_do_relato())


def trabalho_do_cenario() -> Tarefa:
    return next(t for t in carregar_cenario().tarefas if t.id == "trabalho_qui")


def test_trabalho_repetido_no_relato_nao_duplica():
    # A IA real também extrai "quinta eu trabalho das sete às duas" como trabalho_qui.
    repetido = replace(trabalho_do_cenario(), responsavel=None, confirmada=False)
    tarefas = juntar_tarefas(carregar_cenario().tarefas, [repetido, *extraidas_do_relato()])
    assert [t.id for t in tarefas].count("trabalho_qui") == 1
    carga = calcular_carga(tarefas)
    assert (carga.horas_semana, carga.tarefas_so_dela, carga.total_tarefas, carga.choques) == (23, 9, 12, 2)


def test_trabalho_repetido_com_outro_id_nao_duplica():
    repetido = replace(trabalho_do_cenario(), id="trabalho_marina_qui")
    tarefas = juntar_tarefas(carregar_cenario().tarefas, [repetido, *extraidas_do_relato()])
    assert "trabalho_marina_qui" not in [t.id for t in tarefas]
    assert calcular_carga(tarefas).choques == 2


def test_juntar_mantem_o_estado_da_semana():
    # Na semana, o futebol do Léo já está coberto pela Ana; o relato não desfaz isso.
    futebol = next(t for t in carregar_cenario().tarefas if t.id == "futebol_leo_qua")
    tarefas = juntar_tarefas(carregar_cenario().tarefas, [replace(futebol, status="so_dela", responsavel=None)])
    assert next(t for t in tarefas if t.id == "futebol_leo_qua").responsavel == "ana"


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
