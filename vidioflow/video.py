"""Optional local FFmpeg video composition with selectable subtitles."""
import math
import shutil
import subprocess
from pathlib import Path

from .generator import _output_path, _publish, _stage


def assemble_video(image: str | Path, audio: str | Path, subtitles: str | Path,
                   output: str | Path, *, force: bool = False,
                   aspect: str = "vertical") -> Path:
    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")
    if ffmpeg is None or ffprobe is None:
        raise RuntimeError("FFmpeg and ffprobe not found on PATH. Install FFmpeg first.")
    inputs = [Path(p).expanduser().absolute() for p in (image, audio, subtitles)]
    for path in inputs:
        if not path.is_file():
            raise FileNotFoundError(f"Input not found: {path}")
    if aspect not in ("vertical", "horizontal"):
        raise ValueError("Aspect must be vertical or horizontal.")
    width, height = (720, 1280) if aspect == "vertical" else (1280, 720)
    destination = _output_path(output, ".mp4", force)
    if any(destination.resolve() == p.resolve() for p in inputs):
        raise ValueError("Video output must differ from inputs.")
    probe = subprocess.run(
        [ffprobe, "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(inputs[1])],
        capture_output=True, text=True, timeout=30,
    )
    try:
        duration = float(probe.stdout.strip())
    except ValueError as exc:
        raise RuntimeError("Could not determine audio duration.") from exc
    if probe.returncode or not math.isfinite(duration) or duration <= 0:
        raise RuntimeError("Invalid audio duration.")
    staged = _stage(destination)
    try:
        command = [
            ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
            "-loop", "1", "-framerate", "25", "-i", str(inputs[0]),
            "-i", str(inputs[1]), "-i", str(inputs[2]),
            "-map", "0:v:0", "-map", "1:a:0", "-map", "2:s:0",
            "-vf", f"scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,setsar=1",
            "-c:v", "libx264", "-preset", "fast", "-tune", "stillimage",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-c:s", "mov_text",
            "-t", f"{duration:.6f}", "-movflags", "+faststart", str(staged),
        ]
        subprocess.run(command, check=True, capture_output=True, text=True, timeout=1800)
        if not staged.stat().st_size:
            raise RuntimeError("FFmpeg produced an empty video.")
        _publish(staged, destination, force)
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(f"FFmpeg error: {exc.stderr.strip()}") from exc
    finally:
        staged.unlink(missing_ok=True)
    return destination
