"""Transcrição de áudio no servidor (Whisper local, português, sem chave de API).

Sem faster-whisper instalado (ex.: na Vercel), usa o Gemini (ia.funcoes.transcrever).
O modelo do Whisper é baixado na primeira chamada. Troque o tamanho com WHISPER_MODELO (tiny, base, small, medium).
"""

import io
import os
from functools import lru_cache


class Indisponivel(RuntimeError):
    pass


@lru_cache(maxsize=1)
def _modelo():
    try:
        from faster_whisper import WhisperModel
    except ImportError as e:
        raise Indisponivel("Transcrição indisponível: instale faster-whisper (pip install -r requirements.txt).") from e
    return WhisperModel(os.environ.get("WHISPER_MODELO", "small"), device="cpu", compute_type="int8")


def _gemini(audio: bytes, mime: str) -> str:
    from ia import avisos, funcoes

    avisos.clear()
    texto = funcoes.transcrever(audio, mime.split(";")[0].strip() or "audio/webm")
    if not texto and avisos:
        raise Indisponivel(avisos[-1])
    return texto


def transcrever(audio: bytes, mime: str = "audio/webm") -> str:
    if not audio:
        return ""
    try:
        modelo = _modelo()
    except Indisponivel:
        return _gemini(audio, mime)
    segmentos, _ = modelo.transcribe(
        io.BytesIO(audio),
        language="pt",
        vad_filter=True,
        initial_prompt="Relato da rotina de cuidado: remédios, consultas, terapias, horários e dias da semana.",
    )
    return " ".join(s.text.strip() for s in segmentos).strip()
