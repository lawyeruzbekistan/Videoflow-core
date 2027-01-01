# VidioFlow-Core

A small Python command-line toolkit for creating narration and synchronized
subtitles in Uzbek, Russian and English, with optional local FFmpeg assembly.
It is intended for educators, accessibility-oriented content creators and
developers building multilingual video workflows.

## What it does

- Requests online neural speech from the Microsoft speech service via the
  third-party [edge-tts](https://github.com/rany2/edge-tts) library.
- Writes MP3 narration and UTF-8 SRT captions using actual provider boundary
  timestamps, with sentence- or word-level timing.
- Offers two preset voices per language, a UTF-8 text-file input and speech rate.
- Optionally builds a 720×1280 or 1280×720 MP4 from a still image, audio and
  selectable subtitles using local FFmpeg. Subtitles are not burned into pixels.
- Does not overwrite existing outputs unless explicitly requested.

## Quick start

Python 3.10+ is required. The TTS provider requires an internet connection;
FFmpeg and ffprobe are optional for video. Install from a checked-out directory:

```sh
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install .
vidioflow --list-voices
```

Windows users can also double-click `Install_Windows.cmd` to create a virtual
environment and install dependencies. Use `Run_Windows.cmd --help`.

## Usage

```sh
vidioflow --text "Assalomu alaykum!" --lang uz --allow-online --audio uz.mp3 --srt uz.srt
vidioflow --text-file examples/ru.txt --lang ru --allow-online --audio ru.mp3 --srt ru.srt
vidioflow --text-file examples/en.txt --lang en --boundary word --allow-online --audio en.mp3 --srt en.srt
vidioflow --text-file examples/uz.txt --lang uz --voice uz-UZ-SardorNeural --rate=+10% --allow-online
```

Without installing the entry point, run the same commands with
`python -m vidioflow` or `python cli.py` in the project directory.

| Language | Default voice | Alternative voice |
| --- | --- | --- |
| Uzbek (uz) | uz-UZ-MadinaNeural | uz-UZ-SardorNeural |
| Russian (ru) | ru-RU-DmitryNeural | ru-RU-SvetlanaNeural |
| English (en) | en-US-AriaNeural | en-US-GuyNeural |

Voice availability is determined by the upstream provider and can change.

### Video

Install FFmpeg and make sure both `ffmpeg` and `ffprobe` are on PATH.
To assemble existing files without sending anything over the network:

```sh
vidioflow --assemble --image cover.png --audio uz.mp3 --srt uz.srt --video lesson.mp4
```

Use `--aspect horizontal` for 16:9, or omit it for 9:16. Use a picture you own
or are permitted to use. You may also supply both `--image` and `--video`
alongside a speech-generation command.

## Privacy and limitations

The local code is MIT-licensed; the third-party speech service is not included
in that license. It currently uses an online service without an API key for
this client, but availability, permitted use and service terms may change.
**Do not send confidential, personal, or restricted content to the provider
without appropriate authorization.** The program requires `--allow-online`
before transmitting text. It does not include telemetry or an API credential.
Offline mode supports voice-list display, tests and MP4 assembly, not speech.

The tool is an early release. Network failures, missing voice metadata and
provider changes may prevent successful generation. Temporary files are
removed after errors. Two final files are published separately, not as one
atomic operation. Non-overwriting saves require a filesystem supporting hard
links (such as NTFS and typical Linux/macOS filesystems). Use `--force` only
when replacing files intentionally.

## Testing

```sh
python -m unittest discover -s tests -v
# Optional pytest runner:
python -m pip install -r requirements-dev.txt
pytest -q
```

Core tests run offline with simulated boundary/audio events. The FFmpeg test
creates and probes a real MP4 when FFmpeg is installed; otherwise it is skipped.
A separate online smoke test requires your own informed consent:

```sh
python -m vidioflow --text-file examples/uz.txt --lang uz --allow-online --audio smoke.mp3 --srt smoke.srt
```

No online success is implied by passing the offline tests. See
[VALIDATION.md](VALIDATION.md) for the initial validation record.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md) and
[CHANGELOG.md](CHANGELOG.md). Uzbek and Russian guidance:
[O‘zbekcha](README.uz.md) · [Русский](README.ru.md).

## Roadmap

- Validate voice output and subtitles on Windows with real online requests.
- Add batch JSON/CSV input with per-item error reporting.
- Add an optional offline TTS backend and compare caption quality.
- Improve long-form caption segmentation and support additional Central Asian languages.

## License

[MIT](LICENSE). The project is not affiliated with OpenAI or Microsoft.
