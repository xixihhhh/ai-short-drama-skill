import csv
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/dramake"
sys.path.insert(0, str(SKILL / "scripts"))
from scene_cuts import check_scene_cuts


class CutReviewTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp = Path(temp.name)
        self.example = SKILL / "assets/examples/last-letter"
        self.timeline = self.example / "edit-timeline.csv"

    def scenes(self, starts, *, end=8, preamble=True):
        path = self.tmp / "scenes.csv"
        with path.open("w", encoding="utf-8-sig", newline="") as file:
            writer = csv.writer(file)
            if preamble:
                writer.writerow(["Timecode List:"])
            writer.writerow(["Scene Number", "Start Time (seconds)", "End Time (seconds)"])
            for n, (a, b) in enumerate(zip(starts, [*starts[1:], end]), 1):
                writer.writerow([n, a, b])
        return path

    def test_time_tolerance_and_one_to_one_matching(self):
        for preamble in (True, False):
            self.assertIn("2 planned", check_scene_cuts(
                self.scenes([0, 2.6, 4.9], preamble=preamble), self.timeline, 8000, 100))
        with self.assertRaisesRegex(ValueError, r"missing planned cuts: 2.500s / unexpected detected cuts: 3.000s"):
            check_scene_cuts(self.scenes([0, 3, 5]), self.timeline, 8000, 100)
        with self.assertRaisesRegex(ValueError, "unexpected detected cuts: 2.520s"):
            check_scene_cuts(self.scenes([0, 2.5, 2.52, 5]), self.timeline, 8000, 100)

    def test_paired_blend_and_additional_track(self):
        timeline = self.tmp / "blend.csv"
        timeline.write_text(
            "event_id,track_type,track_id,timeline_in_s,timeline_out_s,transition_in,transition_out\n"
            "overlay,video,extra,0,8,cut,cut\n"
            "audio,music,main,0,8,cut,cut\n"
            "B,video,main,2.5,5,dissolve:0.5,cut\n"
            "A,video,main,0,3,cut,dissolve:0.5\n"
            "C,video,,5,8,cut,cut\n", encoding="utf-8")
        self.assertIn("1 planned", check_scene_cuts(self.scenes([0, 2.7, 5]), timeline, 8000, 100))
        with self.assertRaisesRegex(ValueError, "unexpected detected cuts: 3.500s"):
            check_scene_cuts(self.scenes([0, 3.5, 5]), timeline, 8000, 100)
        timeline.write_text(timeline.read_text().replace("2.5,5,dissolve", "2.5,3.05,dissolve")
                            .replace("C,video,,5,8", "C,video,,3.05,8"), encoding="utf-8")
        self.assertIn("1 planned", check_scene_cuts(self.scenes([0, 2.99, 3.05]), timeline, 8000, 100))

    def test_incomplete_or_malformed_inputs_fail(self):
        for starts, end in (([0, 2.5], 6), ([1, 2.5, 5], 8), ([0, "NaN"], 8), ([0, 2.5, 2.4], 8)):
            with self.subTest(starts=starts), self.assertRaises(ValueError):
                check_scene_cuts(self.scenes(starts, end=end), self.timeline, 8000, 100)
        with self.assertRaisesRegex(ValueError, "non-negative"):
            check_scene_cuts(self.scenes([0]), self.timeline, 8000, -1)
        with self.assertRaisesRegex(ValueError, "timeline does not cover"):
            check_scene_cuts(self.scenes([0, 2.5], end=6), self.timeline, 6000, 100)
        with self.assertRaisesRegex(ValueError, "missing planned cuts: 2.500s, 5.000s"):
            check_scene_cuts(self.scenes([0]), self.timeline, 8000, 100)

    def test_packaged_film_and_subtitles(self):
        with zipfile.ZipFile(ROOT / "dist/dramake.skill") as archive:
            archive.extractall(self.tmp)
        installed = self.tmp / "dramake"
        sample = installed / "assets/examples/last-letter"
        film = ROOT / "examples/last-letter/media/last-letter.mp4"
        for language in ("zh", "en"):
            cmd = [sys.executable, installed / "scripts/check_export.py", film,
                   "--layout", "portrait", "--require-audio", "--srt", sample / f"last-letter.{language}.srt",
                   "--scene-list", sample / "scenes.csv", "--edit-timeline", sample / "edit-timeline.csv"]
            run = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn("3 SRT cue(s), 2 planned hard cut(s) matched", run.stdout)
