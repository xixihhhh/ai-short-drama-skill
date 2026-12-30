"""Optional integration check with the official Python SDK. Run from the repo root."""
import asyncio
import json
from pathlib import Path
import sys
import tempfile

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "skills/dramake/assets/examples"


async def main():
    server = StdioServerParameters(command=sys.executable, args=[str(ROOT / "mcp/dramake_mcp.py")])
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "continuity-bible.json"
        original = json.loads((ASSETS / path.name).read_text(encoding="utf-8"))
        source = json.loads((ASSETS / "continuity-conflicts.json").read_text(encoding="utf-8"))
        path.write_text(json.dumps(source), encoding="utf-8")
        async with stdio_client(server) as (reader, writer), ClientSession(reader, writer) as session:
            info = await session.initialize()
            tools = await session.list_tools()
            names = {tool.name for tool in tools.tools}
            assert {"validate_plan", "continuity_patch"} <= names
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
            assert json.loads(path.read_text(encoding="utf-8")) == source and list(Path(tmp).iterdir()) == [path]
            model = await call("validate_plan", {"model_shots": str(ASSETS / "model-shots.json")})
            assert len(model["model_report"]["prompts"]) == 5
            print("5 field edits, 0 remaining conflicts, source unchanged, tampered patch refused, 5 model prompts")


if __name__ == "__main__":
    asyncio.run(main())
