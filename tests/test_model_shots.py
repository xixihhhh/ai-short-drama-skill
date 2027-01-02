"""Exercise the installed data-driven model presets and the public CLI."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/validate_plan.py"
CATALOG = ROOT / "skills/dramake/assets/templates/storyboard-profiles.json"
EXAMPLE = ROOT / "skills/dramake/assets/examples/model-shots.json"
sys.path.insert(0, str(ROOT / "skills/dramake/scripts"))
from model_shots import check_model_shots


class StoryboardTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "model-shots.json"
        self.plan = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        (
            self.seed,
            self.flash,
            self.wan,
            self.kling,
            self.h3,
            self.magi2,
            self.magi25,
            self.muse2,
            self.veo31,
            self.viduq3,
            self.ltx2,
            self.happywan,
            self.ltx25_fast,
            self.ltx25_pro,
        ) = self.plan["shots"]

    def check(self, shot, code=None):
        self.path.write_text(json.dumps({"schema": "dramake.model-shots.v1", "shots": [shot]}))
        report = check_model_shots(self.path)
        if code:
            self.assertIn(code, [i["code"] for i in report["issues"]], report)
            self.assertFalse(report["ok"])
            self.assertEqual(report["prompts"], [])
        else:
            self.assertTrue(report["ok"], report)
            self.assertEqual(len(report["prompts"]), 1)
        return report

    def test_catalog_metadata_as_of_and_lifecycle(self):
        catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
        self.assertEqual(catalog["as_of"], "2027-01-02")
        expected_profiles = {
            "seedance-2.6", "seedance-2.6-flash", "wan-3.0", "kling-4.5", "minimax-h3",
            "magi-2", "magi-2.5", "muse-video-2", "veo-3.1", "vidu-q3", "ltx-2",
            "ltx-2.5-fast", "ltx-2.5-pro", "happywan",
        }
        self.assertEqual(set(catalog["profiles"].keys()), expected_profiles)
        valid_tiers = {"commercial-api", "open-weights-apache2", "open-weights-community"}
        for key, prof in catalog["profiles"].items():
            self.assertEqual(prof.get("lifecycle"), "active", key)
            self.assertTrue(prof.get("official_model_id"), key)
            self.assertIn(prof.get("license_tier"), valid_tiers, key)
            self.assertTrue(prof.get("provenance_disclosure"), key)
        self.assertEqual(catalog["profiles"]["magi-2"]["license_tier"], "open-weights-apache2")
        self.assertEqual(catalog["profiles"]["ltx-2"]["license_tier"], "open-weights-community")
        self.assertEqual(catalog["profiles"]["ltx-2.5-fast"]["license_tier"], "open-weights-community")
        self.assertEqual(catalog["profiles"]["ltx-2.5-pro"]["license_tier"], "open-weights-community")
        self.assertEqual(catalog["profiles"]["happywan"]["license_tier"], "commercial-api")
        self.assertEqual(set(catalog["deprecated_models"].keys()), {"sora", "sora-2", "sora-2-pro"})

    def test_real_examples_render_model_specific_timed_prompts_and_hide_urls(self):
        report = check_model_shots(EXAMPLE)
        self.assertEqual(report["summary"], {"shots": 14, "conflicts": 0})
        self.assertEqual(report["warnings"], [])
        self.assertNotIn("media.example.org", json.dumps(report))
        expected_tokens = (
            "Video 1 controls",
            "rehearsal",
            "Re-anchor",
            "same axis",
            "consonants",
            "44.1kHz stereo",
            "single-pass flagship audiovisual",
            "native 720p 24fps",
            "cinematic native audiovisual",
            "zh/en/ja audiovisual",
            "4K 50fps open-source DiT",
            "HappyWan / Wan 4.0",
            "1440p LTX-2.5 Fast",
            "LTX-2.5 Pro DFR",
        )
        for i, token in enumerate(expected_tokens):
            prompt = report["prompts"][i]["prompt"]
            self.assertIn(token, prompt)
            self.assertIn(self.plan["shots"][i]["exit_state"], prompt)
            self.assertTrue(report["prompts"][i]["official_model_id"])
            self.assertIn(report["prompts"][i]["license_tier"], {"commercial-api", "open-weights-apache2", "open-weights-community"})
            self.assertTrue(report["prompts"][i]["provenance_disclosure"])
        self.assertIn("Mei says", report["prompts"][0]["prompt"])
        self.assertIn("metal click", report["prompts"][0]["prompt"])
        self.assertIn("[0-4s]", report["prompts"][5]["prompt"])
        self.assertIn("[4-10s]", report["prompts"][5]["prompt"])
        self.assertIn("[0-5s]", report["prompts"][6]["prompt"])
        self.assertIn("[5-12s]", report["prompts"][6]["prompt"])
        self.assertIn("[0-5s]", report["prompts"][12]["prompt"])
        self.assertIn("[5-12s]", report["prompts"][12]["prompt"])
        self.assertIn("source audio", report["prompts"][12]["prompt"])

    def test_all_boundaries_and_feasible_splits(self):
        continuous_specs = [
            (self.seed, 4, 30),
            (self.flash, 4, 30),
            (self.wan, 5, 30),
            (self.kling, 10, 45),
            (self.h3, 2, 15),
            (self.magi2, 4, 30),
            (self.magi25, 4, 30),
            (self.muse2, 4, 30),
            (self.viduq3, 1, 16),
            (self.ltx2, 2, 20),
            (self.happywan, 2, 45),
            (self.ltx25_fast, 2, 20),
            (self.ltx25_pro, 2, 10),
        ]
        for source, low, high in continuous_specs:
            shot = deepcopy(source)
            shot["beats"] = [{"at_s": 0, "action": "hold opening pose"}]
            for length in (low, high, low - 1, high + 1, high * 3 + 1, high * 100_000):
                with self.subTest(model=shot["model"], duration=length):
                    shot["duration_s"] = length
                    if length > high:
                        error = self.check(shot, "split_shot")["issues"][0]
                        self.assertEqual(sum(p["count"] * p["duration_s"] for p in error["split"]), length)
                        self.assertTrue(all(low <= p["duration_s"] <= high for p in error["split"]))
                        self.assertLessEqual(len(error["split"]), 2)
                    elif length < low:
                        self.check(shot, "duration_range")
                    else:
                        self.check(shot)
            self.check(dict(shot, duration_s=high, aspect_ratio="5:7"), "aspect_ratio")

    def test_h3_edit_handles_and_native_audio(self):
        for ratio in ("16:9", "9:16"):
            for length in (2, 3, 4, 15):
                report = self.check(dict(self.h3, aspect_ratio=ratio, duration_s=length, beats=self.h3["beats"][:1]))
                self.assertEqual(report["prompts"][0]["generate_s"], max(4, length))
                self.assertEqual(bool(report["warnings"]), length < 4)
        self.check(dict(self.h3, native_audio=False), "native_audio")
        self.check(dict(self.h3, aspect_ratio="1:1"), "aspect_ratio")

    def test_magi2_20_combined_refs_and_time_interval_cuts(self):
        img = {"type": "image", "url": "https://media.example.org/ref.jpg", "role": "cast anchor"}
        vid = {"type": "video", "url": "https://media.example.org/ref.mp4", "role": "motion ref", "duration_s": 4}
        aud = {"type": "audio", "url": "https://media.example.org/ref.wav", "role": "voice ref", "duration_s": 4}
        # Exactly 20 combined references (12 image + 4 video + 4 audio) passes
        self.check(dict(self.magi2, references=[img] * 12 + [vid] * 4 + [aud] * 4))
        # 21 combined references exceeds the 20-ref combined cap
        self.check(dict(self.magi2, references=[img] * 13 + [vid] * 4 + [aud] * 4), "reference_total_count")
        # Overlapping time intervals rejected
        bad_beats = [
            {"at_s": 0, "end_s": 6, "action": "opening cut"},
            {"at_s": 5, "end_s": 10, "action": "overlapping second cut"},
        ]
        self.check(dict(self.magi2, beats=bad_beats), "beat_time")
        # MAGI-2 does not support video_edit
        self.check(dict(self.magi2, mode="video_edit", source_video="https://media.example.org/in.mp4"), "mode")

    def test_magi25_70_refs_and_video_edit_extend_modes(self):
        img = {"type": "image", "url": "https://media.example.org/ref.jpg", "role": "cast anchor"}
        vid = {"type": "video", "url": "https://media.example.org/ref.mp4", "role": "motion ref", "duration_s": 3}
        aud = {"type": "audio", "url": "https://media.example.org/ref.wav", "role": "voice ref", "duration_s": 3}
        # 50 images + 10 videos + 10 audio = 70 total refs passes
        r2v_shot = deepcopy(self.magi25)
        r2v_shot["mode"] = "r2v"
        del r2v_shot["source_video"]
        r2v_shot["references"] = [img] * 50 + [vid] * 10 + [aud] * 10
        report = self.check(r2v_shot)
        self.assertEqual(report["prompts"][0]["official_model_id"], "sand-ai/magi-2.5/text-to-video")
        # 51 images exceeds per-type cap and 70 total cap
        self.check(dict(r2v_shot, references=[img] * 51), "reference_count")
        # video_edit requires HTTPS source_video and rejects keyframes
        edit_shot = dict(self.magi25, mode="video_edit")
        self.check(edit_shot)
        no_src = deepcopy(edit_shot)
        del no_src["source_video"]
        self.check(no_src, "keyframe_combination")
        self.check(dict(edit_shot, first_frame="https://media.example.org/a.jpg"), "keyframe_combination")
        # Directed music requires native_audio=True
        self.check(dict(edit_shot, native_audio=False), "audio_disabled")

    def test_muse_video_2_720p_upscale_reminder_6_ratios_and_continue_video(self):
        # All 6 aspect ratios valid; 720p produces zero warnings
        for ratio in ("16:9", "9:16", "1:1", "4:3", "3:4", "21:9"):
            with self.subTest(ratio=ratio):
                rep = self.check(dict(self.muse2, aspect_ratio=ratio, resolution="720p"))
                self.assertEqual(rep["warnings"], [])
        # Requesting 1080p or 4K emits explicit upscale_required reminder
        for hi_res in ("1080p", "4K"):
            with self.subTest(resolution=hi_res):
                rep = self.check(dict(self.muse2, resolution=hi_res))
                self.assertEqual(len(rep["warnings"]), 1)
                self.assertEqual(rep["warnings"][0]["code"], "upscale_required")
                self.assertIn("720p", rep["warnings"][0]["message"])
        # Quoted + timecode dialogue renders with explicit quotes
        rep = self.check(self.muse2)
        self.assertIn('Jin says "The silver key is secured. Meet me at six."', rep["prompts"][0]["prompt"])
        # Up to 20 reference images allowed; 21 rejected
        img = {"type": "image", "url": "https://media.example.org/jin.jpg", "role": "face"}
        self.check(dict(self.muse2, references=[img] * 20))
        self.check(dict(self.muse2, references=[img] * 21), "reference_count")
        # continue-video mode requires HTTPS source_video
        cont = deepcopy(self.muse2)
        cont["mode"] = "continue-video"
        cont["source_video"] = "https://media.example.org/prev-shot.mp4"
        self.assertIn("Continue smoothly", self.check(cont)["prompts"][0]["prompt"])
        del cont["source_video"]
        self.check(cont, "keyframe_combination")

    def test_veo_31_discrete_4_6_8_durations_and_splits(self):
        base = deepcopy(self.veo31)
        base["beats"] = [{"at_s": 0, "action": "headlights sweep the wet platform"}]
        for valid_s in (4, 6, 8):
            with self.subTest(duration=valid_s):
                rep = self.check(dict(base, duration_s=valid_s))
                self.assertEqual(rep["prompts"][0]["official_model_id"], "google/veo-3.1")
        for invalid_mid in (5, 7):
            with self.subTest(duration=invalid_mid):
                err = self.check(dict(base, duration_s=invalid_mid), "duration_discrete")["issues"][0]
                self.assertEqual(err["allowed_durations_s"], [4, 6, 8])
        self.check(dict(base, duration_s=3), "duration_range")
        for over_even in (10, 12, 14, 16, 18, 20, 800_000):
            with self.subTest(duration=over_even):
                err = self.check(dict(base, duration_s=over_even), "split_shot")["issues"][0]
                self.assertEqual(sum(p["count"] * p["duration_s"] for p in err["split"]), over_even)
                self.assertTrue(all(p["duration_s"] in (4, 6, 8) for p in err["split"]))
        # Odd duration > 8s produces discrete 4/6/8s plan with 1s trim note
        odd_err = self.check(dict(base, duration_s=11), "split_shot")["issues"][0]
        self.assertEqual(sum(p["count"] * p["duration_s"] for p in odd_err["split"]), 12)
        self.assertIn("Trim 1s", odd_err["message"])

    def test_vidu_q3_16s_cap_trilingual_and_7_image_lock(self):
        for lang in ("zh", "en", "ja"):
            self.check(dict(self.viduq3, audio_language=lang))
        self.check(dict(self.viduq3, audio_language="fr"), "audio_language")
        img = {"type": "image", "url": "https://media.example.org/mei.jpg", "role": "character angle"}
        self.check(dict(self.viduq3, references=[img] * 7))
        self.check(dict(self.viduq3, references=[img] * 8), "reference_count")
        self.check(dict(self.viduq3, duration_s=17), "split_shot")

    def test_ltx_2_open_source_dit_preset(self):
        rep = self.check(self.ltx2)
        self.assertEqual(rep["prompts"][0]["official_model_id"], "fal-ai/ltx-2/text-to-video/fast")
        self.assertEqual(rep["prompts"][0]["license_tier"], "open-weights-community")
        self.assertIn("4K 50fps", rep["prompts"][0]["prompt"])
        self.assertIn("ComfyUI-friendly", rep["prompts"][0]["prompt"])
        self.check(dict(self.ltx2, mode="r2v"), "mode")

    def test_ltx_25_fast_and_pro_presets_a2v_1440p_dfr_and_license_tier(self):
        # LTX-2.5 Fast: 2-20s, up to 1440p, multi-shot cuts + Audio-to-Video (a2v) + open-weights-community
        rep_fast = self.check(self.ltx25_fast)
        p_fast = rep_fast["prompts"][0]
        self.assertEqual(p_fast["official_model_id"], "fal-ai/ltx-2.5/text-to-video/fast")
        self.assertEqual(p_fast["license_tier"], "open-weights-community")
        self.assertIn("Community License", p_fast["provenance_disclosure"])
        self.assertEqual(p_fast["provider_model_ids"]["muxgate"], "ltx-2.5-fast")
        self.assertEqual(p_fast["provider_model_ids"]["comfyui"], "comfyui/ltx-2.5")
        self.assertEqual(rep_fast["warnings"], [])
        for res in ("720p", "1080p", "1440p"):
            self.assertEqual(self.check(dict(self.ltx25_fast, resolution=res))["warnings"], [])
        self.assertEqual(self.check(dict(self.ltx25_fast, resolution="4K"))["warnings"][0]["code"], "upscale_required")
        # >20s splits cleanly
        over_fast = self.check(dict(self.ltx25_fast, duration_s=21), "split_shot")["issues"][0]
        self.assertEqual(sum(p["count"] * p["duration_s"] for p in over_fast["split"]), 21)
        # a2v validation: requires HTTPS source_audio and native_audio=True
        no_audio_src = deepcopy(self.ltx25_fast)
        del no_audio_src["source_audio"]
        self.check(no_audio_src, "keyframe_combination")
        self.check(dict(self.ltx25_fast, source_audio="http://media.example.org/a.wav"), "reference_https")
        self.check(dict(self.ltx25_fast, native_audio=False, beats=[{"at_s": 0, "action": "walk"}]), "audio_disabled")
        # Aliases resolve cleanly
        for alias in ("ltx-2.5", "fal-ai/ltx-2.5/text-to-video/fast", "comfyui/ltx-2.5"):
            self.check(dict(self.ltx25_fast, model=alias))

        # LTX-2.5 Pro: 2-10s, 720p/1080p DFR fine-face & short-text + open-weights-community
        rep_pro = self.check(self.ltx25_pro)
        p_pro = rep_pro["prompts"][0]
        self.assertEqual(p_pro["official_model_id"], "fal-ai/ltx-2.5/text-to-video/pro")
        self.assertEqual(p_pro["license_tier"], "open-weights-community")
        self.assertEqual(p_pro["provider_model_ids"]["muxgate"], "ltx-2.5-pro")
        self.assertIn("DFR", p_pro["prompt"])
        self.assertEqual(rep_pro["warnings"], [])
        for res in ("720p", "1080p"):
            self.assertEqual(self.check(dict(self.ltx25_pro, resolution=res))["warnings"], [])
        for hi_res in ("1440p", "4K"):
            self.assertEqual(self.check(dict(self.ltx25_pro, resolution=hi_res))["warnings"][0]["code"], "upscale_required")
        # >10s triggers split_shot
        over_pro = self.check(dict(self.ltx25_pro, duration_s=12), "split_shot")["issues"][0]
        self.assertEqual(over_pro["split"], [{"count": 2, "duration_s": 6}])
        # source_audio outside a2v mode rejected
        self.check(dict(self.ltx25_pro, source_audio="https://media.example.org/a.wav"), "keyframe_combination")
        for alias in ("ltx2.5-pro", "fal-ai/ltx-2.5/text-to-video/pro", "lightricks/ltx-2.5-pro"):
            self.check(dict(self.ltx25_pro, model=alias))

    def test_happywan_45s_70_refs_modes_and_provider_ids(self):
        img = {"type": "image", "url": "https://media.example.org/cast.jpg", "role": "character canon"}
        vid = {"type": "video", "url": "https://media.example.org/cam.mp4", "role": "camera arc", "duration_s": 3}
        aud = {"type": "audio", "url": "https://media.example.org/voice.wav", "role": "dialect voice", "duration_s": 3}
        # 45s max duration + 50 img / 10 vid (30s total) / 10 aud (30s total) = 70 total refs passes cleanly
        max_shot = dict(self.happywan, duration_s=45, references=[img] * 50 + [vid] * 10 + [aud] * 10)
        rep = self.check(max_shot)
        self.assertEqual(rep["prompts"][0]["official_model_id"], "happywan")
        self.assertEqual(rep["prompts"][0]["provider_model_ids"]["openrouter"], "alibaba/happywan")
        self.assertEqual(rep["prompts"][0]["provider_model_ids"]["fal"], "alibaba/happy-wan/text-to-video")
        self.assertEqual(rep["warnings"], [])
        # >30s combined video reference duration triggers reference_total
        self.check(dict(self.happywan, references=[dict(vid, duration_s=4)] * 10), "reference_total")
        # >45s (46s) triggers split_shot into balanced 23s + 23s
        over = self.check(dict(self.happywan, duration_s=46), "split_shot")["issues"][0]
        self.assertEqual(over["split"], [{"count": 2, "duration_s": 23}])
        # >50 images fails reference_count; >10 video fails reference_count
        self.check(dict(self.happywan, references=[img] * 51), "reference_count")
        self.check(dict(self.happywan, references=[vid] * 11), "reference_count")
        # 480p / 720p / 1080p warning-free; 4K emits upscale_required reminder
        for res in ("480p", "720p", "1080p"):
            self.assertEqual(self.check(dict(self.happywan, resolution=res))["warnings"], [])
        hi_rep = self.check(dict(self.happywan, resolution="4K"))
        self.assertEqual(hi_rep["warnings"][0]["code"], "upscale_required")
        # All 7 aspect ratios + happywan-prime / alibaba/happywan aliases accepted
        for ar in ("16:9", "9:16", "1:1", "21:9", "4:3", "3:4", "adaptive"):
            self.check(dict(self.happywan, aspect_ratio=ar))
        for alias in ("happywan-prime", "Wan 4.0", "alibaba/happywan", "alibaba/happy-wan/text-to-video"):
            self.check(dict(self.happywan, model=alias))
        # video_edit & video_extend require HTTPS source_video
        for mode in ("video_edit", "video_extend"):
            m_shot = dict(self.happywan, mode=mode, source_video="https://media.example.org/prev.mp4")
            self.check(m_shot)
            no_src = deepcopy(m_shot)
            del no_src["source_video"]
            self.check(no_src, "keyframe_combination")
        # >25,000 char compiled prompt (e.g. dense 45s multi-beat script) rejected cleanly
        dense_beats = [
            {
                "at_s": i,
                "action": "a" * 240,
                "speaker": "Lin",
                "dialogue": "d" * 240,
                "sfx": "s" * 240,
                "music": "m" * 240,
            }
            for i in range(28)
        ]
        huge = dict(self.happywan, duration_s=45, beats=dense_beats)
        self.check(huge, "prompt_length")

    def test_deprecated_sora_models_are_blocked_with_alternatives(self):
        for retired in ("sora", "sora-2", "sora-2-pro", "Sora 2", "Sora 2 Pro"):
            with self.subTest(model=retired):
                shot = dict(self.h3, model=retired)
                report = self.check(shot, "deprecated_model")
                issue = report["issues"][0]
                self.assertEqual(issue["retired_on"], "2026-09-24")
                self.assertIn("2026-09-24", issue["message"])
                for alt in ("seedance-2.6", "muse-video-2", "magi-2", "magi-2.5", "veo-3.1"):
                    self.assertIn(alt, issue["alternatives"])

    def test_seedance_reference_capacity_audio_and_frame_switches(self):
        for shot, limits in ((self.seed, [30, 10, 10]), (self.flash, [10, 5, 5])):
            for ref, count in zip(self.seed["references"], limits):
                asset = dict(ref)
                if "duration_s" in asset:
                    asset["duration_s"] = 2
                with self.subTest(model=shot["model"], kind=ref["type"]):
                    self.check(dict(shot, references=[asset] * count))
                    self.check(dict(shot, references=[asset] * (count + 1)), "reference_count")
            self.check(dict(shot, references=[dict(self.seed["references"][1], duration_s=16)] * 2), "reference_total")
            self.check(dict(shot, native_audio=False), "audio_disabled")
            frame = dict(shot, mode="first_frame", first_frame="https://example.org/in.jpg")
            del frame["references"]
            self.check(frame, "frame_ratio")
            self.check(dict(frame, aspect_ratio="adaptive"))
        silent = dict(self.seed, references=self.seed["references"][:1], native_audio=False,
                      beats=[{"at_s": 0, "action": "turn"}])
        self.assertIn("Silent output", self.check(silent)["prompts"][0]["prompt"])

    def test_wan_and_kling_require_correct_frame_roles_and_https(self):
        for shot in (self.wan, self.kling):
            for field in ("first_frame", "last_frame"):
                incomplete = dict(shot)
                del incomplete[field]
                self.check(incomplete, "keyframe_combination")
                for url in ("file:///tmp/asset.png", "http://example.org/end", "https://user@example.org/end",
                            "https://example.org/end?token=private", "https://example.org:bad/end",
                            "https://[bad", " https://example.org/x", "https:///end", "https://bad host/x"):
                    with self.subTest(field=field, url=url):
                        self.check(dict(shot, **{field: url}), "reference_https")
            self.check(dict(shot, references=self.seed["references"]), "reference_combination")
            self.check(dict(shot, mode="t2v"), "keyframe_combination")
        self.check(dict(self.kling, mode="r2v"), "mode")

    def test_wan_reference_budget_and_combinations(self):
        shot = dict(self.seed, model="wan-3.0", duration_s=25)
        self.check(shot)
        self.check(dict(shot, duration_s=26), "video_budget")
        self.check(dict(shot, references=[]), "references_required")
        self.check(dict(shot, references=[dict(shot["references"][0], url="http://example.org/a.jpg")]), "reference_https")
        self.check(dict(shot, references=[dict(shot["references"][1], duration_s=16)]), "reference_duration")
        self.check(dict(shot, references=[None]), "reference_fields")

    def test_reject_unknown_fields_bad_beats_and_wrong_types(self):
        for fields, code in [
            ({"model": "any"}, "unknown_model"), ({"mode": []}, "mode"), ({"native_audio": 1}, "native_audio"),
            ({"duration_s": True}, "duration_range"), ({"duration_s": 6.5}, "duration_range"),
            ({"speaker": "unbound"}, "unknown_field"), ({"camera": ""}, "missing_direction"),
            ({"beats": []}, "missing_beats"), ({"beats": [None]}, "beat_fields"),
            ({"beats": [{"at_s": 0, "action": "turn", "dialogue": "hi"}]}, "speaker_binding"),
            ({"beats": [{"at_s": 1, "action": "turn"}]}, "beat_time"),
            ({"beats": self.h3["beats"] + [{"at_s": 5, "action": "end"}]}, "beat_time"),
            ({"resolution": "8K"}, "resolution"),
        ]:
            with self.subTest(code=code):
                self.check(dict(self.h3, **fields), code)

    def test_cli_combined_report_and_invalid_json(self):
        def run():
            return subprocess.run([sys.executable, SCRIPT, "--model-shots", self.path, "--report-json", "-",
                                   "--continuity-bible", EXAMPLE.with_name("continuity-bible.json")],
                                  capture_output=True, text=True)
        for value in ('{"shots":[],"shots":[]}', 'NaN', 'null', '{"schema":"bad"}'):
            self.path.write_text(value)
            proc = run()
            self.assertEqual(proc.returncode, 1)
            self.assertEqual(json.loads(proc.stdout)["issues"][0]["code"], "invalid_model_shots")
        self.plan["shots"].append(self.seed)
        self.path.write_text(json.dumps(self.plan))
        report = json.loads(run().stdout)
        self.assertFalse(report["ok"])
        self.assertEqual(report["model_report"]["issues"][0]["code"], "shot_id")
        self.assertEqual(report["continuity_patch"]["edits"], [])

    def test_unpacked_skill_runs_the_same_examples(self):
        with zipfile.ZipFile(ROOT / "dist/dramake.skill") as archive:
            archive.extractall(self.path.parent)
        proc = subprocess.run([sys.executable, "scripts/validate_plan.py", "--model-shots",
                               "assets/examples/model-shots.json", "--report-json", "-"],
                              cwd=self.path.parent / "dramake", capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(json.loads(proc.stdout), check_model_shots(EXAMPLE))
