"""Optional integration check with the official Python SDK (1.30.0 & 2.4.1). Run from the repo root."""
import asyncio
import json
from pathlib import Path
import sys
import tempfile

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "skills/dramake/assets/examples"
EXPECTED_TOOLS = {
    "init_project",
    "validate_plan",
    "continuity_patch",
    "estimate_cost",
    "render_roughcut",
    "check_export",
    "reference_frames",
    "build_animatic_preview",
    "optimize_episode_budget",
}


async def main():
    server = StdioServerParameters(command=sys.executable, args=[str(ROOT / "mcp/dramake_mcp.py")])
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        path = tmp_dir / "continuity-bible.json"
        original = json.loads((ASSETS / path.name).read_text(encoding="utf-8"))
        source = json.loads((ASSETS / "continuity-conflicts.json").read_text(encoding="utf-8"))
        path.write_text(json.dumps(source), encoding="utf-8")
        async with stdio_client(server) as (reader, writer), ClientSession(reader, writer) as session:
            info = await session.initialize()
            tools = await session.list_tools()
            names = {tool.name for tool in tools.tools}
            assert names == EXPECTED_TOOLS, f"unexpected tools: {sorted(names)}"
            for tool in tools.tools:
                ann = tool.annotations
                assert ann is not None, f"{tool.name} missing annotations"
                ann_dict = ann.model_dump(by_alias=True) if hasattr(ann, "model_dump") else dict(ann)
                assert isinstance(ann_dict.get("title"), str) and ann_dict["title"].strip(), f"{tool.name} missing title"
                for hint in ("readOnlyHint", "destructiveHint", "idempotentHint", "openWorldHint"):
                    assert isinstance(ann_dict.get(hint), bool), f"{tool.name} missing boolean {hint}: {ann_dict}"
            # SDK 2 uses snake_case for the wire fields exposed as camelCase by SDK 1.
            server_info = info.server_info if hasattr(info, "server_info") else info.serverInfo
            protocol = info.protocol_version if hasattr(info, "protocol_version") else info.protocolVersion
            print(server_info.name, server_info.version, protocol, sorted(names))

            async def call(name, params, error=False):
                result = await session.call_tool(name, arguments=params)
                failed = result.is_error if hasattr(result, "is_error") else result.isError
                assert failed == error, result
                return json.loads(result.content[0].text)

            args = {"continuity_bible": str(path)}
            broken = await call("validate_plan", args, error=True)
            patch = broken["continuity_patch"]
            assert len(patch["edits"]) == 5 and not patch["unresolved"]
            preview = await call("continuity_patch", args)
            assert preview["continuity_patch"] == patch and "patched_bible" not in preview
            fixed = await call("continuity_patch", {**args, "patch": patch})
            assert fixed["patched_bible"] == original and fixed["continuity_report"]["ok"]
            patch["edits"][0]["after"] = "unreviewed"
            await call("continuity_patch", {**args, "patch": patch}, error=True)
            assert json.loads(path.read_text(encoding="utf-8")) == source and list(tmp_dir.iterdir()) == [path]
            model = await call("validate_plan", {"model_shots": str(ASSETS / "model-shots.json")})
            assert len(model["model_report"]["prompts"]) == 14
            assert model["model_report"]["prompts"][12]["official_model_id"] == "fal-ai/ltx-2.5/text-to-video/fast"
            assert model["model_report"]["prompts"][12]["license_tier"] == "open-weights-community"
            assert model["model_report"]["prompts"][13]["official_model_id"] == "fal-ai/ltx-2.5/text-to-video/pro"

            # v1.6.0: retired Sora interception over MCP
            sora_path = tmp_dir / "sora-shots.json"
            sora_path.write_text(json.dumps({
                "schema": "dramake.model-shots.v1",
                "shots": [{
                    "shot_id": "legacy-01", "model": "sora-2", "mode": "t2v", "duration_s": 5,
                    "aspect_ratio": "16:9", "native_audio": True, "subject": "city street",
                    "camera": "slow push", "entry_state": "empty road", "exit_state": "car passes",
                    "beats": [{"at_s": 0, "action": "car enters frame"}],
                }],
            }), encoding="utf-8")
            sora_res = await call("validate_plan", {"model_shots": str(sora_path)}, error=True)
            assert sora_res["model_report"]["issues"][0]["code"] == "deprecated_model"
            assert sora_res["model_report"]["issues"][0]["retired_on"] == "2026-09-24"

            # v1.5.0 / v1.6.0: build_animatic_preview
            manifest_out = tmp_dir / "shot-manifest.json"
            rc = await call("render_roughcut", {
                "timeline": str(ROOT / "docs/continuity/edit-timeline.csv"),
                "continuity_bible": str(ROOT / "docs/continuity/continuity-bible.json"),
                "episode_id": "ep01",
                "output_manifest": str(manifest_out),
            })
            assert rc["ok"] and manifest_out.is_file()
            animatic_out = tmp_dir / "animatic.html"
            anim = await call("build_animatic_preview", {
                "manifest": str(manifest_out),
                "dialogues": rc["artifacts"]["dialogues"],
                "continuity_bible": str(ROOT / "docs/continuity/continuity-bible.json"),
                "episode_id": "ep01",
                "output_html": str(animatic_out),
            })
            assert anim["ok"] and animatic_out.is_file()
            html_body = animatic_out.read_text(encoding="utf-8")
            assert "http://" not in html_body and "https://" not in html_body
            assert anim["diagnostics"]["hook_3s"]["score"] >= 70
            assert anim["diagnostics"]["continuity"]["status"] == "verified"

            # v1.6.0: optimize_episode_budget (with over-limit split + official Model ID production bundle)
            episode_json = tmp_dir / "long-episode.json"
            episode_json.write_text(json.dumps({
                "project_id": "sdk-smoke",
                "episode_id": "ep01",
                "title": "SDK Smoke 12-Shot Episode",
                "aspect_ratio": "9:16",
                "shots": [
                    {"id": f"S{i:02d}", "title": "Hero close-up dialogue" if i % 4 == 1 else ("Complex action fight" if i % 4 == 2 else ("Transition wide establishing" if i % 4 == 3 else "Static prop insert")),
                     "duration_s": 36.0 if i == 2 else 4.0,
                     "shot_type": "complex_action" if i == 2 else ""}
                    for i in range(1, 13)
                ],
            }), encoding="utf-8")
            bundle_dir = tmp_dir / "bundle"
            budget = await call("optimize_episode_budget", {
                "input_path": str(episode_json),
                "strategy": "balanced",
                "output_bundle_dir": str(bundle_dir),
            })
            plan = budget["budget_plan"]
            assert plan["schema"] == "dramake.budget-plan.v1"
            assert "Reference planning rates" in plan["pricing_disclaimer"]
            assert plan["summary"]["original_shots"] == 12
            assert set(plan["production_exports"].keys()) == {"clipforge", "muxgate", "nodereel"}
            assert (bundle_dir / "clipforge-manifest.json").is_file()
            assert (bundle_dir / "muxgate-jobs.json").is_file()
            assert (bundle_dir / "nodereel-pipeline.json").is_file()
            mg_models = {j["provider_model"] for j in plan["production_exports"]["muxgate"]["jobs"]}
            assert "meta/muse-video-2" in mg_models or "doubao-seedance-2-6-261215" in mg_models
            assert all(j.get("license_tier") for j in plan["production_exports"]["muxgate"]["jobs"])

            # v1.7.0: commercial_safe_only mode filters out open-weights-community & local-owned routes
            safe_budget = await call("optimize_episode_budget", {
                "input_path": str(episode_json),
                "strategy": "economy",
                "commercial_safe_only": True,
            })
            safe_plan = safe_budget["budget_plan"]
            assert safe_plan["commercial_safe_only"] is True
            assert set(safe_plan["summary"]["license_tiers_used"]).issubset({"commercial-api", "open-weights-apache2"})

            print(
                "9 tools verified: continuity patch, 14 model presets (incl. LTX-2.5 Fast/Pro & HappyWan 45s) + Sora guard, "
                f"animatic ({anim['shot_count']} shots, hook={anim['diagnostics']['hook_3s']['score']}), "
                f"budget ({plan['summary']['original_shots']} shots, savings={plan['summary']['savings_pct']}%, commercial-safe OK)"
            )


if __name__ == "__main__":
    asyncio.run(main())
