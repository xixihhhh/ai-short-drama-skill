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
            ("hero_dialogue_closeup", "Protagonist close-up emotional line", 6.0, 0),
            ("complex_action", "Rooftop chase impact jump", 12.0, 0),
            ("complex_action", "Extended 52s continuous hallway fight", 52.0, 0),  # exceeds Kling 4.5 45s cap
            ("narrative_medium", "Two-shot corridor walk and conversation", 8.0, 0),
            ("transition_broll", "Wide establishing city skyline transition", 3.5, 0),
            ("static_insert", "Static letter text plate insert", 2.5, 0),
            ("hero_dialogue_closeup", "38s uninterrupted confession monologue", 38.0, 28),  # >20 refs & >30s cap
            ("complex_action", "Quick 2.5s key grab contact peak", 2.5, 0),  # triggers MiniMax H3 4s min-gen trim warning
        ]
        for i in range(40):
            stype, title, dur, ref_count = patterns[i % len(patterns)]
            if i >= 8 and dur > 15:
                dur = 6.0  # keep over-limit tests focused and readable
                ref_count = 0
            shot = {
                "id": f"S{i + 1:02d}",
                "title": f"{title} #{i + 1}",
                "shot_type": stype,
                "duration_s": dur,
                "timeline_in_s": round(cursor, 3),
                "timeline_out_s": round(cursor + dur, 3),
                "aspect_ratio": "9:16",
            }
            if ref_count:
                shot["reference_count"] = ref_count
            shots.append(shot)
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

    def test_three_strategies_cost_ordering_and_2026_model_coverage(self):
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

            # Quality plan leverages flagship roster (HappyWan, Seedance 2.6, MAGI-2, MAGI-2.5, Kling 4.5, Veo 3.1)
            quality_models = {row["model"] for row in plans["quality"]["model_breakdown"]}
            for flagship in ("happywan", "seedance-2.6", "magi-2", "magi-2.5", "kling-4.5", "veo-3.1"):
                self.assertIn(flagship, quality_models, quality_models)

            # Balanced plan routes >30s-45s dialogue to happywan (no split!), routine dialogue to muse-video-2,
            # big scenes to seedance-2.6 / magi-2 / kling-4.5 / minimax-h3,
            # transitions to seedance-2.6-flash / wan-3.0, static plates to local-static-stock
            balanced_models = {row["model"] for row in plans["balanced"]["model_breakdown"]}
            for expected in (
                "happywan", "seedance-2.6", "muse-video-2", "magi-2", "kling-4.5",
                "minimax-h3", "seedance-2.6-flash", "wan-3.0", "local-static-stock",
            ):
                self.assertIn(expected, balanced_models, balanced_models)
            self.assertGreater(plans["balanced"]["summary"]["savings_pct"], 15.0)

            # Economy plan prioritizes muse-video-2 + ltx-2.5-fast + ltx-2 (open weights) + local-static-stock
            economy_models = {row["model"] for row in plans["economy"]["model_breakdown"]}
            self.assertEqual(economy_models, {"muse-video-2", "ltx-2.5-fast", "ltx-2", "local-static-stock"})
            self.assertGreater(plans["economy"]["summary"]["savings_pct"], 55.0)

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
            self.assertNotIn("S07", splits)  # 38s dialogue routes to HappyWan (45s cap) WITHOUT splitting!
            for sp in splits.values():
                self.assertTrue(sp["exact_sum_verified"])
                self.assertAlmostEqual(sum(sp["sub_durations_s"]), sp["original_duration_s"], places=6)
                self.assertTrue(all(d <= sp["model_max_duration_s"] for d in sp["sub_durations_s"]))

            # Check S07 (38s confession monologue) stays unsplit on HappyWan (45s cap)
            s07 = next(s for s in plan["routed_shots"] if s["shot_id"] == "S07")
            self.assertEqual(s07["model"], "happywan")
            self.assertEqual(s07["official_model_id"], "happywan")
            self.assertFalse(s07["was_split"])
            self.assertEqual(len(s07["sub_shots"]), 1)

            # Check routine dialogue shot (S09, 6s) routes to Muse Video 2 with 720p native advisory
            s09 = next(s for s in plan["routed_shots"] if s["shot_id"] == "S09")
            self.assertEqual(s09["model"], "muse-video-2")
            self.assertEqual(s09["official_model_id"], "meta/muse-video-2")
            self.assertIn("720p", s09["sub_shots"][0]["resolution_note"])

            # Check S08 (2.5s complex action on MiniMax H3) gets 4.0s billable generate_s + trim warning
            s08 = next(s for s in plan["routed_shots"] if s["shot_id"] == "S08")
            self.assertEqual(s08["model"], "minimax-h3")
            self.assertEqual(s08["sub_shots"][0]["generate_s"], 4.0)
            self.assertIn("trim", s08["sub_shots"][0]["trim_warning"].lower())

            # Check >45s dialogue shot splits cleanly on HappyWan (54s -> 27s + 27s)
            over45 = Path(tmp) / "over45.json"
            over45.write_text(json.dumps({
                "project_id": "long-take",
                "shots": [{"id": "L01", "title": "54s continuous monologue", "shot_type": "hero_dialogue_closeup", "duration_s": 54.0}],
            }), encoding="utf-8")
            over_plan = budget_router.optimize_episode_budget(over45, strategy="balanced")
            self.assertEqual(over_plan["split_shots"][0]["model"], "happywan")
            self.assertEqual(over_plan["split_shots"][0]["sub_durations_s"], [27.0, 27.0])

            # Sub-shot timeline continuity check on split S03
            s03 = next(s for s in plan["routed_shots"] if s["shot_id"] == "S03")
            self.assertEqual(len(s03["sub_shots"]), 2)
            self.assertEqual(s03["sub_shots"][0]["timeline_out_s"], s03["sub_shots"][1]["timeline_in_s"])
            self.assertEqual(s03["sub_shots"][1]["carry_exit_state_from"], "S03.1")

    def test_deprecated_sora_models_rejected_in_budget_router(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            ep = self._write_40_shot_episode(work / "ep40.json")
            # 1. Retired baseline_model rejected
            for retired in ("sora", "sora-2", "sora-2-pro"):
                with self.subTest(baseline=retired), self.assertRaises(ValueError) as ctx:
                    budget_router.optimize_episode_budget(ep, baseline_model=retired)
                self.assertIn("2026-09-24", str(ctx.exception))
                self.assertIn("seedance-2.6", str(ctx.exception))

            # 2. Retired shot preference rejected
            sora_ep = work / "sora-ep.json"
            sora_ep.write_text(json.dumps({
                "project_id": "legacy",
                "shots": [{"id": "S01", "title": "Legacy Sora shot", "model": "sora-2", "duration_s": 5.0}],
            }), encoding="utf-8")
            with self.assertRaises(ValueError) as ctx:
                budget_router.optimize_episode_budget(sora_ep)
            self.assertIn("2026-09-24", str(ctx.exception))

            # 3. Retired model inside custom rates file rejected
            sora_rates = work / "sora-rates.json"
            sora_rates.write_text(json.dumps({"models": {"sora-2-pro": {"unit_price_per_s": 0.2}}}), encoding="utf-8")
            with self.assertRaises(ValueError) as ctx:
                budget_router.optimize_episode_budget(ep, rates_path=sora_rates)
            self.assertIn("2026-09-24", str(ctx.exception))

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
                        "magi-2": {"unit_price_per_s": 1.1},
                        "magi-2.5": {"unit_price_per_s": 1.3},
                        "muse-video-2": {"unit_price_per_s": 0.55},
                        "veo-3.1": {"unit_price_per_s": 1.25},
                        "vidu-q3": {"unit_price_per_s": 0.5},
                        "happywan": {"unit_price_per_s": 0.85},
                        "happywan-prime": {"unit_price_per_s": 0.65},
                        "wan-3.0": {"unit_price_per_s": 0.25, "max_duration_s": 10},
                        "kling-4.5": {"unit_price_per_s": 0.9, "max_duration_s": 25},
                        "minimax-h3": {"unit_price_per_s": 0.6},
                        "ltx-2": {"unit_price_per_s": 0.15},
                        "ltx-2.5-fast": {"unit_price_per_s": 0.2},
                        "ltx-2.5-pro": {"unit_price_per_s": 0.35},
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

            # Cloud override on ltx-2 in economy mode produces positive cost
            eco_cloud = budget_router.optimize_episode_budget(ep, strategy="economy", rates_path=custom_rates)
            ltx_row = next(r for r in eco_cloud["model_breakdown"] if r["model"] == "ltx-2")
            self.assertGreater(ltx_row["expected_cost"], 0.0)

            bad_rates = work / "bad-rates.json"
            bad_rates.write_text(json.dumps({"models": {"seedance-2.6": {"unit_price_per_s": -1}}}), encoding="utf-8")
            with self.assertRaises(ValueError):
                budget_router.optimize_episode_budget(ep, rates_path=bad_rates)

    def test_production_exports_use_aligned_official_model_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            ep = self._write_40_shot_episode(work / "ep40.json")
            for strategy, cf_mg_ids, nr_ids in (
                (
                    "balanced",
                    {"happywan", "doubao-seedance-2-6-261215", "meta/muse-video-2", "sand-ai/magi-2/text-to-video", "wan3.0-video"},
                    {"alibaba/happywan", "doubao-seedance-2-6-261215", "meta/muse-video-2", "sand-ai/magi-2/text-to-video", "wan3.0-video"},
                ),
                (
                    "quality",
                    {"happywan", "doubao-seedance-2-6-261215", "sand-ai/magi-2.5/text-to-video", "google/veo-3.1"},
                    {"alibaba/happywan", "doubao-seedance-2-6-261215", "sand-ai/magi-2.5/text-to-video", "google/veo-3.1"},
                ),
                (
                    "economy",
                    {"meta/muse-video-2", "ltx-2.5-fast", "fal-ai/ltx-2/text-to-video/fast", "local/static-stock"},
                    {"meta/muse-video-2", "fal-ai/ltx-2.5/text-to-video/fast", "fal-ai/ltx-2/text-to-video/fast", "local/static-stock"},
                ),
            ):
                bundle_dir = work / f"bundle-{strategy}"
                proc = subprocess.run(
                    [
                        sys.executable,
                        str(ROOT / "scripts/budget_router.py"),
                        str(ep),
                        "--strategy", strategy,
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

                # Verify ClipForge export matches shot-manifest v1.0 with official Model IDs & license_tier
                cf = json.loads((bundle_dir / "clipforge-manifest.json").read_text(encoding="utf-8"))
                self.assertEqual(cf["schema_version"], "1.0")
                self.assertEqual(cf["source_tool"], "dramake")
                self.assertEqual(len(cf["shots"]), plan["summary"]["execution_units"])
                self.assertEqual(cf["tracks"][0]["kind"], "video")
                cf_routes = {s["model_route"] for s in cf["shots"]}
                expected_cf_ids = nr_ids if strategy == "economy" else cf_mg_ids
                for official_id in expected_cf_ids:
                    self.assertIn(official_id, cf_routes, (strategy, cf_routes))
                for s in cf["shots"]:
                    self.assertIn(s["license_tier"], budget_router.VALID_LICENSE_TIERS)
                    self.assertTrue(s.get("provenance_disclosure"))

                # Verify MuxGate export uses official Model IDs + license_tier + provider_routes
                mg = json.loads((bundle_dir / "muxgate-jobs.json").read_text(encoding="utf-8"))
                self.assertEqual(mg["schema"], "muxgate.batch.v1")
                self.assertEqual(len(mg["jobs"]), plan["summary"]["execution_units"])
                mg_models = {j["provider_model"] for j in mg["jobs"]}
                for official_id in cf_mg_ids:
                    self.assertIn(official_id, mg_models, (strategy, mg_models))
                for j in mg["jobs"]:
                    self.assertIn(j["license_tier"], budget_router.VALID_LICENSE_TIERS)
                    self.assertTrue(j.get("provenance_disclosure"))

                # Verify NodeReel export uses official Model IDs + license_tier
                nr = json.loads((bundle_dir / "nodereel-pipeline.json").read_text(encoding="utf-8"))
                self.assertEqual(nr["schema"], "nodereel.pipeline.v1")
                nr_models = {n["config"]["model"] for n in nr["nodes"] if "model" in n.get("config", {})}
                for official_id in nr_ids:
                    self.assertIn(official_id, nr_models, (strategy, nr_models))
                for n in nr["nodes"]:
                    if n["id"].startswith("shot."):
                        self.assertIn(n["config"]["license_tier"], budget_router.VALID_LICENSE_TIERS)
                self.assertTrue(any(n["id"] == "output.assemble" for n in nr["nodes"]))

                if strategy == "balanced":
                    hw_job = next(j for j in mg["jobs"] if j["shot_id"] == "S07")
                    self.assertEqual(hw_job["provider_model"], "happywan")
                    self.assertEqual(hw_job["provider_routes"]["openrouter"], "alibaba/happywan")
                    self.assertEqual(hw_job["provider_routes"]["fal"], "alibaba/happy-wan/text-to-video")
                    s03_part2 = next(j for j in mg["jobs"] if j["shot_id"] == "S03.2")
                    self.assertEqual(s03_part2["depends_on"], ["S03.1"])
                    self.assertTrue(s03_part2["idempotency_key"].startswith("drk-"))
                    self.assertTrue(any(
                        e["port"] == "tail_frame" and e["from"] == "shot.S03.1" and e["to"] == "shot.S03.2"
                        for e in nr["edges"]
                    ))

                # Verify Markdown summary contains explicit pricing disclaimer
                md = (bundle_dir / "budget-summary.md").read_text(encoding="utf-8")
                self.assertIn("NOT live provider API pricing", md)
                self.assertIn("用户可配置参考费率", md)

    def test_commercial_safe_only_filters_community_and_propagates_license_tier(self):
        allowed = set(budget_router.COMMERCIAL_SAFE_LICENSE_TIERS)
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            ep = self._write_40_shot_episode(work / "ep40.json")
            for strat in ("quality", "balanced", "economy"):
                bundle_dir = work / f"safe-{strat}"
                proc = subprocess.run(
                    [
                        sys.executable,
                        str(ROOT / "scripts/budget_router.py"),
                        str(ep),
                        "--strategy", strat,
                        "--commercial-safe-only",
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
                self.assertTrue(plan["commercial_safe_only"])
                self.assertEqual(set(plan["allowed_license_tiers"]), allowed)
                self.assertTrue(set(plan["summary"]["license_tiers_used"]).issubset(allowed))
                for row in plan["model_breakdown"]:
                    self.assertIn(row["license_tier"], allowed, (strat, row["model"]))
                    self.assertNotIn(row["model"], {"ltx-2", "ltx-2.5-fast", "ltx-2.5-pro", "local-static-stock"})
                for sh in plan["routed_shots"]:
                    self.assertIn(sh["license_tier"], allowed)

                cf = json.loads((bundle_dir / "clipforge-manifest.json").read_text(encoding="utf-8"))
                self.assertTrue(cf["extensions"]["dramake"]["commercial_safe_only"])
                self.assertTrue(all(s["license_tier"] in allowed for s in cf["shots"]))

                mg = json.loads((bundle_dir / "muxgate-jobs.json").read_text(encoding="utf-8"))
                self.assertTrue(mg["commercial_safe_only"])
                for job in mg["jobs"]:
                    self.assertIn(job["license_tier"], allowed)
                    for fb in job["fallback_models"]:
                        self.assertNotIn("ltx", fb)

                nr = json.loads((bundle_dir / "nodereel-pipeline.json").read_text(encoding="utf-8"))
                self.assertTrue(nr["commercial_safe_only"])
                for node in nr["nodes"]:
                    if node["id"].startswith("shot."):
                        self.assertIn(node["config"]["license_tier"], allowed)

                md = (bundle_dir / "budget-summary.md").read_text(encoding="utf-8")
                self.assertIn("License Tier", md)
                self.assertIn("commercial-api & open-weights-apache2 only", md)

    def test_csv_input_support_on_bundled_live_action_pack(self):
        plan = budget_router.optimize_episode_budget(ROOT / "examples/live-action-90s/shot-plan.csv", strategy="balanced")
        self.assertEqual(plan["summary"]["original_shots"], 14)
        self.assertEqual(plan["summary"]["total_timeline_s"], 90.0)
        self.assertGreater(plan["summary"]["savings_pct"], 0.0)


if __name__ == "__main__":
    unittest.main()
