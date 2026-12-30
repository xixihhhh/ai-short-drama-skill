"""Exercise the installed data-driven model presets and the public CLI."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/validate_plan.py"
EXAMPLE = ROOT / "skills/dramake/assets/examples/model-shots.json"
sys.path.insert(0, str(ROOT / "skills/dramake/scripts"))
from model_shots import check_model_shots


class StoryboardTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "model-shots.json"
        self.plan = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        self.seed, self.flash, self.wan, self.kling, self.h3 = self.plan["shots"]

    def check(self, shot, code=None):
        self.path.write_text(json.dumps({"schema": "dramake.model-shots.v1", "shots": [shot]}))
        report = check_model_shots(self.path)
        if code:
            self.assertIn(code, [i["code"] for i in report["issues"]], report)
            self.assertFalse(report["ok"])
            self.assertEqual(report["prompts"], [])
        else:
            self.assertTrue(report["ok"], report)
            self.assertEqual(len(report["prompts"]), 1)
        return report

    def test_real_examples_render_model_specific_timed_prompts_and_hide_urls(self):
        report = check_model_shots(EXAMPLE)
        self.assertEqual(report["summary"], {"shots": 5, "conflicts": 0})
        self.assertNotIn("media.example.org", json.dumps(report))
        for i, token in enumerate(("Video 1 controls", "rehearsal", "Re-anchor", "same axis", "consonants")):
            prompt = report["prompts"][i]["prompt"]
            self.assertIn(token, prompt)
            self.assertIn("[0s]", prompt)
            self.assertIn(self.plan["shots"][i]["exit_state"], prompt)
        self.assertIn("Mei says", report["prompts"][0]["prompt"])
        self.assertIn("metal click", report["prompts"][0]["prompt"])

    def test_all_boundaries_and_feasible_splits(self):
        for source, low, high in zip(self.plan["shots"], [4, 4, 5, 10, 2], [30, 30, 30, 45, 15]):
            shot = deepcopy(source)
            shot["beats"] = shot["beats"][:1]
            for length in (low, high, low - 1, high + 1, high * 3 + 1, high * 100_000):
                with self.subTest(model=shot["model"], duration=length):
                    shot["duration_s"] = length
                    if length > high:
                        error = self.check(shot, "split_shot")["issues"][0]
                        self.assertEqual(sum(p["count"] * p["duration_s"] for p in error["split"]), length)
                        self.assertTrue(all(low <= p["duration_s"] <= high for p in error["split"]))
                        self.assertLessEqual(len(error["split"]), 2)
                    elif length < low:
                        self.check(shot, "duration_range")
                    else:
                        self.check(shot)
            self.check(dict(shot, duration_s=high, aspect_ratio="5:7"), "aspect_ratio")

    def test_h3_edit_handles_and_native_audio(self):
        for ratio in ("16:9", "9:16"):
            for length in (2, 3, 4, 15):
                report = self.check(dict(self.h3, aspect_ratio=ratio, duration_s=length, beats=self.h3["beats"][:1]))
                self.assertEqual(report["prompts"][0]["generate_s"], max(4, length))
                self.assertEqual(bool(report["warnings"]), length < 4)
        self.check(dict(self.h3, native_audio=False), "native_audio")
        self.check(dict(self.h3, aspect_ratio="1:1"), "aspect_ratio")

    def test_seedance_reference_capacity_audio_and_frame_switches(self):
        for shot, limits in ((self.seed, [30, 10, 10]), (self.flash, [10, 5, 5])):
            for ref, count in zip(self.seed["references"], limits):
                asset = dict(ref)
                if "duration_s" in asset:
                    asset["duration_s"] = 2
                with self.subTest(model=shot["model"], kind=ref["type"]):
                    self.check(dict(shot, references=[asset] * count))
                    self.check(dict(shot, references=[asset] * (count + 1)), "reference_count")
            self.check(dict(shot, references=[dict(self.seed["references"][1], duration_s=16)] * 2), "reference_total")
            self.check(dict(shot, native_audio=False), "audio_disabled")
            frame = dict(shot, mode="first_frame", first_frame="https://example.org/in.jpg")
            del frame["references"]
            self.check(frame, "frame_ratio")
            self.check(dict(frame, aspect_ratio="adaptive"))
        silent = dict(self.seed, references=self.seed["references"][:1], native_audio=False,
                      beats=[{"at_s": 0, "action": "turn"}])
        self.assertIn("Silent output", self.check(silent)["prompts"][0]["prompt"])

    def test_wan_and_kling_require_correct_frame_roles_and_https(self):
        for shot in (self.wan, self.kling):
            for field in ("first_frame", "last_frame"):
                incomplete = dict(shot)
                del incomplete[field]
                self.check(incomplete, "keyframe_combination")
                for url in ("file:///tmp/asset.png", "http://example.org/end", "https://user@example.org/end",
                            "https://example.org/end?token=private", "https://example.org:bad/end",
                            "https://[bad", " https://example.org/x", "https:///end", "https://bad host/x"):
                    with self.subTest(field=field, url=url):
                        self.check(dict(shot, **{field: url}), "reference_https")
            self.check(dict(shot, references=self.seed["references"]), "reference_combination")
            self.check(dict(shot, mode="t2v"), "keyframe_combination")
        self.check(dict(self.kling, mode="r2v"), "mode")

    def test_wan_reference_budget_and_combinations(self):
        shot = dict(self.seed, model="wan-3.0", duration_s=25)
        self.check(shot)
        self.check(dict(shot, duration_s=26), "video_budget")
        self.check(dict(shot, references=[]), "references_required")
        self.check(dict(shot, references=[dict(shot["references"][0], url="http://example.org/a.jpg")]), "reference_https")
        self.check(dict(shot, references=[dict(shot["references"][1], duration_s=16)]), "reference_duration")
        self.check(dict(shot, references=[None]), "reference_fields")

    def test_reject_unknown_fields_bad_beats_and_wrong_types(self):
        for fields, code in [
            ({"model": "any"}, "unknown_model"), ({"mode": []}, "mode"), ({"native_audio": 1}, "native_audio"),
            ({"duration_s": True}, "duration_range"), ({"duration_s": 6.5}, "duration_range"),
            ({"speaker": "unbound"}, "unknown_field"), ({"camera": ""}, "missing_direction"),
            ({"beats": []}, "missing_beats"), ({"beats": [None]}, "beat_fields"),
            ({"beats": [{"at_s": 0, "action": "turn", "dialogue": "hi"}]}, "speaker_binding"),
            ({"beats": [{"at_s": 1, "action": "turn"}]}, "beat_time"),
            ({"beats": self.h3["beats"] + [{"at_s": 5, "action": "end"}]}, "beat_time"),
        ]:
            with self.subTest(code=code):
                self.check(dict(self.h3, **fields), code)

    def test_cli_combined_report_and_invalid_json(self):
        def run():
            return subprocess.run([sys.executable, SCRIPT, "--model-shots", self.path, "--report-json", "-",
                                   "--continuity-bible", EXAMPLE.with_name("continuity-bible.json")],
                                  capture_output=True, text=True)
        for value in ('{"shots":[],"shots":[]}', 'NaN', 'null', '{"schema":"bad"}'):
            self.path.write_text(value)
            proc = run()
            self.assertEqual(proc.returncode, 1)
            self.assertEqual(json.loads(proc.stdout)["issues"][0]["code"], "invalid_model_shots")
        self.plan["shots"].append(self.seed)
        self.path.write_text(json.dumps(self.plan))
        report = json.loads(run().stdout)
        self.assertFalse(report["ok"])
        self.assertEqual(report["model_report"]["issues"][0]["code"], "shot_id")
        self.assertEqual(report["continuity_patch"]["edits"], [])

    def test_unpacked_skill_runs_the_same_examples(self):
        with zipfile.ZipFile(ROOT / "dist/dramake.skill") as archive:
            archive.extractall(self.path.parent)
        proc = subprocess.run([sys.executable, "scripts/validate_plan.py", "--model-shots",
                               "assets/examples/model-shots.json", "--report-json", "-"],
                              cwd=self.path.parent / "dramake", capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(json.loads(proc.stdout), check_model_shots(EXAMPLE))
