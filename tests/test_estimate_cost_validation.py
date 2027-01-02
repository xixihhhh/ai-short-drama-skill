import csv
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/dramake/scripts/estimate_cost.py"
TEMPLATE = ROOT / "skills/dramake/assets/templates/cost-plan.csv"


class EstimateCostValidationTests(unittest.TestCase):
    def run_plan(self, changes: list[dict[str, str]]) -> subprocess.CompletedProcess[str]:
        with TEMPLATE.open(newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            fields = list(reader.fieldnames or [])
            base = next(reader)
        base["unit_price"] = "0.50"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "cost-plan.csv"
            with path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields)
                writer.writeheader()
                for index, change in enumerate(changes, 1):
                    writer.writerow({**base, "route_id": f"R{index}", **change})
            return subprocess.run([sys.executable, str(SCRIPT), str(path)], capture_output=True, text=True, check=False)

    def test_invalid_values_fail_without_printing_an_estimate(self):
        cases = [
            ("blocks", "-1"), ("blocks", "0"), ("candidates", "0"),
            ("unit_price", "-2"), ("unit_price", "NaN"), ("unit_price", "Infinity"),
            ("retry_factor", "0"), ("retry_factor", "NaN"),
            ("best_requests", "-1"), ("cap_requests", "-1"), ("unit_price", "abc"),
        ]
        for field, value in cases:
            with self.subTest(field=field, value=value):
                result = self.run_plan([{}, {field: value}])
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, "")
                self.assertIn("Invalid cost plan (R2):", result.stderr)
                self.assertNotIn("Traceback", result.stderr)

    def test_valid_values_and_zero_price_still_work(self):
        result = self.run_plan([{}, {"unit_price": "0", "best_requests": "", "cap_requests": ""}])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("TOTAL: 2.5000 USD", result.stdout)


if __name__ == "__main__":
    unittest.main()
