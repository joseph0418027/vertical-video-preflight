import contextlib
import io
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from preflight import check, main
from vertical_media import digest, inspect_media, subtitles, timestamp

ROOT = Path(__file__).resolve().parent


class MediaTests(unittest.TestCase):
    def test_formats(self):
        cues = subtitles(ROOT / "examples/demo.vtt")
        self.assertEqual(cues, subtitles(ROOT / "examples/demo.srt"))
        self.assertEqual(cues[1]["end"], 5)

    def test_invalid_time(self):
        with self.assertRaises(ValueError):
            timestamp("01:69.000")

    def test_out_of_range(self):
        plan = json.loads((ROOT / "example.json").read_text())
        plan["captions"] = subtitles(ROOT / "examples/demo.srt")
        self.assertTrue(check(dict(plan, seconds=3)))

    def test_hash(self):
        self.assertNotEqual(digest(ROOT / "example.json"), digest(ROOT / "README.md"))

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg needed")
    def test_render(self):
        with tempfile.TemporaryDirectory() as folder:
            video = Path(folder) / "demo.mp4"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i",
                            "color=size=720x1280:rate=5:duration=3", "-f", "lavfi",
                            "-i", "anullsrc=r=44100:cl=mono", "-t", "3", "-c:v",
                            "mpeg4", "-c:a", "aac", str(video)], check=True)
            plan = dict(width=720, height=1280, seconds=3)
            info, errors = inspect_media(video, plan, True)
            self.assertTrue(info["has_audio"])
            self.assertEqual(info["silence_events"], 1)
            self.assertEqual(len(errors), 1)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = main([str(ROOT / "example.json"), "--video", str(video),
                             "--compare", str(video)])
            self.assertEqual(code, 1)
            issues = json.loads(out.getvalue())["issues"]
            self.assertIn("Exact duplicate of comparison 1", issues)
            self.assertEqual(len(issues), 4)
