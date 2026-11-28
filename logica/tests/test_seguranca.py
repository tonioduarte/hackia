"""Casos da revisão do PR #7: segurança da criança e nível do alerta no check-in."""

from contratos import Tarefa
from dados import carregar_cenario
from logica import pessoas_aptas, sinal_de_crise, sinal_de_desabafo, tarefa_com_crianca


def tarefa(**campos) -> Tarefa:
    base = dict(id="nova", titulo="", pessoa_cuidada="", de_quem="cuidadora", dia="qui",
                inicio="16:00", duracao_min=60)
    return Tarefa(**{**base, **campos})


def test_tarefa_nova_com_o_leo_sem_autorizado_nao_sugere_ninguem():
    natacao = tarefa(id="natacao_leo_qui", titulo="Buscar o Léo na natação", pessoa_cuidada="Léo")
    assert pessoas_aptas(natacao, carregar_cenario().pessoas) == []


def test_tarefa_com_crianca_pelo_texto():
    assert tarefa_com_crianca(tarefa(titulo="Buscar minha filha na creche", pessoa_cuidada="Bia"))
    assert not tarefa_com_crianca(tarefa(titulo="Levar José ao exame", pessoa_cuidada="José"))


def test_tarefa_de_adulto_sem_autorizado_aceita_quem_esta_livre():
    mercado = tarefa(id="farmacia_jose_qui", titulo="Ir à farmácia para o José", pessoa_cuidada="José")
    assert [p.id for p in pessoas_aptas(mercado, carregar_cenario().pessoas)] == ["ana", "carlos"]


def test_nao_aguento_mais_e_desabafo_e_nao_para_o_checkin():
    for texto in ("Não aguento mais essa semana corrida",
                  "não aguento mais de tanto trabalho, mas tá tudo bem"):
        assert not sinal_de_crise(texto)
        assert sinal_de_desabafo(texto)


def test_risco_claro_e_crise_e_nao_desabafo():
    texto = "não aguento mais, quero morrer"
    assert sinal_de_crise(texto)
    assert not sinal_de_desabafo(texto)


def test_texto_comum_nao_e_alerta():
    assert not sinal_de_desabafo("O exame do meu pai na quinta")
