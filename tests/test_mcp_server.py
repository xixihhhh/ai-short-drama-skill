"""End-to-end stdio JSON-RPC 2.0 tests for mcp/dramake_mcp.py."""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
MCP_SERVER = ROOT / "mcp" / "dramake_mcp.py"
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


class McpClient:
    """Minimal stdio JSON-RPC 2.0 client supporting NDJSON and Content-Length modes."""

    def __init__(self, framing: str = "ndjson") -> None:
        self.framing = framing
        self.proc = subprocess.Popen(
            [sys.executable, str(MCP_SERVER)],
            cwd=str(ROOT),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        self._next_id = 1

    def send(self, payload: dict) -> None:
        assert self.proc.stdin is not None
        raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        if self.framing == "content-length":
            self.proc.stdin.write(f"Content-Length: {len(raw)}\r\n\r\n".encode("ascii") + raw)
        else:
            self.proc.stdin.write(raw + b"\n")
        self.proc.stdin.flush()

    def recv(self) -> dict:
        assert self.proc.stdout is not None
        if self.framing == "content-length":
            header = self.proc.stdout.readline()
            if not header:
                stderr = self.proc.stderr.read().decode("utf-8", errors="replace") if self.proc.stderr else ""
                raise AssertionError(f"MCP server closed stdout unexpectedly. stderr={stderr}")
            length = int(header.decode("ascii").split(":", 1)[1].strip())
            while True:
                line = self.proc.stdout.readline()
                if not line or line in (b"\r\n", b"\n"):
                    break
            body = self.proc.stdout.read(length)
            return json.loads(body.decode("utf-8"))
        line = self.proc.stdout.readline()
        if not line:
            stderr = self.proc.stderr.read().decode("utf-8", errors="replace") if self.proc.stderr else ""
            raise AssertionError(f"MCP server closed stdout unexpectedly. stderr={stderr}")
        return json.loads(line.decode("utf-8"))

    def request(self, method: str, params: dict | None = None) -> dict:
        req_id = self._next_id
        self._next_id += 1
        msg = {"jsonrpc": "2.0", "id": req_id, "method": method}
        if params is not None:
            msg["params"] = params
        self.send(msg)
        resp = self.recv()
        if resp.get("id") != req_id:
            raise AssertionError(f"Mismatched response id: expected {req_id}, got {resp}")
        return resp

    def notify(self, method: str, params: dict | None = None) -> None:
        msg = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            msg["params"] = params
        self.send(msg)

    def close(self) -> int:
        if self.proc.stdin:
            self.proc.stdin.close()
        rc = self.proc.wait(timeout=10)
        if self.proc.stdout:
            self.proc.stdout.close()
        if self.proc.stderr:
            self.proc.stderr.close()
        return rc

    def __enter__(self) -> McpClient:
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()


class DramakeMcpServerTests(unittest.TestCase):
    def test_mcp_entrypoint_executable_and_server_json_valid(self):
        self.assertTrue(MCP_SERVER.is_file())
        self.assertTrue(MCP_SERVER.stat().st_mode & stat.S_IXUSR, "mcp/dramake_mcp.py must be executable (0755)")

        server_json = json.loads((ROOT / "mcp" / "server.json").read_text(encoding="utf-8"))
        self.assertEqual(server_json["$schema"], "https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json")
        self.assertTrue(1 <= len(server_json["description"]) <= 100)
        self.assertTrue(server_json["websiteUrl"].startswith("https://github.com/xixihhhh/ai-short-drama-skill/"))
        publisher_key = "io.modelcontextprotocol.registry/publisher-provided"
        self.assertEqual(set(server_json["_meta"]), {publisher_key})
        self.assertEqual(server_json["name"], "io.github.xixihhhh/dramake-mcp")
        self.assertTrue(server_json.get("version"))
        self.assertEqual(
            set(server_json["_meta"][publisher_key]["tools"]),
            EXPECTED_TOOLS,
        )

    def test_stdio_ndjson_lifecycle_and_tool_calls(self):
        with McpClient(framing="ndjson") as client:
            init = client.request(
                "initialize",
                {
                    "protocolVersion": "2025-03-26",
                    "capabilities": {},
                    "clientInfo": {"name": "dramake-test", "version": "1.0"},
                },
            )
            self.assertIn("result", init)
            self.assertEqual(init["result"]["protocolVersion"], "2025-03-26")
            self.assertEqual(init["result"]["serverInfo"]["name"], "dramake-mcp")

            client.notify("notifications/initialized")

            listed = client.request("tools/list")
            tools = listed["result"]["tools"]
            by_name = {t["name"]: t for t in tools}
            self.assertEqual(set(by_name.keys()), EXPECTED_TOOLS)
            titles = {t["annotations"]["title"] for t in tools}
            self.assertEqual(len(titles), len(EXPECTED_TOOLS), "every tool must have a unique annotations.title")
            for name, schema_entry in by_name.items():
                self.assertTrue(schema_entry.get("description"), f"{name} missing description")
                ann = schema_entry.get("annotations")
                self.assertIsInstance(ann, dict, f"{name} missing annotations")
                self.assertIsInstance(ann.get("title"), str, f"{name} missing annotations.title")
                self.assertTrue(ann["title"].strip(), f"{name} empty annotations.title")
                for hint in ("readOnlyHint", "destructiveHint", "idempotentHint", "openWorldHint"):
                    self.assertIsInstance(ann.get(hint), bool, f"{name} missing boolean annotations.{hint}")
                self.assertFalse(ann["destructiveHint"], f"{name} should be non-destructive")
                self.assertFalse(ann["openWorldHint"], f"{name} is an offline local tool")
                if name in {"validate_plan", "continuity_patch", "estimate_cost", "check_export"}:
                    self.assertTrue(ann["readOnlyHint"], f"{name} must be readOnlyHint=True")
                else:
                    self.assertFalse(ann["readOnlyHint"], f"{name} writes files and must be readOnlyHint=False")
                inp = schema_entry.get("inputSchema")
                self.assertIsInstance(inp, dict, f"{name} missing inputSchema")
                self.assertEqual(inp.get("type"), "object")
                self.assertIn("properties", inp)

            # 1. init_project
            with tempfile.TemporaryDirectory() as tmp:
                proj_dir = Path(tmp) / "mcp-drama"
                res_init = client.request(
                    "tools/call",
                    {
                        "name": "init_project",
                        "arguments": {
                            "target_dir": str(proj_dir),
                            "scope": "pack",
                            "lang": "en",
                            "title": "MCP Test Drama",
                            "clean_deliverable": True,
                        },
                    },
                )
                self.assertFalse(res_init["result"]["isError"], res_init)
                payload_init = json.loads(res_init["result"]["content"][0]["text"])
                self.assertTrue(payload_init["ok"])
                self.assertTrue((proj_dir / "project.yaml").is_file())
                self.assertTrue((proj_dir / "deliverables" / "script.md").is_file())
                self.assertTrue((proj_dir / "qa" / "gate-checklist.md").is_file())

                # 2. validate_plan (using auto-discovered project_dir)
                res_val = client.request(
                    "tools/call",
                    {
                        "name": "validate_plan",
                        "arguments": {"project_dir": str(proj_dir)},
                    },
                )
                self.assertFalse(res_val["result"]["isError"], res_val)
                payload_val = json.loads(res_val["result"]["content"][0]["text"])
                self.assertTrue(payload_val["ok"])
                self.assertIn("validation passed", payload_val["stdout"])

            # 3. estimate_cost
            res_cost = client.request(
                "tools/call",
                {
                    "name": "estimate_cost",
                    "arguments": {"csv_path": "skills/dramake/assets/templates/cost-plan.csv"},
                },
            )
            self.assertFalse(res_cost["result"]["isError"], res_cost)
            payload_cost = json.loads(res_cost["result"]["content"][0]["text"])
            self.assertTrue(payload_cost["ok"])

            # 4. validate_plan on bundled edit-handoff (--delivery) & media tools if FFmpeg present
            if shutil.which("ffmpeg") and shutil.which("ffprobe"):
                res_deliv = client.request(
                    "tools/call",
                    {
                        "name": "validate_plan",
                        "arguments": {
                            "delivery": True,
                            "timeline": "skills/dramake/assets/examples/edit-handoff/edit-timeline.csv",
                            "jobs": "skills/dramake/assets/examples/edit-handoff/generation-jobs.csv",
                            "candidates": "skills/dramake/assets/examples/edit-handoff/candidate-scorecard.csv",
                        },
                    },
                )
                self.assertFalse(res_deliv["result"]["isError"], res_deliv)
                self.assertTrue(json.loads(res_deliv["result"]["content"][0]["text"])["ok"])

                # 5. render_roughcut on examples/quick-try/
                with tempfile.TemporaryDirectory() as tmp:
                    out_dir = Path(tmp) / "quick-try-out"
                    res_rc = client.request(
                        "tools/call",
                        {
                            "name": "render_roughcut",
                            "arguments": {
                                "timeline": "examples/quick-try/edit-timeline.csv",
                                "out_dir": str(out_dir),
                            },
                        },
                    )
                    self.assertFalse(res_rc["result"]["isError"], res_rc)
                    payload_rc = json.loads(res_rc["result"]["content"][0]["text"])
                    self.assertTrue(payload_rc["ok"])
                    for key in ("roughcut_mp4", "storyboard_html", "edit_edl", "jianying_draft", "shot_manifest"):
                        self.assertIn(key, payload_rc["artifacts"])
                        self.assertTrue(Path(payload_rc["artifacts"][key]).is_file())

                    # 6. check_export on the rendered roughcut
                    res_exp = client.request(
                        "tools/call",
                        {
                            "name": "check_export",
                            "arguments": {
                                "video": payload_rc["artifacts"]["roughcut_mp4"],
                                "layout": "portrait",
                                "require_audio": True,
                                "srt": "examples/quick-try/subtitles.srt",
                            },
                        },
                    )
                    self.assertFalse(res_exp["result"]["isError"], res_exp)
                    payload_exp = json.loads(res_exp["result"]["content"][0]["text"])
                    self.assertTrue(payload_exp["ok"])
                    self.assertIn("portrait", payload_exp["report"])

                    # 7. reference_frames on bundled reference clip
                    sheet_out = Path(tmp) / "sheet.jpg"
                    res_ref = client.request(
                        "tools/call",
                        {
                            "name": "reference_frames",
                            "arguments": {
                                "action": "sheets",
                                "source": "skills/dramake/assets/examples/edit-handoff/reference.mp4",
                                "output": str(sheet_out),
                            },
                        },
                    )
                    self.assertFalse(res_ref["result"]["isError"], res_ref)
                    payload_ref = json.loads(res_ref["result"]["content"][0]["text"])
                    self.assertTrue(payload_ref["ok"])
                    self.assertTrue(sheet_out.is_file())
                    self.assertTrue(Path(payload_ref["manifest_csv"]).is_file())

    def test_continuity_and_dialogues_over_both_transports(self):
        example = ROOT / "skills/dramake/assets/examples/continuity-bible.json"
        for framing in ("ndjson", "content-length"):
            with self.subTest(framing=framing), tempfile.TemporaryDirectory() as tmp, McpClient(framing) as client:
                def call(name, **args):
                    result = client.request("tools/call", {"name": name, "arguments": args})["result"]
                    payload = json.loads(result["content"][0]["text"])
                    self.assertEqual(result["isError"], not payload["ok"])
                    return payload

                props = {tool["name"]: tool["inputSchema"]["properties"]
                         for tool in client.request("tools/list")["result"]["tools"]}
                self.assertIn("continuity_bible", props["validate_plan"])
                self.assertIn("output_dialogues", props["render_roughcut"])
                passed = call("validate_plan", continuity_bible=str(example))
                self.assertTrue(passed["continuity_report"]["ok"])
                self.assertIn("PASS", passed["continuity_markdown"])
                broken = json.loads(example.read_text(encoding="utf-8"))
                broken["episodes"][1]["shots"][0]["characters"]["mei"]["injuries"] = []
                (Path(tmp) / example.name).write_text(json.dumps(broken))
                failed = call("validate_plan", project_dir=tmp)
                self.assertFalse(failed["ok"])
                self.assertEqual(failed["continuity_report"]["issues"][0]["code"], "injuries_mismatch")
                self.assertIn("ep02", failed["continuity_markdown"])
                patch = failed["continuity_patch"]
                self.assertEqual(patch, failed["continuity_report"]["continuity_patch"])
                self.assertEqual(len(patch["edits"]), 1)
                preview = call("continuity_patch", continuity_bible=str(Path(tmp) / example.name))
                self.assertEqual(preview["continuity_patch"], patch)
                self.assertNotIn("patched_bible", preview)
                fixed = call("continuity_patch", continuity_bible=str(Path(tmp) / example.name), patch=patch)
                self.assertEqual(fixed["patched_bible"], json.loads(example.read_text()))
                self.assertTrue(fixed["continuity_report"]["ok"])
                patch["edits"][0]["after"] = ["other injury"]
                self.assertFalse(call("continuity_patch", continuity_bible=str(Path(tmp) / example.name), patch=patch)["ok"])
                self.assertEqual(json.loads((Path(tmp) / example.name).read_text()), broken)
                model = call("validate_plan", model_shots=str(example.with_name("model-shots.json")))
                self.assertEqual(len(model["model_report"]["prompts"]), 14)
                self.assertEqual(model["model_report"]["prompts"][12]["license_tier"], "open-weights-community")
                self.assertEqual(model["model_report"]["prompts"][13]["license_tier"], "open-weights-community")
                self.assertEqual(len(list(Path(tmp).iterdir())), 1)  # readOnlyHint is accurate
                output = Path(tmp) / "shot-manifest.json"
                response = call("render_roughcut", timeline="examples/quick-try/edit-timeline.csv",
                                continuity_bible=str(example), episode_id="ep01", revision="r2",
                                project_id="episode-test", output_manifest=str(output))
                self.assertTrue(response["ok"], response)
                table = json.loads(Path(response["artifacts"]["dialogues"]).read_text())
                self.assertEqual(table, json.loads(output.read_text())["dialogues"])
                self.assertEqual((table["projectId"], table["revision"]), ("episode-test", "r2"))
                self.assertEqual(table["cues"][0]["dialogueId"], "ep01.promise")
                self.assertEqual(len(table["cues"][0]["segments"]), 2)
                bad = call("render_roughcut", timeline="examples/quick-try/edit-timeline.csv",
                           continuity_bible=str(example), episode_id="missing", output_manifest=str(output))
                self.assertFalse(bad["ok"])
                self.assertEqual(bad["artifacts"], {})

                # 8. build_animatic_preview over both NDJSON and Content-Length
                anim_html = Path(tmp) / "animatic.html"
                anim = call(
                    "build_animatic_preview",
                    manifest=str(output),
                    dialogues=response["artifacts"]["dialogues"],
                    continuity_bible=str(example),
                    episode_id="ep01",
                    output_html=str(anim_html),
                    lang="zh",
                )
                self.assertTrue(anim["ok"])
                self.assertTrue(anim_html.is_file())
                body = anim_html.read_text(encoding="utf-8")
                self.assertNotIn("http://", body)
                self.assertNotIn("https://", body)
                self.assertEqual(anim["diagnostics"]["continuity"]["status"], "verified")

                # 9. optimize_episode_budget over both NDJSON and Content-Length
                bundle_dir = Path(tmp) / "budget-bundle"
                budget = call(
                    "optimize_episode_budget",
                    input_path="examples/live-action-90s/shot-plan.csv",
                    strategy="balanced",
                    output_bundle_dir=str(bundle_dir),
                )
                self.assertTrue(budget["ok"])
                self.assertEqual(budget["budget_plan"]["schema"], "dramake.budget-plan.v1")
                self.assertIn("NOT live provider API pricing", budget["budget_plan"]["pricing_disclaimer"])
                self.assertTrue((bundle_dir / "clipforge-manifest.json").is_file())
                self.assertTrue((bundle_dir / "muxgate-jobs.json").is_file())
                self.assertTrue((bundle_dir / "nodereel-pipeline.json").is_file())
                mg_jobs = json.loads((bundle_dir / "muxgate-jobs.json").read_text(encoding="utf-8"))["jobs"]
                self.assertIn("meta/muse-video-2", {j["provider_model"] for j in mg_jobs})
                self.assertTrue(all(j.get("license_tier") for j in mg_jobs))

                safe_bundle = Path(tmp) / "budget-safe-bundle"
                safe_budget = call(
                    "optimize_episode_budget",
                    input_path="examples/live-action-90s/shot-plan.csv",
                    strategy="economy",
                    commercial_safe_only=True,
                    output_bundle_dir=str(safe_bundle),
                )
                self.assertTrue(safe_budget["ok"])
                self.assertTrue(safe_budget["budget_plan"]["commercial_safe_only"])
                self.assertTrue(
                    set(safe_budget["budget_plan"]["summary"]["license_tiers_used"]).issubset(
                        {"commercial-api", "open-weights-apache2"}
                    )
                )

    def test_content_length_framing_and_error_handling(self):
        with McpClient(framing="content-length") as client:
            init = client.request(
                "initialize",
                {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "cl-test", "version": "1"}},
            )
            self.assertEqual(init["result"]["protocolVersion"], "2024-11-05")
            ping = client.request("ping")
            self.assertEqual(ping["result"], {})

            bad_tool = client.request("tools/call", {"name": "does_not_exist", "arguments": {}})
            self.assertIn("error", bad_tool)
            self.assertEqual(bad_tool["error"]["code"], -32602)

            bad_args = client.request("tools/call", {"name": "validate_plan", "arguments": {}})
            self.assertTrue(bad_args["result"]["isError"])


if __name__ == "__main__":
    unittest.main()
