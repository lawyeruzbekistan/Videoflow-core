"""Create UTF-8 SRT captions from provider timestamps (100 ns ticks)."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Cue:
    start_ms: int
    end_ms: int
    text: str


def _timestamp(ms: int) -> str:
    hours, remainder = divmod(ms, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    seconds, millis = divmod(remainder, 1000)
    return f"{hours:02}:{minutes:02}:{seconds:02},{millis:03}"


def cues_from_boundaries(boundaries: list[dict]) -> list[Cue]:
    """Use actual provider timings, not estimated audio duration."""
    cues = []
    for boundary in boundaries:
        text = " ".join(str(boundary["text"]).split())
        if not text:
            continue
        offset, duration = int(boundary["offset"]), int(boundary["duration"])
        if offset < 0 or duration < 0:
            raise ValueError("Invalid negative subtitle timing.")
        start = offset // 10_000
        end = max(start + 1, (offset + duration + 9999) // 10_000)
        if cues and start < cues[-1].start_ms:
            raise ValueError("Provider returned captions out of order.")
        cues.append(Cue(start, end, text))
    return cues


def to_srt(cues: list[Cue]) -> str:
    return "\n".join(
        f"{i}\n{_timestamp(c.start_ms)} --> {_timestamp(c.end_ms)}\n{c.text}\n"
        for i, c in enumerate(cues, 1)
    )
