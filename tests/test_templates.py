import csv
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class RepositoryTests(unittest.TestCase):
    @staticmethod
    def write_template_rows(destination: Path, template: Path, rows: list[dict[str, str]]) -> None:
        with template.open(newline="", encoding="utf-8") as handle:
            headers = next(csv.reader(handle))
        with destination.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=headers)
            writer.writeheader()
            writer.writerows(rows)

    def test_evals_are_valid_and_sufficient(self):
        data = json.loads((ROOT / "evals/evals.json").read_text(encoding="utf-8"))
        self.assertEqual(data["skill_name"], "dramake")
        self.assertGreaterEqual(len(data["evals"]), 30)
        self.assertEqual(len({item["id"] for item in data["evals"]}), len(data["evals"]))
        for item in data["evals"]:
            self.assertTrue(item.get("prompt"))
            self.assertTrue(item.get("expected_output"))

    def test_skill_is_concise(self):
        for rel in ("skills/dramake/SKILL.md", "skills/dramake/SKILL.en.md"):
            lines = (ROOT / rel).read_text(encoding="utf-8").splitlines()
            self.assertLessEqual(len(lines), 500, f"{rel} has {len(lines)} lines")

    def test_previsualization_and_prompt_compiler_are_routed(self):
        skill = (ROOT / "skills/dramake/SKILL.md").read_text(encoding="utf-8")
        previz = (ROOT / "skills/dramake/references/previsualization-and-coverage.md").read_text(encoding="utf-8")
        compiler = (ROOT / "skills/dramake/references/prompt-compiler.md").read_text(encoding="utf-8")
        self.assertIn("previsualization-and-coverage.md", skill)
        self.assertIn("prompt-compiler.md", skill)
        for marker in ("长期母版", "覆盖方案", "冻结关键帧", "must_not_transfer"):
            self.assertIn(marker, previz)
        for marker in ("ACTIVE REFERENCES", "ACTION TIMING", "MUST-HIT", "请求预览", "确认失效"):
            self.assertIn(marker, compiler)

    def test_reference_graph_and_storyboard_image_method(self):
        skill = (ROOT / "skills/dramake/SKILL.md").read_text(encoding="utf-8")
        method = (ROOT / "skills/dramake/references/reference-graph-and-storyboard-images.md").read_text(encoding="utf-8")
        self.assertIn("reference-graph-and-storyboard-images.md", skill)
        for marker in ("参考资产图谱", "角色设定图", "场景与道具设定图", "分镜图生成", "EXACT CAST COUNT", "must_not_transfer", "引用编译检查"):
            self.assertIn(marker, method)
        for forbidden in ("Higgsfield", "Hell Grind", "LibTV", "StoryMind", "DramaDirector"):
            self.assertNotIn(forbidden, method)

    def test_runtime_model_resolution_and_request_recovery(self):
        router = (ROOT / "skills/dramake/references/model-router.md").read_text(encoding="utf-8")
        state = (ROOT / "skills/dramake/references/project-state.md").read_text(encoding="utf-8")
        card = (ROOT / "skills/dramake/assets/templates/model-card.yaml").read_text(encoding="utf-8")
        for marker in ("运行时能力解析器", "精确 model ID", "Kling 3 Omni", "dry_run"):
            self.assertIn(marker, router)
        for marker in ("previewed", "confirmed", "任务历史", "DAG"):
            self.assertIn(marker, state)
        for marker in ("exact_model_id", "schema_source", "fresh_until", "task_recovery_method"):
            self.assertIn(marker, card)

    def test_coverage_and_spend_templates_validate(self):
        templates = ROOT / "skills/dramake/assets/templates"
        result = subprocess.run(
            [
                "python3", str(ROOT / "scripts/validate_plan.py"),
                "--coverage", str(templates / "coverage-plan.csv"),
                "--spend", str(templates / "spend-ledger.csv"),
            ],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_high_density_douyin_pacing_preset(self):
        chinese = (ROOT / "skills/dramake/references/story-and-pacing.md").read_text(encoding="utf-8")
        english = (ROOT / "skills/dramake/references/en/story-and-pacing.md").read_text(encoding="utf-8")
        for marker in ("3 秒", "10 秒", "18–24", "15–25", "4–7", "固定宏观目标", "不等于一句台词、一次切镜或一个生成请求"):
            self.assertIn(marker, chinese)
        for marker in ("3 seconds", "10 seconds", "18–24", "15–25", "4–7", "macro goal", "does not equal one line, one cut, or one generation request"):
            self.assertIn(marker, english)

    def test_wan3_reference_dialogue_route_has_real_constraints(self):
        chinese = (ROOT / "skills/dramake/references/model-router.md").read_text(encoding="utf-8")
        english = (ROOT / "skills/dramake/references/en/model-router.md").read_text(encoding="utf-8")
        for marker in ("Wan 3 参考驱动对白长段", "Audio 1 → 角色 A", "无非叙事背景音乐", "互斥", "输入视频总时长 + 输出时长 ≤ 30 秒", "参考素材表达的是控制意图，不是保证"):
            self.assertIn(marker, chinese)
        for marker in ("Wan 3 reference-driven long dialogue blocks", "Audio 1 → Character A", "no non-diegetic background music", "mutually exclusive", "input-video duration plus output duration", "References express control intent, not a guarantee"):
            self.assertIn(marker, english)

    def test_prop_physics_and_impact_workflow(self):
        templates = ROOT / "skills/dramake/assets/templates"
        prop_zh = (templates / "prop-bible.md").read_text(encoding="utf-8")
        prop_en = (templates / "en/prop-bible.md").read_text(encoding="utf-8")
        physics_zh = (ROOT / "skills/dramake/references/physics-and-failure-modes.md").read_text(encoding="utf-8")
        camera_en = (ROOT / "skills/dramake/references/en/directing-camera-and-pacing.md").read_text(encoding="utf-8")
        for marker in ("prop_id", "text_plate_id", "中性光", "GPT Image", "状态机", "后期跟踪合成"):
            self.assertIn(marker, prop_zh)
        for marker in ("prop_id", "text_plate_id", "neutral-light", "GPT Image", "State machine", "track and composite"):
            self.assertIn(marker, prop_en)
        for marker in ("physical_start_state", "control_input", "world_motion_vector", "screen_motion_vector", "头盔脱落", "成片仍向前"):
            self.assertIn(marker, physics_zh)
        for marker in ("Impact shots and sensory peaks", "near-lens occlusion", "camera jolt", "consequence/recovery", "Hero Insert"):
            self.assertIn(marker, camera_en)

    def test_comedy_legibility_and_animated_performance_workflow(self):
        chinese = (ROOT / "skills/dramake/references/comedy-and-animated-performance.md").read_text(encoding="utf-8")
        english = (ROOT / "skills/dramake/references/en/comedy-and-animated-performance.md").read_text(encoding="utf-8")
        for marker in ("宏观因果链", "观众信息优势", "0.6–1.0 秒", "反应角色", "动画演员混合", "5%–12%", "说话人错配"):
            self.assertIn(marker, chinese)
        for marker in ("macro causal chain", "audience_advantage", "0.6–1.0 seconds", "reaction characters", "animated-actor hybrid", "5–12%", "speaker misbinding"):
            self.assertIn(marker, english)

    def test_template_columns(self):
        path = ROOT / "skills/dramake/assets/templates/continuity-ledger.csv"
        with path.open(newline="", encoding="utf-8") as handle:
            headers = next(csv.reader(handle))
        for required in ("block_id", "accepted_parent_clip", "character_identity", "entry_state", "exit_state", "physical_contact_points", "canonical_prop_ids", "prop_state_ids", "text_plate_ids"):
            self.assertIn(required, headers)

    def test_directing_voice_and_audio_templates(self):
        templates = ROOT / "skills/dramake/assets/templates"
        required_by_file = {
            "block-manifest.csv": (
                "scene_id", "parent_block_id", "aspect_ratio", "directorial_intention",
                "internal_shots", "camera_motivation", "reference_authority", "voice_ids",
                "canonical_prop_ids", "text_plate_ids", "physical_event_contract", "impact_role",
                "macro_goal_id", "macro_causal_contribution", "event_load_budget",
                "comedy_contract_ids", "performance_states",
            ),
            "shot-plan.csv": (
                "shot_id", "value_before", "value_after", "camera_start", "camera_end",
                "subject_endpoint", "audio_in", "audio_out", "canonical_prop_ids",
                "prop_state_ids", "text_plate_ids", "physical_start_state", "control_input",
                "world_motion_vector", "screen_motion_vector", "physical_phase_sequence",
                "physical_end_state", "impact_role", "impact_pattern", "gag_setup",
                "visible_cause", "audience_advantage", "reaction_hold", "payoff",
                "story_consequence", "speaker_binding", "non_speaker_mouth_state",
                "performance_exaggeration", "prop_count_state",
            ),
            "voice-bible.csv": (
                "voice_id", "character_id", "pitch_center_range", "speaking_rate",
                "reference_asset", "forbidden_cross_bindings",
            ),
            "audio-continuity.csv": (
                "voice_id", "ambience_in", "ambience_out", "bgm_phrase_in",
                "bgm_phrase_out", "reverb_tail", "loudness_target", "source_type",
                "visible_mouth_owner", "non_speaker_mouth_state", "turn_order",
            ),
        }
        for filename, required in required_by_file.items():
            with (templates / filename).open(newline="", encoding="utf-8") as handle:
                headers = next(csv.reader(handle))
            for column in required:
                self.assertIn(column, headers, f"{filename} missing {column}")

    def test_execution_platform_is_user_selectable(self):
        text = (ROOT / "skills/dramake/SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("不绑定单一平台", text)
        self.assertIn("执行平台由用户选择", text)

    def test_skill_frontmatter_and_general_scope(self):
        text = (ROOT / "skills/dramake/SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\nname: dramake\n"))
        frontmatter = text.split("---", 2)[1]
        self.assertIn("description:", frontmatter)
        for scope in ("真人", "动画/漫剧", "品牌剧情"):
            self.assertIn(scope, frontmatter)

    def test_required_general_profiles_exist(self):
        text = (ROOT / "skills/dramake/references/content-profiles.md").read_text(encoding="utf-8")
        for profile in ("真人剧情", "宠物/动物主角", "动画/漫剧", "品牌/产品剧情"):
            self.assertIn(profile, text)

    def test_english_default_and_chinese_readme_exist(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        chinese = (ROOT / "README.zh-CN.md").read_text(encoding="utf-8")
        english_alias = (ROOT / "README.en.md").read_text(encoding="utf-8")
        for phrase in ("From Text to Final Cut", "Douyin", "Hongguo Short Drama", "Dramake", "README.zh-CN.md"):
            self.assertIn(phrase, readme)
        for phrase in ("文字", "抖音", "红果短剧", "横屏", "竖屏", "Dramake", "README.md"):
            self.assertIn(phrase, chinese)
        for phrase in ("From Text to Final Cut", "Dramake"):
            self.assertIn(phrase, english_alias)
        self.assertTrue((ROOT / "skills/dramake/SKILL.en.md").is_file())

    def test_modular_subskills_are_valid_and_concise(self):
        expected = (
            "dramake-en",
            "dramake-novel-adapt",
            "dramake-character-bible",
            "dramake-storyboard",
            "dramake-seedance25",
            "dramake-wan3",
            "dramake-minimax-h3",
            "dramake-magi2",
            "dramake-muse2",
            "dramake-anti-slop-review",
            "dramake-delivery-qa",
        )
        for skill_name in expected:
            path = ROOT / "skills" / skill_name / "SKILL.md"
            self.assertTrue(path.is_file(), f"missing {path}")
            text = path.read_text(encoding="utf-8")
            self.assertTrue(text.startswith(f"---\nname: {skill_name}\n"), f"bad frontmatter start in {skill_name}")
            frontmatter = text.split("---", 2)[1]
            self.assertIn("description:", frontmatter)
            self.assertIn("version: 1.6.1", frontmatter)
            self.assertLessEqual(len(text.splitlines()), 200, f"{skill_name} should stay focused and concise")

    def test_ecosystem_manifests_and_mcp_bridges(self):
        expected_skills = {
            "dramake",
            "dramake-en",
            "dramake-novel-adapt",
            "dramake-character-bible",
            "dramake-storyboard",
            "dramake-seedance25",
            "dramake-wan3",
            "dramake-minimax-h3",
            "dramake-magi2",
            "dramake-muse2",
            "dramake-anti-slop-review",
            "dramake-delivery-qa",
        }
        marketplace = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(marketplace["plugins"][0]["version"], "1.6.1")
        listed_marketplace = {item.lstrip("./") for item in marketplace["plugins"][0]["skills"]}
        self.assertEqual(listed_marketplace, expected_skills)

        clawhub = json.loads((ROOT / ".clawhub/manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(clawhub["version"], "1.6.1")
        self.assertTrue(clawhub.get("tags"))
        listed_clawhub = {entry["name"] for entry in clawhub["skills"]}
        self.assertEqual(listed_clawhub, expected_skills)

        for rel in ("skills/dramake/references/mcp-bridges.md", "skills/dramake/references/en/mcp-bridges.md"):
            text = (ROOT / rel).read_text(encoding="utf-8")
            for marker in ("clipforge-mcp", "hotclip-mcp", "ffmpeg-skill", "shot-manifest.json", '"schema_version": "1.0"'):
                self.assertIn(marker, text, f"{marker} missing in {rel}")

        for card_name in ("model-card.seedance25.example.yaml", "model-card.wan3.example.yaml"):
            card_text = (ROOT / "skills/dramake/assets/templates" / card_name).read_text(encoding="utf-8")
            for marker in ("model_family:", "exact_model_id:", "schema_source:", "fresh_until:", "task_recovery_method:"):
                self.assertIn(marker, card_text, f"{marker} missing in {card_name}")

        ci_text = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        for marker in ("ffmpeg", "unittest discover", "check_bilingual.py", "validate_plan.py", "--coverage", "--spend", "package_skill.py --verify"):
            self.assertIn(marker, ci_text, f"{marker} missing in .github/workflows/ci.yml")

    def test_no_removed_platform_or_acknowledgement_copy(self):
        forbidden = ("atlas" + " cloud", "third-party" + " notices", "workflow" + " landscape")
        for path in ROOT.rglob("*"):
            if not path.is_file() or ".git" in path.parts or "dist" in path.parts or "tests" in path.parts:
                continue
            if path.suffix.lower() not in {".md", ".json", ".py", ".yaml", ".yml", ".csv", ".cff"}:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore").lower()
            for phrase in forbidden:
                self.assertNotIn(phrase, text, f"{phrase!r} found in {path}")

    def test_bilingual_docs_and_versions_are_synchronized(self):
        result = subprocess.run(
            ["python3", str(ROOT / "scripts/check_bilingual.py")],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_empty_templates_pass_full_validator(self):
        templates = ROOT / "skills/dramake/assets/templates"
        command = [
            "python3", str(ROOT / "scripts/validate_plan.py"),
            "--continuity", str(templates / "continuity-ledger.csv"),
            "--block-manifest", str(templates / "block-manifest.csv"),
            "--shot-plan", str(templates / "shot-plan.csv"),
            "--voice-bible", str(templates / "voice-bible.csv"),
            "--audio-continuity", str(templates / "audio-continuity.csv"),
            "--cost", str(templates / "cost-plan.csv"),
        ]
        result = subprocess.run(command, capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_complete_valid_plan_passes_cross_file_validator(self):
        templates = ROOT / "skills/dramake/assets/templates"
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            paths = {name: tmp_path / name for name in (
                "continuity-ledger.csv", "block-manifest.csv", "shot-plan.csv",
                "voice-bible.csv", "audio-continuity.csv", "cost-plan.csv",
            )}
            base_state = {
                "scene_id": "S1", "character_identity": "HERO", "wardrobe_or_surface": "blue coat",
                "phone_or_prop_orientation": "front", "voice_ids": "V1", "audio_in": "room tone",
                "audio_out": "room tone", "open_motion_vectors": "walking right",
                "physical_contact_points": "hand-door", "reanchor_source": "hero-master.png",
            }
            self.write_template_rows(paths["continuity-ledger.csv"], templates / "continuity-ledger.csv", [
                {**base_state, "block_id": "B01", "status": "accepted", "entry_state": "hero outside",
                 "exit_state": "hero inside", "observed_exit_state": "hero inside", "tail_frame": "B01_tail.png"},
                {**base_state, "block_id": "B02", "status": "planned", "accepted_parent_clip": "B01",
                 "entry_state": "hero inside", "exit_state": "hero seated"},
            ])
            block_base = {
                "scene_id": "S1", "aspect_ratio": "9:16", "location_time": "room-day",
                "generated_duration_s": "10", "edit_beats": "2", "internal_shots": "2",
                "arc_position": "rising", "directorial_intention": "turn caution into trust",
                "capability_needs": "native-dialogue", "selected_route": "runtime-choice",
                "reference_authority": "identity=hero-master.png", "dialogue_route": "native",
                "voice_ids": "V1", "audio_in": "room tone", "audio_out": "room tone",
                "physical_contact_points": "hand-door", "camera_start": "medium", "camera_path": "push",
                "camera_motivation": "reveal decision", "camera_end": "close", "subject_endpoint": "stable look",
                "transition_in": "action", "transition_out": "eyeline", "reanchor_required": "false",
                "physical_event_contract": "hand approaches; grips; pulls; door opens; remains open",
                "impact_role": "none",
            }
            self.write_template_rows(paths["block-manifest.csv"], templates / "block-manifest.csv", [
                {**block_base, "block_id": "B01", "purpose": "hook", "value_before": "safe",
                 "value_after": "concerned", "entry_state": "hero outside", "exit_state": "hero inside",
                 "candidate_status": "accepted", "observed_exit_state": "hero inside", "tail_frame": "B01_tail.png"},
                {**block_base, "block_id": "B02", "parent_block_id": "B01", "purpose": "turn",
                 "value_before": "concerned", "value_after": "trusting", "entry_state": "hero inside",
                 "exit_state": "hero seated", "candidate_status": "planned"},
            ])
            shot_base = {
                "scene_id": "S1", "directorial_intention": "turn caution into trust",
                "narrative_job": "advance choice", "subject_action": "opens door",
                "listener_or_world_reaction": "room quiets", "camera_start": "medium", "camera_path": "push",
                "camera_motivation": "reveal decision", "camera_end": "close", "subject_endpoint": "stable look",
                "screen_direction": "left-to-right", "reference_authority": "identity=hero-master.png",
                "dialogue_or_sound": "short line", "audio_in": "room tone", "audio_out": "room tone",
                "physical_contact_points": "hand-door", "transition_in": "action", "transition_out": "eyeline",
                "physical_start_state": "hand away; door closed", "control_input": "right hand pulls handle",
                "world_motion_vector": "door rotates inward", "screen_motion_vector": "door edge moves right",
                "physical_phase_sequence": "approach; grip; pull; rotate; open",
                "physical_end_state": "door open; hand released", "impact_role": "none",
                "status": "planned",
            }
            self.write_template_rows(paths["shot-plan.csv"], templates / "shot-plan.csv", [
                {**shot_base, "shot_id": "SH01", "block_id": "B01", "edit_beat": "1", "start_s": "0", "end_s": "5", "value_before": "safe", "value_after": "alert"},
                {**shot_base, "shot_id": "SH02", "block_id": "B01", "edit_beat": "2", "start_s": "5", "end_s": "10", "value_before": "alert", "value_after": "concerned"},
                {**shot_base, "shot_id": "SH03", "block_id": "B02", "edit_beat": "1", "start_s": "0", "end_s": "5", "value_before": "concerned", "value_after": "hopeful"},
                {**shot_base, "shot_id": "SH04", "block_id": "B02", "edit_beat": "2", "start_s": "5", "end_s": "10", "value_before": "hopeful", "value_after": "trusting"},
            ])
            self.write_template_rows(paths["voice-bible.csv"], templates / "voice-bible.csv", [{
                "voice_id": "V1", "character_id": "HERO", "language": "zh-CN", "accent": "standard",
                "timbre": "warm", "pitch_center_range": "mid", "speaking_rate": "fast",
                "emotional_baseline": "restrained", "rights_status": "owned", "forbidden_cross_bindings": "none",
            }])
            audio_base = {
                "scene_id": "S1", "active_speaker": "HERO", "voice_id": "V1", "dialogue_status": "planned",
                "ambience_in": "room tone", "ambience_out": "room tone", "bgm_phrase_in": "cue-a",
                "bgm_phrase_out": "cue-a", "sfx_sync_cue": "door latch", "reverb_tail": "small room",
                "loudness_target": "-16 LUFS", "reference_audio_owner": "V1", "post_action": "mix",
                "qa_status": "planned", "source_type": "visible", "visible_mouth_owner": "HERO",
                "non_speaker_mouth_state": "closed", "turn_order": "1",
            }
            self.write_template_rows(paths["audio-continuity.csv"], templates / "audio-continuity.csv", [
                {**audio_base, "block_id": "B01"}, {**audio_base, "block_id": "B02"},
            ])
            self.write_template_rows(paths["cost-plan.csv"], templates / "cost-plan.csv", [{
                "route_id": "R1", "provider": "runtime-choice", "model": "capability-route",
                "quality_mode": "balanced", "authorization_mode": "approved-batch", "duration_s": "10",
                "resolution": "720p", "blocks": "2", "candidates": "1", "unit_price": "0.05",
                "currency": "USD", "retry_factor": "1.5", "cap_requests": "3", "price_checked_at": "2026-08-25",
            }])
            command = ["python3", str(ROOT / "scripts/validate_plan.py")]
            for flag, filename in (
                ("--continuity", "continuity-ledger.csv"), ("--block-manifest", "block-manifest.csv"),
                ("--shot-plan", "shot-plan.csv"), ("--voice-bible", "voice-bible.csv"),
                ("--audio-continuity", "audio-continuity.csv"), ("--cost", "cost-plan.csv"),
            ):
                command.extend((flag, str(paths[filename])))
            result = subprocess.run(command, capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_validator_rejects_unaccepted_parent_and_sparse_long_block(self):
        continuity_headers = (ROOT / "skills/dramake/assets/templates/continuity-ledger.csv").read_text(encoding="utf-8").strip()
        block_headers = (ROOT / "skills/dramake/assets/templates/block-manifest.csv").read_text(encoding="utf-8").strip()
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            continuity = tmp_path / "continuity.csv"
            blocks = tmp_path / "blocks.csv"
            continuity.write_text(
                continuity_headers + "\n"
                "B01,S1,generated,,room,day,left-to-right,hero,blue coat,standing,phone,front,dry,left,V1,room,room,,hand to phone,start,end,,,,\n"
                "B02,S1,ready,B01,room,day,left-to-right,hero,blue coat,standing,phone,front,dry,left,V1,room,room,,hand to phone,start,end,,,,\n",
                encoding="utf-8",
            )
            blocks.write_text(
                block_headers + "\n"
                "B01,S1,,hook,,9:16,room,30,1,1,open,create tension,safe,threatened,start,end,long,route,identity=image1,native,V1,room,room,hand-phone,wide,push,reveal,close,phone raised,cut,match,false,planned,,,,\n",
                encoding="utf-8",
            )
            result = subprocess.run(
                ["python3", str(ROOT / "scripts/validate_plan.py"), "--continuity", str(continuity), "--block-manifest", str(blocks)],
                capture_output=True, text=True, check=False,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("requires accepted parent", result.stdout)
            self.assertIn("at least 4 edit beats", result.stdout)

    def test_validator_rejects_cross_file_voice_and_shot_errors(self):
        templates = ROOT / "skills/dramake/assets/templates"
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            blocks = tmp_path / "blocks.csv"
            shots = tmp_path / "shots.csv"
            voices = tmp_path / "voices.csv"
            blocks.write_text(
                (templates / "block-manifest.csv").read_text(encoding="utf-8").strip() + "\n"
                "B01,S1,,hook,,9:16,room,10,2,1,open,reveal fear,safe,unsafe,start,end,long,route,identity=hero,native,V_MISSING,room,room,hand-phone,wide,push,reveal,close,phone raised,cut,match,false,planned,,,,\n",
                encoding="utf-8",
            )
            shots.write_text(
                (templates / "shot-plan.csv").read_text(encoding="utf-8").strip() + "\n"
                "SH01,S1,B01,beat1,0,12,reveal,reveal fear,safe,unsafe,raise phone,listener reacts,medium,wide,push,reveal,close,phone raised,left,identity=hero,line,room,room,hand-phone,cut,match,planned,\n",
                encoding="utf-8",
            )
            voices.write_text(
                (templates / "voice-bible.csv").read_text(encoding="utf-8").strip() + "\n"
                "V1,HERO,zh-CN,standard,,adult female,warm,mid,fast,low,calm,urgent,close mic,,,none,\n",
                encoding="utf-8",
            )
            result = subprocess.run(
                [
                    "python3", str(ROOT / "scripts/validate_plan.py"),
                    "--block-manifest", str(blocks),
                    "--shot-plan", str(shots),
                    "--voice-bible", str(voices),
                ],
                capture_output=True, text=True, check=False,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("unknown voice_id", result.stdout)
            self.assertIn("shot exceeds parent block duration", result.stdout)
            self.assertIn("contact block requires physical_event_contract", result.stdout)
            self.assertIn("contact shot requires physical_start_state", result.stdout)

    def test_operational_spatial_series_and_delivery_modules_are_routed(self):
        skill = (ROOT / "skills/dramake/SKILL.md").read_text(encoding="utf-8")
        files_and_markers = {
            "production-operations-and-recovery.md": ("idempotency_key", "unknown", "候选谱系", "适配器边界"),
            "spatial-blocking-and-world-state.md": ("空间锚点", "反射拓扑", "巨物", "空间反向检查"),
            "series-memory-and-source-adaptation.md": ("人物知识", "valid_from/valid_to", "resume_cursor", "记忆门禁"),
            "editing-delivery-and-release.md": ("source_in/source_out", "可编辑交付", "黑帧", "平台上传成功不代表内容通过"),
        }
        for filename, markers in files_and_markers.items():
            self.assertIn(filename, skill)
            text = (ROOT / "skills/dramake/references" / filename).read_text(encoding="utf-8")
            for marker in markers:
                self.assertIn(marker, text)
            for forbidden in ("SeeReel", "StoryMind", "Jellyfish", "DramaClaw", "Higgsfield", "LibTV"):
                self.assertNotIn(forbidden, text)

    def test_new_empty_templates_pass_validator(self):
        templates = ROOT / "skills/dramake/assets/templates"
        result = subprocess.run(
            [
                "python3", str(ROOT / "scripts/validate_plan.py"),
                "--jobs", str(templates / "generation-jobs.csv"),
                "--spatial", str(templates / "spatial-plan.csv"),
                "--story-memory", str(templates / "story-memory.csv"),
                "--candidates", str(templates / "candidate-scorecard.csv"),
                "--timeline", str(templates / "edit-timeline.csv"),
            ],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_generation_job_and_candidate_hard_gates_reject_bad_state(self):
        templates = ROOT / "skills/dramake/assets/templates"
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            jobs = tmp_path / "jobs.csv"
            candidates = tmp_path / "candidates.csv"
            job_base = {
                "block_id": "B01", "provider": "runtime", "exact_model_id": "model-v1",
                "mode": "i2v", "request_fingerprint": "fp-1", "idempotency_key": "same-key",
                "prompt_version": "p1", "params_version": "v1", "reference_digest": "ref-1",
                "context_path": "blocks/B01", "authorization_scope_id": "AUTH-1",
                "quoted_cost": "1", "currency": "USD", "status": "processing",
                "retry_count": "0", "max_retries": "1",
            }
            self.write_template_rows(jobs, templates / "generation-jobs.csv", [
                {**job_base, "job_id": "J01"},
                {**job_base, "job_id": "J02"},
            ])
            self.write_template_rows(candidates, templates / "candidate-scorecard.csv", [{
                "review_id": "R01", "block_id": "B01", "job_id": "J01",
                "blind_candidate_id": "C-A", "must_hit_result": "fail", "narrative_job": "hook",
                "identity_score": "4", "spatial_score": "4", "physics_score": "4",
                "acting_score": "4", "audio_score": "4", "editability_score": "4",
                "useful_surprise_score": "4", "accepted_ranges": "0-4", "p0_findings": "wrong action",
                "reviewer_role": "critic", "decision": "accepted",
            }])
            result = subprocess.run(
                ["python3", str(ROOT / "scripts/validate_plan.py"), "--jobs", str(jobs), "--candidates", str(candidates)],
                capture_output=True, text=True, check=False,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("duplicate active idempotency_key", result.stdout)
            self.assertIn("accepted candidate requires passed MUST-HIT", result.stdout)


if __name__ == "__main__":
    unittest.main()
