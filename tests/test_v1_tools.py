import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/dramake"
sys.path.insert(0, str(SKILL / "scripts"))
from init_project import strip_qa_tables  # noqa: E402


def run_cmd(*args: object) -> subprocess.CompletedProcess[str]:
    return subprocess.run([str(arg) for arg in args], capture_output=True, text=True, check=False)


class EstimateCostTests(unittest.TestCase):
    def _write_cost_csv(self, directory: Path, rows: list[dict[str, str]]) -> Path:
        template = SKILL / "assets/templates/cost-plan.csv"
        with template.open(newline="", encoding="utf-8") as handle:
            headers = next(csv.reader(handle))
        dest = directory / "cost-plan.csv"
        with dest.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=headers)
            writer.writeheader()
            writer.writerows(rows)
        return dest

    def test_root_and_packaged_estimate_cost_match(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            cost_csv = self._write_cost_csv(
                tmp_path,
                [
                    {
                        "route_id": "R1",
                        "blocks": "4",
                        "candidates": "2",
                        "retry_factor": "1.25",
                        "unit_price": "0.15",
                        "currency": "USD",
                        "best_requests": "8",
                        "cap_requests": "12",
                    }
                ],
            )
            root_run = run_cmd(sys.executable, ROOT / "scripts/estimate_cost.py", cost_csv)
            self.assertEqual(root_run.returncode, 0, root_run.stderr)
            self.assertIn("R1: best 8 / expected 10 / cap 12 requests; expected 1.5000, cap 1.8000 USD", root_run.stdout)
            self.assertIn("TOTAL: 1.5000 USD", root_run.stdout)

            with zipfile.ZipFile(ROOT / "dist/dramake.skill") as archive:
                archive.extractall(tmp_path / "pkg")
            pkg_script = tmp_path / "pkg/dramake/scripts/estimate_cost.py"
            self.assertTrue(pkg_script.is_file())
            pkg_run = run_cmd(sys.executable, pkg_script, cost_csv)
            self.assertEqual(pkg_run.returncode, 0, pkg_run.stderr)
            self.assertEqual(root_run.stdout, pkg_run.stdout)

    def test_multiple_currencies_omits_total(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            cost_csv = self._write_cost_csv(
                tmp_path,
                [
                    {"route_id": "R1", "blocks": "2", "candidates": "1", "retry_factor": "1.0", "unit_price": "1.0", "currency": "USD"},
                    {"route_id": "R2", "blocks": "2", "candidates": "1", "retry_factor": "1.0", "unit_price": "7.0", "currency": "CNY"},
                ],
            )
            run = run_cmd(sys.executable, SKILL / "scripts/estimate_cost.py", cost_csv)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn("TOTAL omitted: multiple currencies", run.stdout)


class InitProjectTests(unittest.TestCase):
    def test_scopes_and_template_subsets(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)

            # 1. script scope (3 templates)
            script_dir = base / "proj_script"
            res = run_cmd(
                sys.executable,
                ROOT / "scripts/init_project.py",
                script_dir,
                "--scope",
                "script",
                "--format",
                "live-action-90s",
                "--lang",
                "en",
                "--title",
                "Rainy Platform",
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertTrue((script_dir / "project.yaml").is_file())
            self.assertTrue((script_dir / "bible/production-brief.md").is_file())
            self.assertTrue((script_dir / "bible/character-bible.md").is_file())
            self.assertTrue((script_dir / "episodes/ep01/shot-plan.csv").is_file())
            self.assertTrue((script_dir / "deliverables/script.md").is_file())
            self.assertTrue((script_dir / "qa/gate-checklist.md").is_file())
            self.assertFalse((script_dir / "episodes/ep01/block-manifest.csv").exists())
            self.assertFalse((script_dir / "manifests/cost-plan.csv").exists())

            yaml_text = (script_dir / "project.yaml").read_text(encoding="utf-8")
            self.assertIn('title: "Rainy Platform"', yaml_text)
            self.assertIn("format: live-action-90s", yaml_text)
            self.assertIn("scope: script", yaml_text)
            self.assertIn("lang: en", yaml_text)
            self.assertIn("clean_deliverable: true", yaml_text)

            # 2. pack scope (9 templates, zh)
            pack_dir = base / "proj_pack"
            res = run_cmd(
                sys.executable,
                ROOT / "scripts/init_project.py",
                pack_dir,
                "--scope",
                "pack",
                "--format",
                "serialized",
                "--lang",
                "zh",
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            for rel in (
                "bible/production-brief.md",
                "bible/character-bible.md",
                "bible/voice-bible.csv",
                "episodes/ep01/shot-plan.csv",
                "episodes/ep01/block-manifest.csv",
                "episodes/ep01/audio-continuity.csv",
                "qa/continuity-ledger.csv",
                "manifests/cost-plan.csv",
                "manifests/model-card.yaml",
            ):
                self.assertTrue((pack_dir / rel).is_file(), f"missing {rel}")
            self.assertFalse((pack_dir / "bible/prop-bible.md").exists())
            self.assertFalse((pack_dir / "episodes/ep01/edit-timeline.csv").exists())
            # Verify zh vs en localized template difference
            zh_brief = (pack_dir / "bible/production-brief.md").read_text(encoding="utf-8")
            en_brief = (script_dir / "bible/production-brief.md").read_text(encoding="utf-8")
            self.assertNotEqual(zh_brief, en_brief)
            self.assertTrue(any("\u4e00" <= ch <= "\u9fff" for ch in zh_brief))

            # 3. full scope (all 13 CSVs + 4 MDs + model-card.yaml = 18 templates) + --no-clean-deliverable
            full_dir = base / "proj_full"
            res = run_cmd(
                sys.executable,
                ROOT / "scripts/init_project.py",
                full_dir,
                "--scope",
                "full",
                "--format",
                "anthology",
                "--lang",
                "en",
                "--no-clean-deliverable",
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertFalse((full_dir / "deliverables").exists())
            self.assertFalse((full_dir / "qa").exists())
            csv_files = sorted(p.name for p in full_dir.rglob("*.csv"))
            md_files = sorted(p.name for p in full_dir.rglob("*.md"))
            self.assertEqual(len(csv_files), 13, csv_files)
            self.assertEqual(md_files, ["character-bible.md", "production-brief.md", "prop-bible.md", "qa-report.md"])
            self.assertTrue((full_dir / "manifests/model-card.yaml").is_file())
            self.assertIn("clean_deliverable: false", (full_dir / "project.yaml").read_text(encoding="utf-8"))

    def test_init_project_works_from_packaged_skill(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            with zipfile.ZipFile(ROOT / "dist/dramake.skill") as archive:
                archive.extractall(tmp_path / "pkg")
            dest = tmp_path / "demo"
            res = run_cmd(sys.executable, tmp_path / "pkg/dramake/scripts/init_project.py", dest, "--scope", "full")
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(len(list(dest.rglob("*.csv"))), 13)
            self.assertTrue((dest / "deliverables/prompts.md").is_file())
            self.assertTrue((dest / "qa/qa-report.md").is_file())

    def test_strip_qa_tables_and_clean_script_cli(self):
        dirty = (
            "# Episode 1: Last Train [QA-01]\n\n"
            "<!-- QA: internal review note -->\n"
            "> QA: Pass continuity gate before export.\n\n"
            "## Scene 1: Rainy Platform [GATE-1]\n\n"
            "QA-02: She drops the envelope on the wet bench. (QA: pass)\n\n"
            "| Character | Line |\n"
            "| --- | --- |\n"
            "| Lin | I never mailed it. |\n\n"
            "| Gate | Check Item | Pass/Fail |\n"
            "| --- | --- | --- |\n"
            "| G1 | Identity lock | Pass |\n\n"
            "- [x] Verify QA continuity ledger\n\n"
            "## Self-Check & QA Report\n\n"
            "### Gate Summary\n"
            "| 检查项 | 是否通过 |\n"
            "| --- | --- |\n"
            "| 服装一致 | 通过 |\n\n"
            "## Scene 2: Dawn Mailbox 【门禁-P0】\n\n"
            "```text\n"
            "Close-up of star wax seal in morning rain.\n"
            "```\n\n"
            "## 质检与自检表\n\n"
            "- [x] 门禁核对完成\n"
        )
        cleaned = strip_qa_tables(dirty)
        self.assertIn("# Episode 1: Last Train", cleaned)
        self.assertIn("## Scene 1: Rainy Platform", cleaned)
        self.assertIn("She drops the envelope on the wet bench.", cleaned)
        self.assertIn("| Character | Line |", cleaned)
        self.assertIn("## Scene 2: Dawn Mailbox", cleaned)
        self.assertIn("Close-up of star wax seal in morning rain.", cleaned)
        for removed in ("QA-01", "QA-02", "GATE-1", "Identity lock", "Self-Check", "Gate Summary", "服装一致", "质检与自检表", "internal review note"):
            self.assertNotIn(removed, cleaned)

        with tempfile.TemporaryDirectory() as tmp:
            in_md = Path(tmp) / "draft.md"
            out_md = Path(tmp) / "deliverables/clean.md"
            in_md.write_text(dirty, encoding="utf-8")
            res = run_cmd(sys.executable, ROOT / "scripts/init_project.py", "--clean-script", in_md, out_md)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(out_md.read_text(encoding="utf-8"), cleaned)


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
class RenderRoughcutTests(unittest.TestCase):
    def test_edit_handoff_all_outputs(self):
        handoff_dir = SKILL / "assets/examples/edit-handoff"
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            shot_plan = out / "shot-plan.csv"
            with (SKILL / "assets/templates/shot-plan.csv").open(newline="", encoding="utf-8") as handle:
                headers = next(csv.reader(handle))
            with shot_plan.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=headers)
                writer.writeheader()
                writer.writerow({
                    "shot_id": "SH01",
                    "block_id": "B01",
                    "subject_action": "Color slate shifts from blue opening to red tail",
                    "camera_start": "static",
                    "camera_path": "hold",
                    "camera_end": "static",
                    "directorial_intention": "verify 2x speed and 0.5s dissolve handoff",
                })

            mp4_path = out / "roughcut.mp4"
            html_path = out / "review.html"
            edl_path = out / "roughcut.edl"
            jy_dir = out / "jianying_draft"
            manifest_path = out / "shot-manifest.json"

            res = run_cmd(
                sys.executable,
                ROOT / "scripts/render_roughcut.py",
                handoff_dir / "edit-timeline.csv",
                "--shot-plan",
                shot_plan,
                "--fps",
                "24",
                "--title",
                "Edit Handoff Demo",
                "--burn-timecode",
                "--output-mp4",
                mp4_path,
                "--output-html",
                html_path,
                "--output-edl",
                edl_path,
                "--output-jianying",
                jy_dir,
                "--output-manifest",
                manifest_path,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

            # 1. Verify rendered MP4 via ffprobe (0..3s + 0.5s dissolve + 2.5..7.5s => 7.5s)
            probe = json.loads(
                subprocess.check_output(
                    ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(mp4_path)],
                    text=True,
                )
            )
            video_streams = [s for s in probe["streams"] if s["codec_type"] == "video"]
            self.assertEqual(len(video_streams), 1)
            self.assertAlmostEqual(float(probe["format"]["duration"]), 7.5, delta=0.1)

            # 2. Verify self-contained HTML review board
            html_text = html_path.read_text(encoding="utf-8")
            self.assertNotIn("http://", html_text)
            self.assertNotIn("https://", html_text)
            for marker in ("Edit Handoff Demo", "E01", "E02", "dissolve:0.5", "approved", "7.500s", "reference.mp4"):
                self.assertIn(marker, html_text)

            # 3. Verify CMX3600 EDL
            edl_text = edl_path.read_text(encoding="utf-8")
            self.assertIn("TITLE: Edit Handoff Demo", edl_text)
            self.assertIn("FCM: NON-DROP FRAME", edl_text)
            self.assertIn("D    012", edl_text)
            self.assertIn("M2   REFERENC 048.0", edl_text)
            self.assertIn("* FROM CLIP NAME: reference.mp4", edl_text)

            # 4. Verify Jianying / CapCut draft JSONs (microseconds)
            jy_content = json.loads((jy_dir / "draft_content.json").read_text(encoding="utf-8"))
            jy_meta = json.loads((jy_dir / "draft_meta_info.json").read_text(encoding="utf-8"))
            self.assertEqual(jy_content["id"], jy_meta["draft_id"])
            self.assertEqual(jy_content["duration"], 7_500_000)
            self.assertEqual(jy_meta["tm_duration"], 7_500_000)
            v_tracks = [t for t in jy_content["tracks"] if t["type"] == "video"]
            self.assertEqual(len(v_tracks), 1)
            segs = v_tracks[0]["segments"]
            self.assertEqual(len(segs), 2)
            self.assertEqual(segs[0]["target_timerange"], {"start": 0, "duration": 3_000_000})
            self.assertEqual(segs[0]["source_timerange"], {"start": 0, "duration": 6_000_000})
            self.assertEqual(segs[1]["target_timerange"], {"start": 2_500_000, "duration": 5_000_000})
            self.assertEqual(len(jy_content["materials"]["transitions"]), 1)
            self.assertEqual(jy_content["materials"]["transitions"][0]["duration"], 500_000)

            # 5. Verify unified shot-manifest.json schema
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(manifest["schema_version"], "1.0")
            self.assertEqual(manifest["source_tool"], "dramake")
            self.assertEqual(manifest["fps"], 24.0)
            self.assertEqual(manifest["aspect_ratio"], "4:3")
            self.assertEqual(len(manifest["tracks"]), 1)
            self.assertEqual(len(manifest["shots"]), 2)
            first_shot = manifest["shots"][0]
            for key in (
                "id",
                "source_uri",
                "source_in_s",
                "source_out_s",
                "timeline_in_s",
                "timeline_out_s",
                "speed",
                "transition_in",
                "transition_out",
                "prompt",
                "subtitles",
            ):
                self.assertIn(key, first_shot)
            self.assertIn("Color slate shifts", first_shot["prompt"])

    def test_last_letter_with_audio_srt_and_drop_frame_edl_from_package(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            with zipfile.ZipFile(ROOT / "dist/dramake.skill") as archive:
                archive.extractall(tmp_path / "pkg")
            installed = tmp_path / "pkg/dramake"
            sample = installed / "assets/examples/last-letter"
            media_root = ROOT / "examples/last-letter/media"

            mp4_path = tmp_path / "letter.mp4"
            edl_path = tmp_path / "letter.edl"
            jy_dir = tmp_path / "jy"
            manifest_path = tmp_path / "manifest.json"

            res = run_cmd(
                sys.executable,
                installed / "scripts/render_roughcut.py",
                sample / "edit-timeline.csv",
                "--media-root",
                media_root,
                "--srt",
                sample / "last-letter.en.srt",
                "--burn-srt",
                sample / "last-letter.en.srt",
                "--fps",
                "29.97",
                "--output-mp4",
                mp4_path,
                "--output-edl",
                edl_path,
                "--output-jianying",
                jy_dir,
                "--output-manifest",
                manifest_path,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

            probe = json.loads(
                subprocess.check_output(
                    ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(mp4_path)],
                    text=True,
                )
            )
            stream_types = {s["codec_type"] for s in probe["streams"]}
            self.assertEqual(stream_types, {"video", "audio"})
            self.assertAlmostEqual(float(probe["format"]["duration"]), 8.0, delta=0.15)

            edl_text = edl_path.read_text(encoding="utf-8")
            self.assertIn("FCM: DROP FRAME", edl_text)
            self.assertIn("00:00:02;15", edl_text)

            jy_content = json.loads((jy_dir / "draft_content.json").read_text(encoding="utf-8"))
            text_tracks = [t for t in jy_content["tracks"] if t["type"] == "text"]
            self.assertEqual(len(text_tracks), 1)
            self.assertEqual(len(text_tracks[0]["segments"]), 3)

            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(manifest["aspect_ratio"], "9:16")
            self.assertEqual(len(manifest["shots"][0]["subtitles"]), 1)
            self.assertIn("last train", manifest["shots"][0]["subtitles"][0]["text"])

    def test_invalid_timeline_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad-timeline.csv"
            bad.write_text(
                "event_id,track_type,source_uri,source_in_s,source_out_s,timeline_in_s,timeline_out_s,speed,transition_in,transition_out,track_id\n"
                "E01,video,clip.mp4,0,2,0,2,1,cut,cut,main\n"
                "E02,video,clip.mp4,2,4,3,5,1,cut,cut,main\n",
                encoding="utf-8",
            )
            res = run_cmd(sys.executable, ROOT / "scripts/render_roughcut.py", bad, "--output-edl", Path(tmp) / "out.edl")
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("gap", res.stderr)


class PackageSkillTests(unittest.TestCase):
    def test_verify_package_and_size_budget(self):
        res = run_cmd(sys.executable, ROOT / "scripts/package_skill.py", "--verify")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("verified", res.stdout)

        pkg = ROOT / "dist/dramake.skill"
        self.assertTrue(pkg.is_file())
        self.assertLess(pkg.stat().st_size, 300 * 1024)

        with zipfile.ZipFile(pkg) as archive:
            names = archive.namelist()
        self.assertTrue(all(name.startswith("dramake/") for name in names))
        self.assertNotIn("dramake/assets/examples/last-letter/last-letter.mp4", names)
        self.assertNotIn("dramake/assets/examples/last-letter/storyboard.webp", names)
        self.assertIn("dramake/scripts/estimate_cost.py", names)
        self.assertIn("dramake/scripts/init_project.py", names)
        self.assertIn("dramake/scripts/render_roughcut.py", names)
        self.assertFalse(any("__pycache__" in name or ".DS_Store" in name for name in names))

        # Determinism check: building into a temp file produces byte-identical zip.
        with tempfile.TemporaryDirectory() as tmp:
            rebuilt = Path(tmp) / "rebuilt.skill"
            build_res = run_cmd(sys.executable, ROOT / "scripts/package_skill.py", "--output", rebuilt)
            self.assertEqual(build_res.returncode, 0, build_res.stdout + build_res.stderr)
            h1 = hashlib.sha256(pkg.read_bytes()).hexdigest()
            h2 = hashlib.sha256(rebuilt.read_bytes()).hexdigest()
            self.assertEqual(h1, h2)


if __name__ == "__main__":
    unittest.main()
