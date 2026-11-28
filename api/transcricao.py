"""Transcrição de áudio no servidor (Whisper local, português, sem chave de API).

O modelo é baixado na primeira chamada. Troque o tamanho com WHISPER_MODELO (tiny, base, small, medium).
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


def transcrever(audio: bytes) -> str:
    if not audio:
        return ""
    segmentos, _ = _modelo().transcribe(
        io.BytesIO(audio),
        language="pt",
        vad_filter=True,
        initial_prompt="Relato da rotina de cuidado: remédios, consultas, terapias, horários e dias da semana.",
    )
    return " ".join(s.text.strip() for s in segmentos).strip()
