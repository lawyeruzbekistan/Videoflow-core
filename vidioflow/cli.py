"""Command-line entry point."""
import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .generator import VOICE_CHOICES, run_generation
from .video import assemble_video


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="VidioFlow-Core: multilingual MP3, SRT and optional MP4.")
    parser.add_argument("--version", action="version", version=__version__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--text", help="Text to narrate")
    mode.add_argument("--text-file", type=Path, help="UTF-8 text file")
    mode.add_argument("--list-voices", action="store_true", help="Show preset voice IDs offline")
    mode.add_argument("--assemble", action="store_true", help="Create MP4 from existing image, audio and SRT offline")
    parser.add_argument("--lang", choices=VOICE_CHOICES, default="uz")
    parser.add_argument("--voice")
    parser.add_argument("--rate", default="+0%", help="Signed percentage, e.g. --rate=+10%%")
    parser.add_argument("--boundary", choices=["sentence", "word"], default="sentence")
    parser.add_argument("--audio", default="output.mp3")
    parser.add_argument("--srt", default="output.srt")
    parser.add_argument("--image", help="Still image for optional video assembly")
    parser.add_argument("--video", help="Output MP4 path (requires --image)")
    parser.add_argument("--aspect", choices=["vertical", "horizontal"], default="vertical")
    parser.add_argument("--allow-online", action="store_true", help="Consent to sending text to the online TTS provider")
    parser.add_argument("--force", action="store_true", help="Replace existing output files")
    args = parser.parse_args(argv)
    if args.list_voices:
        print(json.dumps(VOICE_CHOICES, ensure_ascii=False, indent=2))
        return 0
    if bool(args.image) != bool(args.video) or (args.assemble and not args.video):
        parser.error("--image and --video must be supplied together; --assemble requires both")
    try:
        if args.assemble:
            result = {}
        else:
            text = args.text_file.read_text(encoding="utf-8-sig") if args.text_file is not None else args.text
            if args.text_file is not None and any(args.text_file.resolve() == Path(p).resolve() for p in (args.audio, args.srt, args.video) if p):
                raise ValueError("Outputs must not overwrite the text input.")
            if args.image and any(Path(args.image).resolve() == Path(p).resolve() for p in (args.audio, args.srt, args.video)):
                raise ValueError("Outputs must not overwrite the image input.")
            result = run_generation(text, args.lang, args.audio, args.srt,
                                    voice=args.voice, rate=args.rate,
                                    boundary="WordBoundary" if args.boundary == "word" else "SentenceBoundary",
                                    allow_online=args.allow_online, force=args.force)
        if args.video:
            result["video"] = str(assemble_video(args.image, args.audio, args.srt, args.video, force=args.force, aspect=args.aspect))
        print(json.dumps(result, ensure_ascii=False))
        return 0
    except KeyboardInterrupt:
        print("Cancelled.", file=sys.stderr)
        return 130
    except Exception as exc:
        print(f"VidioFlow-Core: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
