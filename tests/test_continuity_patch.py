"""Guarded per-shot repairs. Values, identity and unaffected shots must survive."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "skills/dramake/assets/examples/continuity-bible.json"
sys.path.insert(0, str(ROOT / "skills/dramake/scripts"))
from continuity_bible import check_bible


class RepairTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp = Path(temp.name)
        self.source = self.tmp / "source.json"
        self.patch = self.tmp / "patch.json"
        self.out = self.tmp / "new.json"
        self.bible = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        self.first, self.second = self.bible["episodes"]
        self.line = self.first["script"][0]
        self.mei = self.second["shots"][0]["characters"]["mei"]

    def plan(self):
        self.source.write_text(json.dumps(self.bible), encoding="utf-8")
        original, report = check_bible(self.source)
        self.assertEqual(original, self.bible)
        return report["continuity_patch"]

    def fixed(self, patch):
        before = self.source.read_bytes()
        result, report = check_bible(self.source, patch)
        self.assertTrue(report["ok"], report)
        self.assertEqual(report["continuity_patch"]["edits"], [])
        self.assertEqual(self.source.read_bytes(), before)
        return result

    def run_cli(self, *args, cwd=ROOT):
        return subprocess.run([sys.executable, "scripts/validate_plan.py", "--continuity-bible",
                               self.source, *args], cwd=cwd, text=True, capture_output=True)

    def test_exact_paths_and_original_injury_order_on_shots_and_lines(self):
        self.mei.update(wardrobe="red", injuries=["wrist", "ankle"])
        self.second["shots"][0]["props"]["letter"]["owner"] = "mei"
        self.second["script"][0]["props"]["letter"]["state"] = "open"
        self.line.update(speaker_id="voice-jin", shot_id="E02")
        patch = self.plan()
        self.assertEqual(patch["unresolved"], [])
        edits = {e["path"]: e for e in patch["edits"]}
        self.assertEqual(len(edits), 6)
        self.assertEqual(edits["/episodes/1/shots/0/characters/mei/injuries"]["before"], ["wrist", "ankle"])
        self.assertEqual(edits["/episodes/1/shots/0/props/letter/owner"]["after"], "jin")
        self.assertEqual(edits["/episodes/1/script/0/props/letter/state"]["after"], "sealed")
        for edit in edits.values():
            instruction, data = edit["instruction"].split("\n")
            self.assertIn("every other field and shot unchanged", instruction)
            self.assertEqual(json.loads(data), {k: v for k, v in edit.items() if k != "instruction"})
        self.assertEqual(self.fixed(patch), json.loads(EXAMPLE.read_text()))

    def test_json_pointer_escaping_and_distinct_same_named_shots(self):
        key = "信/封~1"
        self.bible["props"][key] = self.bible["props"].pop("letter")
        for shot in self.first["shots"] + self.second["shots"] + self.second["script"]:
            if "props" in shot:
                shot["props"][key] = shot["props"].pop("letter")
        self.first["shots"][1]["changes"][0]["id"] = key
        expected = deepcopy(self.bible)
        self.second["shots"][0]["props"][key]["owner"] = "unknown"
        patch = self.plan()
        self.assertEqual(patch["edits"][0]["path"], "/episodes/1/shots/0/props/信~1封~01/owner")
        self.assertEqual(self.fixed(patch), expected)

    def test_moving_a_line_keeps_cross_cut_times_text_revision_and_every_shot(self):
        self.line["semantic_revision"] = 4
        self.line["shot_id"] = "E02"
        patch = self.plan()
        self.assertEqual([e["path"] for e in patch["edits"]], ["/episodes/0/script/0/shot_id"])
        corrected = self.fixed(patch)["episodes"][0]
        self.assertEqual(corrected["shots"], self.first["shots"])
        self.assertEqual(corrected["script"][0], dict(self.line, shot_id="E01"))
        self.assertEqual(corrected["script"][1], self.first["script"][1])

    def test_only_clip_an_episode_overrun_and_move_the_overlapping_onset(self):
        self.second["script"][0]["end_s"] = 4.8
        self.first["script"].append(dict(self.line, dialogue_id="ep01.wait", shot_id="E02",
                                         start_s=3.2, end_s=5.2, text="Wait!"))
        patch = self.plan()
        edits = {e["path"]: e["after"] for e in patch["edits"]}
        self.assertEqual(edits, {"/episodes/1/script/0/end_s": 4, "/episodes/0/script/2/start_s": 3.4})
        repaired = self.fixed(patch)
        self.assertEqual(repaired["episodes"][0]["script"][0], self.line)
        self.assertEqual(repaired["episodes"][0]["script"][2]["end_s"], 5.2)

    def test_wrong_onset_does_not_rewrite_a_valid_pre_handoff_observation(self):
        self.line.update(shot_id="E03", props={"letter": {"owner": "mei"}})
        patch = self.plan()
        self.assertEqual([e["path"] for e in patch["edits"]], ["/episodes/0/script/0/shot_id"])
        self.assertEqual(self.fixed(patch)["episodes"][0]["script"][0], dict(self.line, shot_id="E01"))

    def test_false_overlap_from_wrong_voice_does_not_change_timing(self):
        self.first["script"].append(dict(self.line, dialogue_id="ep01.wait", shot_id="E02",
                                         start_s=3.2, end_s=4.2, character_id="jin", text="Wait!"))
        patch = self.plan()
        self.assertEqual([e["path"] for e in patch["edits"]], ["/episodes/0/script/2/speaker_id"])
        self.fixed(patch)

    def test_missing_voice_and_storyboard_voice_are_fixed_once(self):
        self.line.pop("speaker_id")
        self.first["shots"][0]["speaker_ids"] = ["voice-jin"]
        patch = self.plan()
        self.assertEqual([e["op"] for e in patch["edits"]], ["add", "replace"])
        self.assertNotIn("before", patch["edits"][0])
        fixed = self.fixed(patch)["episodes"][0]
        self.assertEqual(fixed["shots"][0]["speaker_ids"], ["voice-jin", "voice-mei"])
        self.assertEqual(fixed["script"][0]["speaker_id"], "voice-mei")

    def test_declared_changes_are_never_rewritten_or_invented(self):
        self.first["shots"][1]["changes"][0]["from"] = "none"
        patch = self.plan()
        self.assertIn("change_conflict", patch["unresolved"])
        self.assertTrue(all("/changes/" not in e["path"] for e in patch["edits"]))
        with self.assertRaises(ValueError):
            check_bible(self.source, patch)

    def test_do_not_invent_identity_or_timing_on_ambiguous_lines(self):
        self.second["script"][0]["dialogue_id"] = self.line["dialogue_id"]
        self.first["script"].append(dict(self.line, dialogue_id="ep01.duplicate"))
        patch = self.plan()
        self.assertCountEqual(patch["unresolved"], ["invalid_dialogue_id", "speaker_overlap"])
        self.assertEqual(patch["edits"], [])
        with self.assertRaises(ValueError):
            check_bible(self.source, patch)

    def test_stale_edits_tampering_and_unrelated_changes(self):
        self.line["speaker_id"] = "voice-jin"
        patch = self.plan()
        for key, value in (("path", "/characters/mei/speaker_id"), ("before", "wrong"),
                           ("after", "voice-jin"), ("shot_id", "E03"), ("instruction", "replace all")):
            edited = deepcopy(patch)
            edited["edits"][0][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                check_bible(self.source, edited)
        self.line["dialogue_id"] = "other"
        self.plan()
        with self.assertRaises(ValueError):
            check_bible(self.source, patch)
        self.line["dialogue_id"] = "ep01.promise"
        self.second["script"][0]["text"] = "Preserve this separate revision."
        self.plan()
        self.assertEqual(self.fixed(patch)["episodes"][1], self.second)

    def test_cli_fails_closed_without_clobbering_existing_files_or_hard_links(self):
        self.mei["wardrobe"] = "red"
        patch = self.plan()
        self.patch.write_text(json.dumps(patch))
        self.out.write_text("approved")
        original = self.source.read_bytes()
        alias = self.tmp / "alias.json"
        import os
        os.link(self.source, alias)
        for flags in (["--continuity-patch", self.source], ["--continuity-patch", alias],
                      ["--apply-patch", self.patch, "--patched-bible", self.source],
                      ["--apply-patch", self.patch, "--patched-bible", self.patch],
                      ["--apply-patch", self.patch, "--patched-bible", self.out],
                      ["--apply-patch", self.patch], ["--patched-bible", self.out],
                      ["--report-json", "-", "--continuity-patch", "-"]):
            with self.subTest(flags=flags):
                result = self.run_cli(*flags)
                self.assertEqual(result.returncode, 2)
                self.assertNotIn("Traceback", result.stderr)
                self.assertEqual(self.source.read_bytes(), original)
                self.assertEqual(self.out.read_text(), "approved")
        for raw in ("null", "{}", '{"edits":[],"edits":[]}', "NaN", "[]"):
            self.patch.write_text(raw)
            dest = self.tmp / "must-not-exist.json"
            result = self.run_cli("--apply-patch", self.patch, "--patched-bible", dest)
            self.assertEqual(result.returncode, 2)
            self.assertFalse(dest.exists())

    def test_installed_archive_exports_patch_and_rechecks_separate_copy(self):
        self.mei["wardrobe"] = "red"
        patch = self.plan()
        with zipfile.ZipFile(ROOT / "dist/dramake.skill") as archive:
            archive.extractall(self.tmp)
        cwd = self.tmp / "dramake"
        result = self.run_cli("--continuity-patch", self.patch, "--report-json", "-", cwd=cwd)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["continuity_patch"], patch)
        self.assertEqual(json.loads(self.patch.read_text()), patch)
        result = self.run_cli("--apply-patch", self.patch, "--patched-bible", self.out,
                              "--report-json", "-", cwd=cwd)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["summary"]["conflicts"], 0)
        self.assertEqual(json.loads(self.out.read_text()), json.loads(EXAMPLE.read_text()))
