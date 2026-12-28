"""Keep the offline storyboard and every supported edit aligned with the real CLI."""
import itertools
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
BIBLE = DOCS / "continuity/continuity-bible.json"
LAB = (DOCS / "continuity-lab.html").read_text(encoding="utf-8")


def script(name):
    return re.search(r'<script [^>]*id="' + name + r'">(.*?)</script>', LAB, re.S)[1]


class ContinuityLabTests(unittest.TestCase):
    def test_bundled_story_and_dialogue_export(self):
        self.assertEqual(json.loads(script("story")), json.loads(BIBLE.read_text(encoding="utf-8")))
        with tempfile.TemporaryDirectory() as tmp:
            manifest = Path(tmp) / "shot-manifest.json"
            subprocess.run([sys.executable, "scripts/render_roughcut.py",
                            "docs/continuity/edit-timeline.csv", "--continuity-bible", BIBLE,
                            "--episode-id", "ep01", "--output-manifest", manifest],
                           check=True, cwd=ROOT, capture_output=True)
            table = json.loads(script("dialogues"))
            self.assertEqual(table, json.loads(manifest.read_text())["dialogues"])
            self.assertEqual(table, json.loads((manifest.parent / "dialogues.v1.json").read_text()))

    @unittest.skipUnless(shutil.which("node"), "Node.js required to run the browser rules")
    def test_all_edits_match_cli_reports_and_exit_codes(self):
        keys = ["owner", "coat", "scar", "duplicate"]
        cases = [dict(zip(keys, flags)) for flags in itertools.product([False, True], repeat=4)]
        probe = script("rules") + """
const input = JSON.parse(require("node:fs").readFileSync(0, "utf8"));
console.log(JSON.stringify(input.cases.map(edits => {
  const bible = structuredClone(input.story);
  const report = checkEdit(bible, edits);
  return {bible, report};
})));
"""
        results = json.loads(subprocess.run(
            ["node", "-e", probe], text=True, check=True, capture_output=True,
            input=json.dumps({"story": json.loads(script("story")), "cases": cases})).stdout)
        self.assertEqual(len(results), len(cases))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "continuity-bible.json"
            for edits, result in zip(cases, results):
                with self.subTest(edits=edits):
                    path.write_text(json.dumps(result["bible"]), encoding="utf-8")
                    cli = subprocess.run([sys.executable, "scripts/validate_plan.py",
                                          "--continuity-bible", path, "--report-json", "-"],
                                         cwd=ROOT, capture_output=True, text=True)
                    self.assertEqual(cli.returncode, int(any(edits.values())), cli.stderr)
                    self.assertEqual(result["report"], json.loads(cli.stdout))
                    self.assertEqual(len(result["report"]["issues"]), sum(edits.values()))
