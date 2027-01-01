"""Stream narration and real timing metadata into MP3 and SRT files."""
import asyncio
import os
import tempfile
from pathlib import Path

from .subtitles import cues_from_boundaries, to_srt

SUPPORTED_VOICES = {
    "uz": "uz-UZ-MadinaNeural",
    "ru": "ru-RU-DmitryNeural",
    "en": "en-US-AriaNeural",
}
VOICE_CHOICES = {
    "uz": ("uz-UZ-MadinaNeural", "uz-UZ-SardorNeural"),
    "ru": ("ru-RU-DmitryNeural", "ru-RU-SvetlanaNeural"),
    "en": ("en-US-AriaNeural", "en-US-GuyNeural"),
}


def _output_path(path: str | Path, suffix: str, force: bool) -> Path:
    result = Path(path).expanduser().absolute()
    if result.suffix.lower() != suffix:
        raise ValueError(f"Output must end in {suffix}: {result}")
    if result.exists() and (not result.is_file() or not force):
        raise FileExistsError(f"Output exists: {result}. Use --force to replace a file.")
    if result.is_symlink():
        raise ValueError(f"Symbolic-link output is not supported: {result}")
    result.parent.mkdir(parents=True, exist_ok=True)
    return result


def _stage(path: Path) -> Path:
    fd, name = tempfile.mkstemp(prefix=".vidioflow-", suffix=path.suffix, dir=path.parent)
    os.close(fd)
    return Path(name)


def _publish(stage: Path, destination: Path, force: bool) -> None:
    if force:
        os.replace(stage, destination)
    else:
        # Hard-link creation fails if another process created the destination.
        os.link(stage, destination)
        stage.unlink()


async def _edge_stream(text: str, voice: str, boundary: str, rate: str):
    try:
        import edge_tts
    except ImportError as exc:
        raise RuntimeError("Install the TTS dependency: python -m pip install -r requirements.txt") from exc
    communication = edge_tts.Communicate(text, voice, boundary=boundary, rate=rate)
    async for chunk in communication.stream():
        yield chunk


async def generate_voice_and_subtitles(
    text: str, lang: str = "uz", output_audio: str | Path = "output.mp3",
    output_srt: str | Path = "output.srt", *, voice: str | None = None,
    boundary: str = "SentenceBoundary", rate: str = "+0%",
    allow_online: bool = False, force: bool = False, _stream_factory=None,
) -> dict:
    """Generate an MP3 and timed SRT. Online generation requires explicit consent."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Input text cannot be empty.")
    lang = lang.lower()
    if lang not in SUPPORTED_VOICES:
        raise ValueError("Unsupported language. Choose uz, ru, or en.")
    voice = voice or SUPPORTED_VOICES[lang]
    if voice not in VOICE_CHOICES[lang]:
        raise ValueError(f"Voice does not match language. Choose: {', '.join(VOICE_CHOICES[lang])}")
    if boundary not in ("WordBoundary", "SentenceBoundary"):
        raise ValueError("Invalid subtitle boundary.")
    import re
    if not re.fullmatch(r"[+-]\d+%", rate):
        raise ValueError("Rate must be a signed percentage, such as +10%.")
    if not allow_online:
        raise PermissionError("Online TTS sends input text to Microsoft's service. Pass --allow-online to consent.")
    audio = _output_path(output_audio, ".mp3", force)
    srt = _output_path(output_srt, ".srt", force)
    if audio.resolve() == srt.resolve() or (audio.exists() and srt.exists() and os.path.samefile(audio, srt)):
        raise ValueError("Output files must be distinct.")
    staged = []
    try:
        temp_audio = _stage(audio)
        staged.append(temp_audio)
        temp_srt = _stage(srt)
        staged.append(temp_srt)
        boundaries = []
        factory = _stream_factory or _edge_stream
        with temp_audio.open("wb") as target:
            async for chunk in factory(text, voice, boundary, rate):
                if chunk["type"] == "audio":
                    target.write(chunk["data"])
                elif chunk["type"] == boundary:
                    boundaries.append(chunk)
        if not temp_audio.stat().st_size:
            raise RuntimeError("Provider did not return audio.")
        cues = cues_from_boundaries(boundaries)
        if not cues:
            raise RuntimeError("Provider did not return subtitle timings.")
        temp_srt.write_text(to_srt(cues), encoding="utf-8")
        _publish(temp_audio, audio, force)
        _publish(temp_srt, srt, force)
    finally:
        for item in staged:
            item.unlink(missing_ok=True)
    return {"audio": str(audio), "subtitles": str(srt), "voice": voice, "cues": len(cues)}


def run_generation(text: str, lang: str = "uz", output_audio="output.mp3", output_srt="output.srt", **kwargs) -> dict:
    """Synchronous wrapper; async callers should await the coroutine directly."""
    return asyncio.run(generate_voice_and_subtitles(text, lang, output_audio, output_srt, **kwargs))
