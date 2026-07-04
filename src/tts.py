import asyncio
import subprocess
import tempfile
from pathlib import Path


async def speak(text: str) -> None:
    try:
        import edge_tts

        communicate = edge_tts.Communicate(text, voice="en-US-JennyNeural")
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
            tmp_path = f.name
        await communicate.save(tmp_path)

        subprocess.run(
            ["afplay", tmp_path], check=True, capture_output=True
        )
        Path(tmp_path).unlink(missing_ok=True)
    except Exception:
        _fallback_say(text)


def _fallback_say(text: str) -> None:
    subprocess.run(["say", text], check=True)


def say(text: str) -> None:
    asyncio.run(speak(text))
