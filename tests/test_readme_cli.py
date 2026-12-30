"""End-to-end tests for README offline CLI commands & unified shot-manifest.json v1.0 contract."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
VALID_TRACK_KINDS = {"video", "audio", "subtitle", "overlay"}
VALID_MEDIA_KINDS = {"video", "image"}


def run_cmd(*args: object) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(a) for a in args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


class ScriptPermissionsAndWrappersTests(unittest.TestCase):
    def test_top_level_wrappers_exist_and_scripts_are_executable(self):
        expected_wrappers = (
            "scripts/animatic_builder.py",
            "scripts/budget_router.py",
            "scripts/check_export.py",
            "scripts/estimate_cost.py",
            "scripts/init_project.py",
            "scripts/reference_frames.py",
            "scripts/render_roughcut.py",
            "scripts/validate_plan.py",
        )
        for rel in expected_wrappers:
            path = ROOT / rel
            self.assertTrue(path.is_file(), f"missing top-level wrapper {rel}")
            mode = path.stat().st_mode
            self.assertTrue(mode & stat.S_IXUSR, f"{rel} should be executable (0755)")

        for path in (ROOT / "skills/dramake/scripts").glob("*.py"):
            mode = path.stat().st_mode
            self.assertTrue(mode & stat.S_IXUSR, f"{path.relative_to(ROOT)} should be executable (0755)")


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
class ReadmeCliEndToEndTests(unittest.TestCase):
    def test_readme_init_and_estimate_cost(self):
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "my-drama"
            r1 = run_cmd(sys.executable, "scripts/init_project.py", proj, "--scope", "pack", "--lang", "en", "--clean-deliverable")
            self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
            self.assertTrue((proj / "deliverables").is_dir())
            self.assertTrue((proj / "qa").is_dir())

        r2 = run_cmd(sys.executable, "scripts/estimate_cost.py", "skills/dramake/assets/templates/cost-plan.csv")
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)

    def test_readme_quick_try_out_dir_bundle(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "dramake-try"
            res = run_cmd(
                sys.executable,
                "scripts/render_roughcut.py",
                "--timeline",
                "examples/quick-try/edit-timeline.csv",
                "--out-dir",
                out_dir,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

            # Verify all 5 bundle artifacts exist
            mp4 = out_dir / "roughcut.mp4"
            board = out_dir / "storyboard.html"
            edl = out_dir / "edit.edl"
            jy_content = out_dir / "jianying/draft_content.json"
            jy_meta = out_dir / "jianying/draft_meta_info.json"
            manifest_path = out_dir / "shot-manifest.json"
            for artifact in (mp4, board, edl, jy_content, jy_meta, manifest_path):
                self.assertTrue(artifact.is_file(), f"missing --out-dir artifact {artifact.name}")

            # Verify offline phone-frame storyboard.html
            html_text = board.read_text(encoding="utf-8")
            self.assertNotIn("http://", html_text)
            self.assertNotIn("https://", html_text)
            for marker in (
                '<video id="player"',
                'src="roughcut.mp4"',
                'data-zone="douyin"',
                'data-zone="reels"',
                "Copy Revision Prompt for Agent",
                "一键复制修改指令给 Agent",
                "E01",
                "E02",
                "E03",
            ):
                self.assertIn(marker, html_text)

            # Verify unified shot-manifest.json v1.0 structure
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(manifest["schema_version"], "1.0")
            self.assertEqual(manifest["source_tool"], "dramake")
            self.assertEqual(manifest["aspect_ratio"], "9:16")
            self.assertEqual(len(manifest["shots"]), 3)
            for track in manifest["tracks"]:
                self.assertTrue(isinstance(track.get("id"), str) and track["id"])
                self.assertIn(track.get("kind"), VALID_TRACK_KINDS)
                self.assertTrue(isinstance(track.get("label"), str) and track["label"])
            for shot in manifest["shots"]:
                self.assertIn(shot.get("media_kind"), VALID_MEDIA_KINDS)
                self.assertNotIn("..", shot["source_uri"])
            self.assertIn("dramake", manifest.get("extensions", {}))
            self.assertEqual(manifest["extensions"]["dramake"]["deliverables"]["roughcut_mp4"], "roughcut.mp4")

    def test_readme_validate_delivery_check_export_and_reference_frames(self):
        r_val = run_cmd(
            sys.executable,
            "scripts/validate_plan.py",
            "--delivery",
            "--timeline",
            "skills/dramake/assets/examples/edit-handoff/edit-timeline.csv",
            "--jobs",
            "skills/dramake/assets/examples/edit-handoff/generation-jobs.csv",
            "--candidates",
            "skills/dramake/assets/examples/edit-handoff/candidate-scorecard.csv",
        )
        self.assertEqual(r_val.returncode, 0, r_val.stdout + r_val.stderr)

        r_exp = run_cmd(
            sys.executable,
            "scripts/check_export.py",
            "examples/last-letter/media/last-letter.mp4",
            "--layout",
            "portrait",
            "--require-audio",
            "--srt",
            "skills/dramake/assets/examples/last-letter/last-letter.en.srt",
            "--scene-list",
            "skills/dramake/assets/examples/last-letter/scenes.csv",
            "--edit-timeline",
            "skills/dramake/assets/examples/last-letter/edit-timeline.csv",
        )
        self.assertEqual(r_exp.returncode, 0, r_exp.stdout + r_exp.stderr)
        self.assertIn("portrait", r_exp.stdout)
        self.assertIn("3 SRT cue(s)", r_exp.stdout)

        with tempfile.TemporaryDirectory() as tmp:
            sheet = Path(tmp) / "review.jpg"
            r_ref = run_cmd(
                sys.executable,
                "scripts/reference_frames.py",
                "sheets",
                "skills/dramake/assets/examples/edit-handoff/reference.mp4",
                sheet,
            )
            self.assertEqual(r_ref.returncode, 0, r_ref.stdout + r_ref.stderr)
            self.assertTrue(sheet.is_file())
            self.assertTrue(sheet.with_suffix(".csv").is_file())

    def test_shot_manifest_v1_excludes_audio_from_shots_and_uses_standard_tracks(self):
        """Cross-repo contract assertion: dialogue/music/sfx tracks never leak into shots[]."""
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            # Generate 2s silent video + 2s dialogue wav + 2s music wav
            vid = work / "clip.mp4"
            dlg = work / "dlg.wav"
            bgm = work / "bgm.wav"
            subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=blue:s=360x640:r=24:d=2",
                 "-pix_fmt", "yuv420p", str(vid)],
                check=True,
            )
            subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "sine=frequency=440:duration=2", str(dlg)],
                check=True,
            )
            subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "sine=frequency=220:duration=2", str(bgm)],
                check=True,
            )
            timeline = work / "edit-timeline.csv"
            timeline.write_text(
                "event_id,track_type,block_id,job_id,source_uri,source_in_s,source_out_s,timeline_in_s,timeline_out_s,speed,transition_in,transition_out,qa_status,track_id\n"
                "E01,video,B01,J01,clip.mp4,0,1,0,1,1,cut,cut,approved,main\n"
                "E02,video,B01,J01,clip.mp4,1,2,1,2,1,cut,cut,approved,main\n"
                "A01,dialogue,B01,J01,dlg.wav,0,1.5,0,1.5,1,cut,cut,approved,main\n"
                "M01,music,B01,J01,bgm.wav,0,2,0,2,1,cut,cut,approved,bed\n",
                encoding="utf-8",
            )
            srt = work / "subtitles.srt"
            srt.write_text("1\n00:00:00,000 --> 00:00:01,000\nLine one\n", encoding="utf-8")

            out_dir = work / "dist-review"
            res = run_cmd(
                sys.executable,
                "scripts/render_roughcut.py",
                "--timeline",
                timeline,
                "--out-dir",
                out_dir,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            manifest = json.loads((out_dir / "shot-manifest.json").read_text(encoding="utf-8"))

            # shots[] must ONLY contain primary visual shots E01 and E02
            shot_ids = [s["id"] for s in manifest["shots"]]
            self.assertEqual(shot_ids, ["E01", "E02"])
            for shot in manifest["shots"]:
                self.assertIn(shot["media_kind"], VALID_MEDIA_KINDS)
                self.assertNotIn("track_type", shot)

            # Audio events must live in audio_events[] AND audio tracks' events[]
            audio_ids = {ev["id"] for ev in manifest["audio_events"]}
            self.assertEqual(audio_ids, {"A01", "M01"})

            track_kinds = [t["kind"] for t in manifest["tracks"]]
            self.assertIn("video", track_kinds)
            self.assertIn("audio", track_kinds)
            self.assertIn("subtitle", track_kinds)
            for track in manifest["tracks"]:
                self.assertTrue(track.get("id"))
                self.assertIn(track["kind"], VALID_TRACK_KINDS)
                self.assertTrue(track.get("label"))

            audio_track_event_ids = {
                ev["id"]
                for t in manifest["tracks"]
                if t["kind"] == "audio"
                for ev in t.get("events", [])
            }
            self.assertEqual(audio_track_event_ids, {"A01", "M01"})

            # Dramake director metadata lives in extensions.dramake
            ext = manifest["extensions"]["dramake"]
            self.assertEqual(set(ext["shot_metadata"].keys()), {"E01", "E02"})
            self.assertEqual(ext["blocks"][0]["block_id"], "B01")


if __name__ == "__main__":
    unittest.main()
