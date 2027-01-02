"""Tests for skills/dramake/scripts/animatic_builder.py and docs/animatic-lab.html."""
from __future__ import annotations

import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/dramake/scripts"))
import animatic_builder  # noqa: E402


class AnimaticBuilderTests(unittest.TestCase):
    def _write_sample_manifest(self, directory: Path, *, weak: bool = False, xss: bool = False) -> tuple[Path, Path]:
        if weak:
            shots = [
                {
                    "id": "S01",
                    "title": "Slow static wide room",
                    "timeline_in_s": 0.0,
                    "timeline_out_s": 6.5,
                    "duration_s": 6.5,
                    "shot_size": "MS",
                    "camera_move": "static",
                    "prompt": "Empty hallway sits still.",
                    "characters": ["alex"],
                },
                {
                    "id": "S02",
                    "title": "Another quiet corridor",
                    "timeline_in_s": 6.5,
                    "timeline_out_s": 13.5,
                    "duration_s": 7.0,
                    "shot_size": "MS",
                    "camera_move": "static",
                    "prompt": "Leaves drift calmly outside.",
                    "characters": ["alex"],
                },
            ]
            cues = []
        else:
            title_0 = 'Mei grips key </script><script>alert(1)</script>' if xss else "Dawn platform hook: Mei spots tail"
            shots = [
                {
                    "id": "E01",
                    "title": title_0,
                    "timeline_in_s": 0.0,
                    "timeline_out_s": 2.5,
                    "duration_s": 2.5,
                    "prompt": "Wide shot push-in on platform at dawn as Mei whispers warning",
                    "hook": "Keep the seal intact.",
                    "characters": ["mei"],
                },
                {
                    "id": "E02",
                    "title": "Handoff across frame",
                    "timeline_in_s": 2.5,
                    "timeline_out_s": 5.0,
                    "duration_s": 2.5,
                    "prompt": "Lateral dolly follow as Mei passes the silver key to Jin",
                    "characters": ["mei", "jin"],
                },
                {
                    "id": "E03",
                    "title": "Close-up reveal: duplicate key!",
                    "timeline_in_s": 5.0,
                    "timeline_out_s": 8.0,
                    "duration_s": 3.0,
                    "prompt": "Close-up 85mm whip pan onto Jin's stunned eyes",
                    "characters": ["jin"],
                },
            ]
            cues = [
                {
                    "dialogueId": "ep01.promise",
                    "speaker": "voice-mei",
                    "semanticRevision": 1,
                    "text": "Keep the seal intact.",
                    "startUs": 1_600_000,
                    "endUs": 3_400_000,
                    "segments": [
                        {"clipId": "E01", "assetId": "a1", "timelineUs": [1_600_000, 2_500_000], "sourceUs": [0, 900_000]},
                        {"clipId": "E02", "assetId": "a2", "timelineUs": [2_500_000, 3_400_000], "sourceUs": [0, 900_000]},
                    ],
                },
                {
                    "dialogueId": "ep01.reply",
                    "speaker": "voice-jin",
                    "semanticRevision": 1,
                    "text": "I promise — wait, whose key is this?",
                    "startUs": 5_500_000,
                    "endUs": 7_400_000,
                    "segments": [
                        {"clipId": "E03", "assetId": "a3", "timelineUs": [5_500_000, 7_400_000], "sourceUs": [0, 1_900_000]},
                    ],
                },
            ]

        manifest = {
            "schema_version": "1.0",
            "source_tool": "dramake",
            "project_id": "test-animatic",
            "title": "Test Animatic Episode",
            "fps": 24.0,
            "aspect_ratio": "9:16",
            "duration_s": shots[-1]["timeline_out_s"],
            "tracks": [{"id": "v1", "kind": "video", "label": "Main Video", "event_count": len(shots), "duration_s": shots[-1]["timeline_out_s"]}],
            "shots": shots,
            "audio_events": [],
        }
        dialogues = {
            "schema": "cutbridge.dialogues.v1",
            "projectId": "test-animatic",
            "revision": "r1",
            "fps": {"num": 24, "den": 1, "dropFrame": False},
            "durationUs": int(round(shots[-1]["timeline_out_s"] * 1_000_000)),
            "cues": cues,
        }
        m_path = directory / "shot-manifest.json"
        d_path = directory / "dialogues.v1.json"
        m_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        d_path.write_text(json.dumps(dialogues, indent=2), encoding="utf-8")
        return m_path, d_path

    def test_deterministic_zero_cdn_html_and_diagnostics(self):
        bible = ROOT / "skills/dramake/assets/examples/continuity-bible.json"
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            m_path, d_path = self._write_sample_manifest(work)
            out1 = work / "board1.html"
            out2 = work / "board2.html"

            data1, html1 = animatic_builder.build_animatic_file(
                m_path, dialogues_path=d_path, continuity_bible_path=bible, episode_id="ep01", output_html=out1
            )
            _, html2 = animatic_builder.build_animatic_file(
                m_path, dialogues_path=d_path, continuity_bible_path=bible, episode_id="ep01", output_html=out2
            )

            self.assertEqual(html1, html2, "animatic HTML output must be deterministic")
            self.assertNotIn("http://", html1)
            self.assertNotIn("https://", html1)

            diag = data1["diagnostics"]
            self.assertGreaterEqual(diag["hook_3s"]["score"], 75)
            self.assertEqual(diag["hook_3s"]["grade"], "strong")
            self.assertTrue(diag["cliffhanger"]["passed"])
            self.assertEqual(diag["continuity"]["status"], "verified")
            self.assertEqual(diag["continuity"]["conflicts"], 0)
            self.assertEqual(len(diag["pacing_curve"]), 3)
            cast_names = {c["character"] for c in diag["cast_share"]}
            self.assertEqual(cast_names, {"mei", "jin"})

            # Check camera move inference across shots
            moves = [s["camera_move"] for s in data1["shots"]]
            self.assertEqual(moves, ["push", "track", "whip"])
            self.assertEqual(data1["shots"][2]["shot_size"], "CU")
            self.assertEqual(data1["shots"][2]["focal_length_mm"], 85)

            # Check cross-cut dialogue preserved
            self.assertTrue(data1["dialogues"][0]["cross_cut"])

    def test_weak_pacing_and_continuity_conflicts_are_flagged(self):
        conflicts_bible = ROOT / "skills/dramake/assets/examples/continuity-conflicts.json"
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            weak_m, weak_d = self._write_sample_manifest(work, weak=True)
            weak_data = animatic_builder.build_animatic_data(weak_m, dialogues_path=weak_d)
            self.assertLess(weak_data["diagnostics"]["hook_3s"]["score"], 55)
            self.assertEqual(weak_data["diagnostics"]["hook_3s"]["grade"], "weak")
            self.assertFalse(weak_data["diagnostics"]["cliffhanger"]["passed"])
            self.assertEqual(weak_data["diagnostics"]["continuity"]["status"], "unlinked")

            # Conflicts bible integration
            m_path, d_path = self._write_sample_manifest(work)
            conflict_data = animatic_builder.build_animatic_data(
                m_path, dialogues_path=d_path, continuity_bible_path=conflicts_bible, episode_id="ep01"
            )
            self.assertEqual(conflict_data["diagnostics"]["continuity"]["status"], "conflicts")
            self.assertGreater(conflict_data["diagnostics"]["continuity"]["conflicts"], 0)

    def test_xss_escaping_and_cli_wrapper(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            m_path, d_path = self._write_sample_manifest(work, xss=True)
            out_html = work / "safe.html"
            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts/animatic_builder.py"),
                    "--manifest", str(m_path),
                    "--dialogues", str(d_path),
                    "--lang", "zh",
                    "--output", str(out_html),
                    "--report-json", "-",
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            report = json.loads(proc.stdout)
            self.assertEqual(report["schema"], "dramake.animatic.v1")
            html_body = out_html.read_text(encoding="utf-8")
            self.assertNotIn("<script>alert(1)</script>", html_body)
            self.assertNotIn("http://", html_body)
            self.assertNotIn("https://", html_body)
            self.assertIn('lang="zh"', html_body)

    def test_animatic_lab_page_canonical_and_site_links(self):
        lab_path = ROOT / "docs/animatic-lab.html"
        self.assertTrue(lab_path.is_file())
        lab = lab_path.read_text(encoding="utf-8")
        self.assertIn('<link rel="canonical" href="https://xixihhhh.github.io/ai-short-drama-skill/animatic-lab.html">', lab)
        self.assertIn('id="export-html-btn"', lab)
        self.assertIn('id="play-btn"', lab)
        self.assertIn('id="pace-svg"', lab)
        self.assertIn('data-sample="silver-key"', lab)
        self.assertIn('data-sample="last-letter"', lab)
        self.assertIn('data-sample="rooftop"', lab)
        self.assertIn('id="f-model"', lab)
        for model_opt in ("happywan", "magi-2", "magi-2.5", "muse-video-2", "veo-3.1", "vidu-q3", "ltx-2", "ltx-2.5-fast", "ltx-2.5-pro"):
            self.assertIn(f'value="{model_opt}"', lab)

        # Verify all HTML pages under docs/ carry strict self-referencing canonicals
        expected_canonicals = {
            "index.html": "https://xixihhhh.github.io/ai-short-drama-skill/",
            "zh.html": "https://xixihhhh.github.io/ai-short-drama-skill/zh.html",
            "continuity-lab.html": "https://xixihhhh.github.io/ai-short-drama-skill/continuity-lab.html",
            "animatic-lab.html": "https://xixihhhh.github.io/ai-short-drama-skill/animatic-lab.html",
        }
        for page_name, expected_url in expected_canonicals.items():
            text = (ROOT / "docs" / page_name).read_text(encoding="utf-8")
            match = re.search(r'<link rel="canonical" href="([^"]+)">', text)
            self.assertIsNotNone(match, f"{page_name} missing canonical")
            self.assertEqual(match.group(1), expected_url, f"{page_name} canonical mismatch")

        # Verify site entrypoints & sitemap
        self.assertIn("animatic-lab.html", (ROOT / "docs/index.html").read_text(encoding="utf-8"))
        self.assertIn("animatic-lab.html?lang=zh", (ROOT / "docs/zh.html").read_text(encoding="utf-8"))
        self.assertIn("https://xixihhhh.github.io/ai-short-drama-skill/animatic-lab.html", (ROOT / "docs/sitemap.xml").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
