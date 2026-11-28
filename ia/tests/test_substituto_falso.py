"""Substituto no modo falso: só pergunta o que tem a ver com o guia."""

import ia
from contratos import Guia, Janela


def _guia(*passos: str) -> Guia:
    return Guia(tarefa_id="t", pessoa_id="p", janela=Janela("qui", "07:00", "12:00"), passos=list(passos))


def test_guia_do_exame_traz_as_tres_perguntas_do_exame(monkeypatch):
    monkeypatch.setenv("IA_FAKE", "1")
    perguntas = [lac.pergunta for lac in ia.substituto_simulado(_guia("08:00 Exame de sangue (José)."))]
    assert perguntas == ["Jejum de quantas horas?", "Qual laboratório?", "Preciso levar o pedido médico?"]


def test_guia_sem_exame_nao_pergunta_do_exame(monkeypatch):
    monkeypatch.setenv("IA_FAKE", "1")
    perguntas = [lac.pergunta for lac in ia.substituto_simulado(_guia("14:30 Levar ao futebol (Léo)."))]
    assert perguntas == ["Onde é o futebol e a que horas termina?"]


def test_guia_do_bot_pergunta_do_exame(monkeypatch):
    monkeypatch.setenv("IA_FAKE", "1")
    perguntas = [lac.pergunta for lac in ia.substituto_simulado(ia.montar_guia(None, None))]
    assert "Jejum de quantas horas?" in perguntas
