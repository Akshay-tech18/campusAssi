import numpy as np

from src.config import WHISPER_MODEL_SIZE


_model = None


def transcribe(audio: np.ndarray) -> str:
    global _model
    if _model is None:
        from faster_whisper import WhisperModel
        _model = WhisperModel(
            WHISPER_MODEL_SIZE,
            device="cpu",
            compute_type="int8",
        )

    segments, _ = _model.transcribe(audio, beam_size=1)
    text = "".join(segment.text for segment in segments)
    return text.strip()
