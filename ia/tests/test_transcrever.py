"""Transcrição: modo falso, validações e falha sem inventar a fala."""

import pytest

import ia
from ia import funcoes


@pytest.fixture
def sem_modo_falso(monkeypatch):
    monkeypatch.delenv("IA_FAKE", raising=False)
    ia.avisos.clear()


def test_modo_falso_devolve_o_relato_da_marina(monkeypatch):
    monkeypatch.setenv("IA_FAKE", "1")
    assert "exame de sangue às oito" in ia.transcrever(b"qualquer coisa")


def test_audio_vazio_nao_chama_a_ia(sem_modo_falso):
    assert ia.transcrever(b"") == ""


def test_formato_nao_aceito_avisa(sem_modo_falso):
    assert ia.transcrever(b"abc", "video/mp4") == ""
    assert "formato" in ia.avisos[-1]


def test_audio_longo_demais_avisa(sem_modo_falso, monkeypatch):
    monkeypatch.setattr(funcoes, "LIMITE_AUDIO_BYTES", 10)
    assert ia.transcrever(b"x" * 11) == ""
    assert "longo demais" in ia.avisos[-1]


def test_falha_da_ia_nao_inventa_o_relato(sem_modo_falso, monkeypatch):
    from ia import provedor_gemini

    def falha(*args, **kwargs):
        raise RuntimeError("sem chave")

    monkeypatch.setattr(provedor_gemini, "chamar", falha)
    assert ia.transcrever(b"RIFF....WAVE") == ""
    assert "Transcrição indisponível" in ia.avisos[-1]


def test_texto_da_ia_volta_limpo(sem_modo_falso, monkeypatch):
    from ia import provedor_gemini, schemas

    monkeypatch.setattr(provedor_gemini, "chamar",
                        lambda *a, **k: schemas.TranscricaoIA(texto="  Quinta eu trabalho das sete às duas.  "))
    assert ia.transcrever(b"RIFF....WAVE") == "Quinta eu trabalho das sete às duas."
