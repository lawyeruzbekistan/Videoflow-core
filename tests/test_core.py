import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from vidioflow.generator import SUPPORTED_VOICES, run_generation
from vidioflow.subtitles import Cue, cues_from_boundaries, to_srt
from vidioflow.video import assemble_video


async def fixture_stream(text, voice, boundary, rate):
    # Artificial bytes and timing events simulate the provider contract;
    # this is not a live TTS integration or a valid MP3.
    yield {"type": "audio", "data": b"fixture-audio"}
    yield {"type": boundary, "offset": 10_000_000, "duration": 5_000_000, "text": text}


async def failing_stream(*args):
    yield {"type": "audio", "data": b"partial"}
    raise RuntimeError("provider disconnected")


async def empty_stream(*args):
    yield {"type": "audio", "data": b""}


class CoreTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.audio = Path(self.tmp.name) / "audio.mp3"
        self.srt = Path(self.tmp.name) / "sub.srt"

    def generate(self, text="Salom", lang="uz", **kwargs):
        kwargs.setdefault("allow_online", True)
        kwargs.setdefault("_stream_factory", fixture_stream)
        return run_generation(text, lang, self.audio, self.srt, **kwargs)

    def test_languages(self):
        self.assertEqual(set(SUPPORTED_VOICES), {"uz", "ru", "en"})

    def test_empty_text(self):
        with self.assertRaises(ValueError):
            self.generate("  ")

    def test_invalid_language(self):
        with self.assertRaises(ValueError):
            self.generate(lang="xx")

    def test_invalid_voice(self):
        with self.assertRaises(ValueError):
            self.generate(voice="ru-RU-DmitryNeural")

    def test_requires_consent(self):
        with self.assertRaises(PermissionError):
            self.generate(allow_online=False)
        self.assertFalse(self.audio.exists())

    def test_generation_outputs(self):
        result = self.generate("O‘zbek tili")
        self.assertEqual(self.audio.read_bytes(), b"fixture-audio")
        self.assertIn("00:00:01,000 --> 00:00:01,500\nO‘zbek tili", self.srt.read_text(encoding="utf-8"))
        self.assertEqual(result["cues"], 1)

    def test_russian_and_english(self):
        for text, lang in [("Привет", "ru"), ("Hello", "en")]:
            with self.subTest(lang=lang):
                result = self.generate(text, lang, force=True)
                self.assertEqual(result["voice"], SUPPORTED_VOICES[lang])
                self.assertIn(text, self.srt.read_text(encoding="utf-8"))

    def test_word_boundary(self):
        self.assertEqual(self.generate(boundary="WordBoundary")["cues"], 1)

    def test_existing_files_preserved(self):
        self.audio.write_bytes(b"existing")
        with self.assertRaises(FileExistsError):
            self.generate()
        self.assertEqual(self.audio.read_bytes(), b"existing")
        self.assertFalse(self.srt.exists())

    def test_failed_stream_cleans_up(self):
        with self.assertRaises(RuntimeError):
            self.generate(_stream_factory=failing_stream)
        self.assertEqual(list(Path(self.tmp.name).iterdir()), [])

    def test_failed_force_keeps_previous_files(self):
        self.audio.write_bytes(b"old audio")
        self.srt.write_text("old subtitles", encoding="utf-8")
        with self.assertRaises(RuntimeError):
            self.generate(force=True, _stream_factory=failing_stream)
        self.assertEqual(self.audio.read_bytes(), b"old audio")
        self.assertEqual(self.srt.read_text(encoding="utf-8"), "old subtitles")

    def test_empty_provider_response(self):
        with self.assertRaises(RuntimeError):
            self.generate(_stream_factory=empty_stream)
        self.assertFalse(self.audio.exists())

    def test_srt_hours_and_unicode(self):
        self.assertEqual(to_srt([Cue(3_661_002, 3_662_003, "Ўзбек")]),
                         "1\n01:01:01,002 --> 01:01:02,003\nЎзбек\n")

    def test_out_of_order(self):
        with self.assertRaises(ValueError):
            cues_from_boundaries([{"offset": 20_000, "duration": 1, "text": "A"},
                                  {"offset": 0, "duration": 1, "text": "B"}])

    def test_cli_list_voices(self):
        result = subprocess.run([sys.executable, "-m", "vidioflow", "--list-voices"], text=True, capture_output=True, check=True)
        self.assertEqual(set(json.loads(result.stdout)), {"uz", "ru", "en"})

    def test_cli_no_online_consent(self):
        result = subprocess.run([sys.executable, "-m", "vidioflow", "--text", "Test", "--audio", str(self.audio), "--srt", str(self.srt)], text=True, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--allow-online", result.stderr)
        self.assertFalse(self.audio.exists())

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg/ffprobe unavailable")
    def test_real_ffmpeg_video(self):
        root = Path(self.tmp.name)
        image = root / "image.ppm"
        image.write_bytes(b"P6\n16 16\n255\n" + bytes([40, 100, 150]) * 256)
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=frequency=440:duration=1.5", "-y", str(self.audio)], check=True, capture_output=True)
        self.srt.write_text("1\n00:00:00,100 --> 00:00:01,000\nTest caption\n", encoding="utf-8")
        video = assemble_video(image, self.audio, self.srt, root / "video.mp4")
        probe = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video)], capture_output=True, text=True, check=True)
        info = json.loads(probe.stdout)
        streams = {s["codec_type"]: s for s in info["streams"]}
        self.assertEqual(set(streams), {"video", "audio", "subtitle"})
        self.assertEqual((streams["video"]["width"], streams["video"]["height"]), (720, 1280))
        self.assertGreater(float(info["format"]["duration"]), 1.3)


if __name__ == "__main__":
    unittest.main()
