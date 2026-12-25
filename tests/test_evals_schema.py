"""Schema and negative-case tests for structured evals/evals.json and evals/check_evals.py."""
from __future__ import annotations

import copy
import json
from pathlib import Path
import stat
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
CHECK_SCRIPT = ROOT / "evals" / "check_evals.py"
EVALS_PATH = ROOT / "evals" / "evals.json"

sys.path.insert(0, str(ROOT / "evals"))
import check_evals  # noqa: E402


class StructuredEvalsSchemaTests(unittest.TestCase):
    def test_check_evals_cli_passes_and_is_executable(self):
        self.assertTrue(CHECK_SCRIPT.is_file())
        self.assertTrue(CHECK_SCRIPT.stat().st_mode & stat.S_IXUSR, "evals/check_evals.py must be executable (0755)")

        proc = subprocess.run(
            [sys.executable, str(CHECK_SCRIPT), "--json"],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        summary = json.loads(proc.stdout)
        self.assertEqual(summary["eval_count"], 30)
        self.assertGreaterEqual(summary["total_expectations"], 90)
        self.assertGreaterEqual(summary["total_deterministic_checks"], 60)
        self.assertEqual(set(summary["categories"].keys()), check_evals.ALLOWED_CATEGORIES)

    def test_validator_rejects_duplicate_ids_missing_expectations_and_missing_files(self):
        base = json.loads(EVALS_PATH.read_text(encoding="utf-8"))

        # Duplicate ID
        dup = copy.deepcopy(base)
        dup["evals"][1]["id"] = dup["evals"][0]["id"]
        errors, _ = check_evals.validate_evals_data(dup, root=ROOT)
        self.assertTrue(any("duplicate id" in e for e in errors), errors)

        # Empty expectations
        empty_exp = copy.deepcopy(base)
        empty_exp["evals"][0]["expectations"] = []
        errors, _ = check_evals.validate_evals_data(empty_exp, root=ROOT)
        self.assertTrue(any("expectations must be a list" in e for e in errors), errors)

        # Non-existent referenced file
        bad_file = copy.deepcopy(base)
        bad_file["evals"][0]["files"] = ["examples/does-not-exist/ghost.csv"]
        errors, _ = check_evals.validate_evals_data(bad_file, root=ROOT)
        self.assertTrue(any("referenced file does not exist" in e for e in errors), errors)

        # Non-existent deterministic_checks target
        bad_target = copy.deepcopy(base)
        bad_target["evals"][0]["deterministic_checks"][0]["target"] = "scripts/nonexistent.py"
        errors, _ = check_evals.validate_evals_data(bad_target, root=ROOT)
        self.assertTrue(any("target not found" in e for e in errors), errors)


if __name__ == "__main__":
    unittest.main()
