"""End-to-end validation tests covering all 6 Runnable Production Packs plus the 30s Quick-Try pack."""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def run_script(script_rel: str, *args: object) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(ROOT / script_rel), *[str(a) for a in args]],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        check=False,
    )


class ExampleProductionPacksTests(unittest.TestCase):
    def test_four_upgraded_story_production_packs_validate_and_export_manifests(self):
        packs = [
            (
                "live-action-90s",
                [
                    "--block-manifest", "examples/live-action-90s/block-manifest.csv",
                    "--shot-plan", "examples/live-action-90s/shot-plan.csv",
                    "--timeline", "examples/live-action-90s/edit-timeline.csv",
                    "--cost", "examples/live-action-90s/cost-plan.csv",
                ],
                90.0,
                4,
            ),
            (
                "standalone-90s",
                [
                    "--block-manifest", "examples/standalone-90s/block-manifest.csv",
                    "--shot-plan", "examples/standalone-90s/shot-plan.csv",
                    "--timeline", "examples/standalone-90s/edit-timeline.csv",
                ],
                90.0,
                3,
            ),
            (
                "anthology-episode",
                [
                    "--block-manifest", "examples/anthology-episode/block-manifest.csv",
                    "--shot-plan", "examples/anthology-episode/shot-plan.csv",
                    "--timeline", "examples/anthology-episode/edit-timeline.csv",
                ],
                120.0,
                4,
            ),
            (
                "serialized-episode",
                [
                    "--block-manifest", "examples/serialized-episode/block-manifest.csv",
                    "--shot-plan", "examples/serialized-episode/shot-plan.csv",
                    "--timeline", "examples/serialized-episode/edit-timeline.csv",
                    "--story-memory", "examples/serialized-episode/story-memory.csv",
                ],
                90.0,
                4,
            ),
        ]

        for name, validate_args, expected_dur, expected_shots in packs:
            with self.subTest(pack=name):
                res = run_script("scripts/validate_plan.py", *validate_args)
                self.assertEqual(res.returncode, 0, f"{name} failed validation:\n{res.stdout}\n{res.stderr}")
                self.assertIn("validation passed", res.stdout)

                # Also confirm offline EDL + shot-manifest.json v1.0 export without paid media
                with tempfile.TemporaryDirectory() as tmp:
                    edl_path = Path(tmp) / f"{name}.edl"
                    manifest_path = Path(tmp) / "shot-manifest.json"
                    rc = run_script(
                        "scripts/render_roughcut.py",
                        "--timeline", f"examples/{name}/edit-timeline.csv",
                        "--aspect-ratio", "9:16",
                        "--output-edl", edl_path,
                        "--output-manifest", manifest_path,
                    )
                    self.assertEqual(rc.returncode, 0, f"{name} manifest export failed:\n{rc.stdout}\n{rc.stderr}")
                    self.assertTrue(edl_path.is_file())
                    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                    self.assertEqual(manifest["schema_version"], "1.0")
                    self.assertEqual(manifest["source_tool"], "dramake")
                    self.assertEqual(manifest["aspect_ratio"], "9:16")
                    self.assertAlmostEqual(manifest["duration_s"], expected_dur, places=2)
                    self.assertEqual(len(manifest["shots"]), expected_shots)

        # Verify live-action-90s cost-plan also passes estimate_cost.py
        cost_res = run_script("scripts/estimate_cost.py", "examples/live-action-90s/cost-plan.csv")
        self.assertEqual(cost_res.returncode, 0, cost_res.stdout + cost_res.stderr)
        self.assertIn("TOTAL:", cost_res.stdout)

    def test_quick_try_timeline_validates(self):
        res = run_script("scripts/validate_plan.py", "--timeline", "examples/quick-try/edit-timeline.csv")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required for --delivery")
    def test_bundled_media_packs_last_letter_and_edit_handoff_validate_delivery(self):
        r_letter = run_script(
            "scripts/validate_plan.py",
            "--delivery",
            "--timeline", "skills/dramake/assets/examples/last-letter/edit-timeline.csv",
            "--jobs", "skills/dramake/assets/examples/last-letter/generation-jobs.csv",
            "--candidates", "skills/dramake/assets/examples/last-letter/candidate-scorecard.csv",
            "--media-root", "examples/last-letter/media",
        )
        self.assertEqual(r_letter.returncode, 0, r_letter.stdout + r_letter.stderr)

        r_handoff = run_script(
            "scripts/validate_plan.py",
            "--delivery",
            "--timeline", "skills/dramake/assets/examples/edit-handoff/edit-timeline.csv",
            "--jobs", "skills/dramake/assets/examples/edit-handoff/generation-jobs.csv",
            "--candidates", "skills/dramake/assets/examples/edit-handoff/candidate-scorecard.csv",
        )
        self.assertEqual(r_handoff.returncode, 0, r_handoff.stdout + r_handoff.stderr)


if __name__ == "__main__":
    unittest.main()
