import numpy as np
import sounddevice as sd

from src.config import SAMPLE_RATE


_model = None


def listen_for_speech():
    global _model
    if _model is None:
        import torch
        import silero_vad
        _model = silero_vad.load_silero_vad()

    import torch
    import silero_vad

    iterator = silero_vad.VADIterator(
        _model,
        threshold=0.5,
        sampling_rate=SAMPLE_RATE,
        min_silence_duration_ms=1500,
        speech_pad_ms=30,
    )

    speech_buffer = []
    recording = False

    print("🎤 Listening... (speak now)", flush=True)

    with sd.InputStream(
        samplerate=SAMPLE_RATE, channels=1, dtype="float32", blocksize=512
    ) as stream:
        while True:
            chunk, _ = stream.read(512)
            chunk_flat = chunk.flatten()

            speech_dict = iterator(
                torch.from_numpy(chunk_flat), return_seconds=False
            )

            if speech_dict is not None:
                if "start" in speech_dict:
                    recording = True
                elif "end" in speech_dict:
                    break

            if recording:
                speech_buffer.append(chunk_flat.copy())

    if not speech_buffer:
        return None

    audio = np.concatenate(speech_buffer)
    if len(audio) < SAMPLE_RATE * 0.3:
        return None

    return audio
