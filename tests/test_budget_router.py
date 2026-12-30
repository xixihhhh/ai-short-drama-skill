"""Tests for skills/dramake/scripts/budget_router.py."""
from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/dramake/scripts"))
import budget_router  # noqa: E402


class BudgetRouterTests(unittest.TestCase):
    def _write_40_shot_episode(self, path: Path) -> Path:
        shots = []
        cursor = 0.0
        patterns = [
            ("hero_dialogue_closeup", "Protagonist close-up emotional line", 5.0),
            ("complex_action", "Rooftop chase impact jump", 12.0),
            ("complex_action", "Extended 52s continuous hallway fight", 52.0),  # exceeds Kling 4.5 45s cap
            ("narrative_medium", "Two-shot corridor walk and conversation", 8.0),
            ("transition_broll", "Wide establishing city skyline transition", 3.5),
            ("static_insert", "Static letter text plate insert", 2.5),
            ("hero_dialogue_closeup", "38s uninterrupted confession monologue", 38.0),  # exceeds Seedance 30s cap
            ("complex_action", "Quick 2.5s key grab contact peak", 2.5),  # triggers MiniMax H3 4s min-gen trim warning
        ]
        for i in range(40):
            stype, title, dur = patterns[i % len(patterns)]
            if i >= 8 and dur > 15:
                dur = 6.0  # keep over-limit tests focused and readable
            shots.append({
                "id": f"S{i + 1:02d}",
                "title": f"{title} #{i + 1}",
                "shot_type": stype,
                "duration_s": dur,
                "timeline_in_s": round(cursor, 3),
                "timeline_out_s": round(cursor + dur, 3),
                "aspect_ratio": "9:16",
            })
            cursor = round(cursor + dur, 3)

        payload = {
            "schema_version": "1.0",
            "project_id": "ep40-drama",
            "episode_id": "ep01",
            "title": "40-Shot Short Drama",
            "fps": 24,
            "aspect_ratio": "9:16",
            "shots": shots,
        }
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return path

    def test_three_strategies_cost_ordering_and_full_model_coverage(self):
        with tempfile.TemporaryDirectory() as tmp:
            ep = self._write_40_shot_episode(Path(tmp) / "ep40.json")
            plans = {
                strat: budget_router.optimize_episode_budget(ep, strategy=strat)
                for strat in ("quality", "balanced", "economy")
            }

            q_cost = plans["quality"]["summary"]["routed_expected_cost"]
            b_cost = plans["balanced"]["summary"]["routed_expected_cost"]
            e_cost = plans["economy"]["summary"]["routed_expected_cost"]
            self.assertGreater(q_cost, b_cost)
            self.assertGreater(b_cost, e_cost)

            # Pricing disclaimer must clearly warn that built-in rates are configurable references
            for plan in plans.values():
                self.assertIn("NOT live provider API pricing", plan["pricing_disclaimer"])
                self.assertIn("--rates", plan["pricing_disclaimer"])
                self.assertIn("用户可配置参考费率", plan["pricing_disclaimer_zh"])

            # Balanced plan should route across all 6 model tiers on this diverse 40-shot episode
            balanced_models = {row["model"] for row in plans["balanced"]["model_breakdown"]}
            self.assertEqual(
                balanced_models,
                {"seedance-2.6", "seedance-2.6-flash", "wan-3.0", "kling-4.5", "minimax-h3", "local-static-stock"},
            )
            self.assertGreater(plans["balanced"]["summary"]["savings_pct"], 25.0)
            self.assertGreater(plans["economy"]["summary"]["savings_pct"], 45.0)

    def test_exact_sum_over_limit_splitting_and_min_gen_warning(self):
        # Unit check on exact-sum splitter (whole seconds and fractional seconds)
        for dur, cap in ((38.0, 15.0), (52.0, 45.0), (75.0, 30.0), (36.5, 15.0), (61.25, 30.0)):
            parts = budget_router.split_duration_exact(dur, cap)
            self.assertTrue(all(p <= cap + 1e-9 for p in parts), (dur, cap, parts))
            self.assertAlmostEqual(sum(parts), dur, places=6)

        with tempfile.TemporaryDirectory() as tmp:
            ep = self._write_40_shot_episode(Path(tmp) / "ep40.json")
            plan = budget_router.optimize_episode_budget(ep, strategy="balanced")
            splits = {s["shot_id"]: s for s in plan["split_shots"]}
            self.assertIn("S03", splits)  # 52s > Kling 4.5 45s cap
            self.assertIn("S07", splits)  # 38s > Seedance 2.6 Flash 30s cap
            for sp in splits.values():
                self.assertTrue(sp["exact_sum_verified"])
                self.assertAlmostEqual(sum(sp["sub_durations_s"]), sp["original_duration_s"], places=6)
                self.assertTrue(all(d <= sp["model_max_duration_s"] for d in sp["sub_durations_s"]))

            # Check S08 (2.5s complex action on MiniMax H3) gets 4.0s billable generate_s + trim warning
            s08 = next(s for s in plan["routed_shots"] if s["shot_id"] == "S08")
            self.assertEqual(s08["model"], "minimax-h3")
            self.assertEqual(s08["sub_shots"][0]["generate_s"], 4.0)
            self.assertIn("trim", s08["sub_shots"][0]["trim_warning"].lower())

            # Sub-shot timeline continuity check on split S03
            s03 = next(s for s in plan["routed_shots"] if s["shot_id"] == "S03")
            self.assertEqual(len(s03["sub_shots"]), 2)
            self.assertEqual(s03["sub_shots"][0]["timeline_out_s"], s03["sub_shots"][1]["timeline_in_s"])
            self.assertEqual(s03["sub_shots"][1]["carry_exit_state_from"], "S03.1")

    def test_custom_rates_override_and_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            ep = self._write_40_shot_episode(work / "ep40.json")
            custom_rates = work / "my-rates.json"
            custom_rates.write_text(
                json.dumps({
                    "currency": "CNY",
                    "rates_label": "Studio Q4 negotiated rates",
                    "models": {
                        "seedance-2.6": {"unit_price_per_s": 1.2, "max_duration_s": 20},
                        "seedance-2.6-flash": {"unit_price_per_s": 0.4},
                        "wan-3.0": {"unit_price_per_s": 0.25, "max_duration_s": 10},
                        "kling-4.5": {"unit_price_per_s": 0.9, "max_duration_s": 25},
                        "minimax-h3": {"unit_price_per_s": 0.6},
                        "local-static-stock": {"unit_price_per_s": 0.0},
                    },
                }),
                encoding="utf-8",
            )
            plan = budget_router.optimize_episode_budget(ep, strategy="balanced", rates_path=custom_rates)
            self.assertEqual(plan["currency"], "CNY")
            self.assertEqual(plan["rates_label"], "Studio Q4 negotiated rates")
            # Lowered kling-4.5 cap to 25s means 52s S03 must now split into 3 parts (18+17+17=52)
            s03 = next(s for s in plan["split_shots"] if s["shot_id"] == "S03")
            self.assertEqual(len(s03["sub_durations_s"]), 3)
            self.assertEqual(sum(s03["sub_durations_s"]), 52.0)

            bad_rates = work / "bad-rates.json"
            bad_rates.write_text(json.dumps({"models": {"seedance-2.6": {"unit_price_per_s": -1}}}), encoding="utf-8")
            with self.assertRaises(ValueError):
                budget_router.optimize_episode_budget(ep, rates_path=bad_rates)

    def test_production_exports_and_cli_bundle_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            ep = self._write_40_shot_episode(work / "ep40.json")
            bundle_dir = work / "bundle"
            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts/budget_router.py"),
                    str(ep),
                    "--strategy", "balanced",
                    "--output-bundle-dir", str(bundle_dir),
                    "--output-json", "-",
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            plan = json.loads(proc.stdout)

            # Verify ClipForge export matches shot-manifest v1.0
            cf = json.loads((bundle_dir / "clipforge-manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(cf["schema_version"], "1.0")
            self.assertEqual(cf["source_tool"], "dramake")
            self.assertEqual(len(cf["shots"]), plan["summary"]["execution_units"])
            self.assertEqual(cf["tracks"][0]["kind"], "video")

            # Verify MuxGate export
            mg = json.loads((bundle_dir / "muxgate-jobs.json").read_text(encoding="utf-8"))
            self.assertEqual(mg["schema"], "muxgate.batch.v1")
            self.assertEqual(len(mg["jobs"]), plan["summary"]["execution_units"])
            s03_part2 = next(j for j in mg["jobs"] if j["shot_id"] == "S03.2")
            self.assertEqual(s03_part2["depends_on"], ["S03.1"])
            self.assertTrue(s03_part2["idempotency_key"].startswith("drk-"))

            # Verify NodeReel export
            nr = json.loads((bundle_dir / "nodereel-pipeline.json").read_text(encoding="utf-8"))
            self.assertEqual(nr["schema"], "nodereel.pipeline.v1")
            self.assertTrue(any(e["port"] == "tail_frame" and e["from"] == "shot.S03.1" and e["to"] == "shot.S03.2" for e in nr["edges"]))
            self.assertTrue(any(n["id"] == "output.assemble" for n in nr["nodes"]))

            # Verify Markdown summary contains explicit pricing disclaimer
            md = (bundle_dir / "budget-summary.md").read_text(encoding="utf-8")
            self.assertIn("NOT live provider API pricing", md)
            self.assertIn("用户可配置参考费率", md)

    def test_csv_input_support_on_bundled_live_action_pack(self):
        plan = budget_router.optimize_episode_budget(ROOT / "examples/live-action-90s/shot-plan.csv", strategy="balanced")
        self.assertEqual(plan["summary"]["original_shots"], 14)
        self.assertEqual(plan["summary"]["total_timeline_s"], 90.0)
        self.assertGreater(plan["summary"]["savings_pct"], 0.0)


if __name__ == "__main__":
    unittest.main()
