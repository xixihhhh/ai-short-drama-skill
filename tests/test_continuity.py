"""End-to-end continuity, dialogue identity and timebase regressions."""
from __future__ import annotations

import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
BIBLE = ROOT / "skills/dramake/assets/examples/continuity-bible.json"
TIMELINE = ROOT / "examples/quick-try/edit-timeline.csv"


def run(script, *args):
    return subprocess.run([sys.executable, str(ROOT / "scripts" / script), *map(str, args)],
                          cwd=ROOT, capture_output=True, text=True, check=False)


class ContinuityTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.bible = json.loads(BIBLE.read_text(encoding="utf-8"))
        self.first, self.last = self.bible["episodes"]
        self.path = self.tmp / "continuity-bible.json"

    def check(self, ok=False):
        self.path.write_text(json.dumps(self.bible), encoding="utf-8")
        md = self.tmp / "reports" / "result.md"
        result = run("validate_plan.py", "--continuity-bible", self.path,
                     "--report-json", "-", "--report-markdown", md)
        self.assertEqual(result.returncode, 0 if ok else 1, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["ok"], ok)
        self.assertEqual(report["summary"]["conflicts"], len(report["issues"]))
        text = md.read_text(encoding="utf-8")
        self.assertIn("PASS" if ok else "CONFLICTS", text)
        for issue in report["issues"]:
            self.assertIn(issue["code"], text)
        return report

    def test_handoff_is_effective_after_the_shot_and_survives_an_off_camera_gap(self):
        self.first["script"][0]["props"] = {"letter": {"owner": "mei"}}
        self.first["shots"][2].pop("props")
        self.last.pop("start_s")
        self.assertEqual(self.check(True)["summary"],
                         {"episodes": 2, "shots": 4, "dialogues": 3, "changes": 1, "conflicts": 0})

    def test_all_cross_episode_conflicts_have_codes_and_origin(self):
        shot = self.last["shots"][0]
        shot["characters"]["mei"] = {"wardrobe": "red | <coat>", "injuries": []}
        shot["props"]["letter"] = {"state": "open", "owner": "mei"}
        self.last["script"][0]["speaker_id"] = "voice-mei"
        self.last["start_s"] = 7.999
        report = self.check()
        issues = {i["code"]: i for i in report["issues"]}
        self.assertEqual(set(issues), {"episode_overlap", "speaker_mismatch", "storyboard_speaker",
                                      "prop_owner_mismatch", "prop_state_mismatch",
                                      "wardrobe_mismatch", "injuries_mismatch"})
        owner = issues["prop_owner_mismatch"]
        self.assertEqual((owner["episode_id"], owner["shot_id"], owner["expected"],
                          owner["actual"], owner["established_at"]), ("ep02", "E01", "jin", "mei", "ep01/E02"))
        self.assertIn("red &#124; &lt;coat&gt;", (self.tmp / "reports/result.md").read_text())

    def test_unapproved_change_does_not_rewrite_canon(self):
        self.first["shots"][1]["changes"][0]["from"] = "none"
        self.last["script"][0]["props"]["letter"]["state"] = "burned"
        issues = self.check()["issues"]
        self.assertIn("change_conflict", [i["code"] for i in issues])
        self.assertEqual(sum(i["code"] == "prop_owner_mismatch" for i in issues), 2)
        self.assertEqual(issues[-1]["code"], "prop_state_mismatch")

    def test_boundary_onset_and_same_speaker_overlap(self):
        first_line = self.first["script"][0]
        first_line["start_s"] = 2.5
        self.first["script"].append(dict(first_line, dialogue_id="ep01.more", shot_id="E02"))
        self.first["shots"][2]["start_s"] = 4.999999
        self.last["script"][0]["end_s"] = 4.1
        errors = [e["code"] for e in self.check()["issues"]]
        self.assertCountEqual(errors, ["shot_overlap", "speaker_overlap", "dialogue_timeline", "dialogue_timeline"])

    def test_known_speakers_and_distinct_episode_and_dialogue_ids(self):
        self.bible["characters"]["jin"]["speaker_id"] = "voice-mei"
        self.last["script"][0]["dialogue_id"] = "ep01.promise"
        self.bible["episodes"].append(self.first)
        codes = {i["code"] for i in self.check()["issues"]}
        self.assertTrue({"duplicate_speaker", "duplicate_episode", "invalid_dialogue_id"} <= codes)

    def test_invalid_json_and_ill_typed_fields_are_structured_failures(self):
        for raw in ('{"schema":1,"schema":2}', 'NaN', 'null', '{"schema":"wrong"}', '{'):
            with self.subTest(raw=raw):
                self.path.write_text(raw)
                proc = run("validate_plan.py", "--continuity-bible", self.path, "--report-json", "-")
                self.assertEqual(proc.returncode, 1)
                self.assertEqual(json.loads(proc.stdout)["issues"][0]["code"], "invalid_bible")
        self.first["shots"][0].update(start_s=True, injuires=[])
        self.last["shots"][0]["props"] = ["letter"]
        self.last["script"][0]["speaker_id"] = {}
        self.assertIn("unknown_field", [i["code"] for i in self.check()["issues"]])

    def test_reports_cannot_overwrite_inputs_or_each_other(self):
        self.path.write_text(json.dumps(self.bible))
        before = self.path.read_bytes()
        for dest in (self.path, self.tmp / "report.json"):
            proc = run("validate_plan.py", "--continuity-bible", self.path,
                       "--report-json", dest, "--report-markdown", self.tmp / "report.json")
            self.assertNotEqual(proc.returncode, 0)
        self.assertEqual(self.path.read_bytes(), before)


class DialogueTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.srt = self.tmp / "en.srt"
        self.srt.write_text("1\n00:00:01,600 --> 00:00:02,400\nWait.\n\n"
                            "2\n00:00:02,400 --> 00:00:02,800\nWait.\n", encoding="utf-8")
        self.timeline = self.tmp / "edit-timeline.csv"
        self.timeline.write_text("event_id,track_type,source_uri,source_in_s,source_out_s,timeline_in_s,timeline_out_s,speed\n"
                                 "shot1,video,take.mov,10,14,0,2,2\n"
                                 "shot2,video,take.mov,30,31,2,4,0.5\n")
        self.output = self.tmp / "example.shot-manifest.json"
        self.sidecar = self.tmp / "dialogues.v1.json"

    def render(self, *args, timeline=None):
        proc = run("render_roughcut.py", timeline or self.timeline, "--output-manifest", self.output, *args)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        manifest = json.loads(self.output.read_text())
        self.assertEqual(manifest["dialogues"], json.loads(self.sidecar.read_text()))
        self.assertEqual(manifest["extensions"]["dramake"]["deliverables"]["dialogues"], self.sidecar.name)
        return manifest

    def test_one_utterance_across_different_speeds_and_offsets(self):
        manifest = self.render("--srt", self.srt, "--fps", 29.97)
        table = manifest["dialogues"]
        self.assertEqual(table["schema"], "cutbridge.dialogues.v1")
        self.assertEqual(table["fps"], {"num": 30000, "den": 1001, "dropFrame": True})
        first, second = table["cues"]
        self.assertNotEqual(first["dialogueId"], second["dialogueId"])
        self.assertEqual(first["identity"], "local")
        self.assertEqual((first["startUs"], first["endUs"]), (1600000, 2400000))
        self.assertEqual([s["sourceUs"] for s in first["segments"]], [[13200000, 14000000], [30000000, 30200000]])
        self.assertEqual([s["timelineUs"] for s in first["segments"]], [[1600000, 2000000], [2000000, 2400000]])
        self.assertEqual(len({s["assetId"] for s in first["segments"]}), 1)
        pairs = [s["subtitles"][0] for s in manifest["shots"]]
        self.assertEqual([f["fragment_index"] for f in pairs], [0, 1])
        self.assertEqual({f["dialogue_id"] for f in pairs}, {first["dialogueId"]})
        self.assertEqual([(f["start_s"], f["end_s"]) for f in pairs], [(1.6, 2), (2, 2.4)])
        self.assertEqual(manifest["tracks"][-1]["events"][0]["end_s"], 2.4)
        self.assertEqual(manifest, self.render("--srt", self.srt, "--fps", 29.97))

    def test_millisecond_fragments_are_not_dropped_at_cut(self):
        self.srt.write_text("1\n00:00:01,999 --> 00:00:02,001\n一\n\n2\n00:00:02,001 --> 00:00:04,000\n二\n")
        doc = self.render("--srt", self.srt)
        self.assertEqual([len(s["subtitles"]) for s in doc["shots"]], [1, 2])
        self.assertEqual([f["timelineUs"] for f in doc["dialogues"]["cues"][0]["segments"]],
                         [[1999000, 2000000], [2000000, 2001000]])

    def test_explicit_map_is_stable_across_retiming_and_translation(self):
        mapping = self.tmp / "map.csv"
        mapping.write_text("cue_index,dialogue_id,speaker_id,semantic_revision\n2,B2,Jin,3\n1,A1,Mei,1\n")
        args = ("--srt", self.srt, "--dialogue-map", mapping, "--project-id", "show-a")
        before = self.render(*args, "--revision", "en")["dialogues"]
        self.srt.write_text(self.srt.read_text().replace("Wait.", "等等。").replace("01,600", "01,800"))
        after = self.render(*args, "--revision", "zh")["dialogues"]
        for table in (before, after):
            self.assertEqual(table["projectId"], "show-a")
            self.assertEqual([(c["dialogueId"], c["speaker"], c["semanticRevision"]) for c in table["cues"]],
                             [("A1", "Mei", 1), ("B2", "Jin", 3)])
            self.assertNotIn("identity", table["cues"][0])
        self.assertNotEqual(before["cues"][0]["startUs"], after["cues"][0]["startUs"])
        self.assertEqual(after["cues"][0]["text"], "等等。")

    def test_export_script_supersedes_sibling_srt_and_keeps_author_id(self):
        table = self.render("--continuity-bible", BIBLE, "--episode-id", "ep01", timeline=TIMELINE)["dialogues"]
        self.assertEqual(table["projectId"], "last-letter")
        self.assertEqual([c["dialogueId"] for c in table["cues"]], ["ep01.promise", "ep01.reply"])
        self.assertEqual(len(table["cues"][0]["segments"]), 2)
        self.assertEqual(table["cues"][0]["speaker"], "voice-mei")

    def test_installed_archive_keeps_language_maps_and_validates_offline(self):
        with zipfile.ZipFile(ROOT / "dist/dramake.skill") as archive:
            archive.extractall(self.tmp)
        installed = self.tmp / "dramake"
        sample = installed / "assets/examples/last-letter"
        result = subprocess.run(
            [sys.executable, "scripts/validate_plan.py", "--continuity-bible",
             "assets/examples/continuity-bible.json", "--report-json", "-"],
            cwd=installed, capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(json.loads(result.stdout)["ok"])
        for lang in ("en", "zh"):
            result = subprocess.run(
                [sys.executable, "scripts/render_roughcut.py", str(sample / "edit-timeline.csv"),
                 "--srt", str(sample / f"last-letter.{lang}.srt"), "--output-dialogues", str(self.sidecar)],
                cwd=installed, capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, 0, result.stderr)
            table = json.loads(self.sidecar.read_text())
            self.assertEqual([c["dialogueId"] for c in table["cues"]],
                             ["letter.departure", "letter.seal", "letter.reply"])
            self.assertTrue(all("identity" not in c for c in table["cues"]))
            self.assertTrue(all(len(c["segments"]) == 1 for c in table["cues"]))

    def test_dissolve_keeps_both_source_intersections_without_duplicating_the_line(self):
        self.srt.write_text("1\n00:00:01,900 --> 00:00:03,200\nOne line.\n")
        timeline = ROOT / "skills/dramake/assets/examples/edit-handoff/edit-timeline.csv"
        manifest = self.render("--srt", self.srt, timeline=timeline)
        self.assertEqual(len(manifest["dialogues"]["cues"]), 1)
        segments = manifest["dialogues"]["cues"][0]["segments"]
        self.assertEqual([s["timelineUs"] for s in segments], [[1900000, 3000000], [2500000, 3200000]])
        self.assertEqual([s["sourceUs"] for s in segments], [[3800000, 6000000], [30000000, 30700000]])

    def test_timed_caption_row_without_srt(self):
        with self.timeline.open(newline="") as source:
            reader = csv.DictReader(source)
            rows = list(reader)
        with self.timeline.open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=reader.fieldnames + ["dialogue_id", "text", "speaker_id"])
            writer.writeheader()
            writer.writerows(rows)
            writer.writerow(dict(rows[0], event_id="D1", track_type="caption", text="Hi", speaker_id="alex",
                                 dialogue_id="intro", timeline_in_s=1, timeline_out_s=3))
        manifest = self.render()
        self.assertEqual(len(manifest["shots"]), 2)
        self.assertEqual(manifest["dialogues"]["cues"][0]["dialogueId"], "intro")
        self.assertEqual(manifest["dialogues"]["cues"][0]["speaker"], "alex")

    def test_standalone_and_silent_outputs(self):
        self.assertEqual(self.render()["dialogues"]["cues"], [])
        standalone = self.tmp / "subdir" / "only.json"
        result = run("render_roughcut.py", self.timeline, "--srt", self.srt, "--output-dialogues", standalone)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(json.loads(standalone.read_text())["cues"]), 2)

    def test_invalid_inputs_fail_before_any_outputs(self):
        mapping = self.tmp / "map.csv"
        mapping.write_text("cue_index,dialogue_id,speaker_id\n1,dup,mei\n2,dup,jin\n")
        for args in (("--dialogue-map", mapping), ("--episode-id", "ep01"),
                     ("--continuity-bible", BIBLE, "--episode-id", "ep01"), ("--output-dialogues", self.output),
                     ("--output-dialogues", self.srt), ("--fps", 1001)):
            result = run("render_roughcut.py", self.timeline, "--srt", self.srt, "--output-manifest", self.output, *args)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(self.output.exists())
            self.assertFalse(self.sidecar.exists())
        for end in ("01,600", "01,000", "04,001"):
            self.srt.write_text(f"1\n00:00:01,600 --> 00:00:{end}\nTest\n")
            result = run("render_roughcut.py", self.timeline, "--srt", self.srt, "--output-manifest", self.output)
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn("Traceback", result.stderr)
            self.assertFalse(self.output.exists())
