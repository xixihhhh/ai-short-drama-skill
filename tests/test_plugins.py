"""Validate all multi-ecosystem plugin manifests, brand assets, and community health files."""
from __future__ import annotations

import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]

EXPECTED_SKILLS = {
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


def skill_version() -> str:
    text = (ROOT / "skills/dramake/SKILL.md").read_text(encoding="utf-8")
    match = re.search(r"(?m)^\s*version:\s*(.+?)\s*$", text)
    assert match, "skills/dramake/SKILL.md missing version"
    return match.group(1).strip()


def load_json(rel_path: str) -> dict:
    path = ROOT / rel_path
    assert path.is_file(), f"missing manifest: {rel_path}"
    return json.loads(path.read_text(encoding="utf-8"))


class PluginManifestTests(unittest.TestCase):
    def setUp(self) -> None:
        self.version = skill_version()

    def _assert_exists(self, rel_path: str) -> None:
        cleaned = rel_path[2:] if rel_path.startswith("./") else rel_path
        self.assertTrue((ROOT / cleaned).exists(), f"referenced path does not exist: {rel_path}")

    def test_root_plugin_json(self):
        data = load_json("plugin.json")
        self.assertEqual(data["$schema"], "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json")
        self.assertEqual(data["name"], "dramake")
        self.assertEqual(data["version"], self.version)
        self._assert_exists(data["icon"])
        listed = {Path(p).name for p in data["skills"]}
        self.assertEqual(listed, EXPECTED_SKILLS)
        for rel in data["skills"]:
            self._assert_exists(f"{rel}/SKILL.md")
        openai_ext = data.get("extensions", {}).get("com.openai", {})
        self.assertTrue(openai_ext.get("interface", {}).get("displayName"))
        self._assert_exists(openai_ext["interface"]["composerIcon"])
        self._assert_exists(openai_ext["interface"]["logo"])
        mcp_cfg = data.get("mcpServers", {}).get("dramake", {})
        self.assertEqual(mcp_cfg.get("command"), "python3")
        self.assertEqual(mcp_cfg.get("args"), ["mcp/dramake_mcp.py"])
        self._assert_exists(mcp_cfg["args"][0])

    def test_claude_plugin_and_marketplace(self):
        plugin = load_json(".claude-plugin/plugin.json")
        self.assertEqual(plugin["name"], "dramake")
        self.assertEqual(plugin["version"], self.version)
        self.assertEqual(plugin.get("icon"), "./.claude-plugin/icon.png")
        self._assert_exists(plugin["icon"])
        self.assertEqual({Path(p).name for p in plugin["skills"]}, EXPECTED_SKILLS)
        for rel in plugin["skills"]:
            self._assert_exists(f"{rel}/SKILL.md")
        mcp_cfg = plugin.get("mcpServers", {}).get("dramake", {})
        self.assertEqual(mcp_cfg.get("command"), "python3")
        self.assertEqual(mcp_cfg.get("args"), ["mcp/dramake_mcp.py"])
        self._assert_exists(mcp_cfg["args"][0])

        market = load_json(".claude-plugin/marketplace.json")
        self.assertEqual(market["plugins"][0]["version"], self.version)
        source_dir = market["plugins"][0]["source"]
        for s in market["plugins"][0]["skills"]:
            self._assert_exists(f"{source_dir}/{s.lstrip('./')}/SKILL.md")

    def test_codex_marketplace_and_plugin(self):
        market = load_json(".agents/plugins/marketplace.json")
        entry = market["plugins"][0]
        self.assertEqual(entry["name"], "dramake")
        self.assertEqual(entry["version"], self.version)
        self.assertEqual(entry["source"], {"source": "local", "path": "./"})
        self.assertIn("installation", entry.get("policy", {}))
        self.assertIn("authentication", entry.get("policy", {}))
        self._assert_exists(entry["icon"])

        codex = load_json(".codex-plugin/plugin.json")
        self.assertEqual(codex["name"], "dramake")
        self.assertEqual(codex["version"], self.version)
        self.assertEqual(codex.get("icon"), "./.claude-plugin/icon.png")
        self._assert_exists(codex["icon"])
        self._assert_exists(codex["skills"])
        iface = codex["interface"]
        self.assertEqual(iface["displayName"], "Dramake")
        self._assert_exists(iface["composerIcon"])
        self._assert_exists(iface["logo"])

    def test_cursor_plugin_and_marketplace(self):
        plugin = load_json(".cursor-plugin/plugin.json")
        self.assertEqual(plugin["name"], "dramake")
        self.assertEqual(plugin["version"], self.version)
        self._assert_exists(plugin["icon"])
        self.assertEqual({Path(p).name for p in plugin["skills"]}, EXPECTED_SKILLS)
        for rel in plugin["skills"]:
            self._assert_exists(f"{rel}/SKILL.md")

        market = load_json(".cursor-plugin/marketplace.json")
        entry = market["plugins"][0]
        self.assertEqual(entry["version"], self.version)
        self._assert_exists(entry["icon"])
        self.assertEqual({s.lstrip("./") for s in entry["skills"]}, EXPECTED_SKILLS)

    def test_skills_sh_and_clawhub_and_openai_yaml(self):
        skills_sh = load_json("skills.sh.json")
        self.assertIn("skills.sh", skills_sh.get("$schema", ""))
        grouped = {s for g in skills_sh.get("groupings", []) for s in g.get("skills", [])}
        self.assertEqual(grouped, EXPECTED_SKILLS)

        clawhub = load_json(".clawhub/manifest.json")
        self.assertEqual(clawhub["id"], "xixihhhh/dramake")
        self.assertEqual(clawhub["version"], self.version)
        self.assertIn("shot-manifest@1.0", clawhub.get("interop", {}).get("produces", []))
        claw_mcp = clawhub.get("interop", {}).get("mcp_server", {})
        self.assertEqual(claw_mcp.get("name"), "dramake-mcp")
        self.assertEqual(claw_mcp.get("command"), "python3")
        self.assertEqual(claw_mcp.get("args"), ["mcp/dramake_mcp.py"])
        self._assert_exists(claw_mcp["args"][0])
        self._assert_exists(claw_mcp["manifest"])
        self.assertEqual({s["name"] for s in clawhub["skills"]}, EXPECTED_SKILLS)
        for s in clawhub["skills"]:
            self._assert_exists(s["path"])

        openai_yaml = ROOT / "skills/dramake/agents/openai.yaml"
        self.assertTrue(openai_yaml.is_file(), "missing skills/dramake/agents/openai.yaml")
        yaml_text = openai_yaml.read_text(encoding="utf-8")
        for key in ("interface:", "display_name:", "short_description:", "default_prompt:", "policy:", "allow_implicit_invocation:"):
            self.assertIn(key, yaml_text)

    def test_install_guide_brand_pages_and_community_files(self):
        required_files = (
            "install.md",
            "SECURITY.md",
            "PRIVACY.md",
            "CODE_OF_CONDUCT.md",
            ".github/PULL_REQUEST_TEMPLATE.md",
            ".github/dependabot.yml",
            ".github/FUNDING.yml",
            ".github/AGENT_ISSUE.md",
            ".github/ISSUE_TEMPLATE/config.yml",
            ".github/ISSUE_TEMPLATE/bug-report.yml",
            ".github/ISSUE_TEMPLATE/generation-failure.yml",
            ".github/ISSUE_TEMPLATE/model-compatibility.yml",
            ".github/ISSUE_TEMPLATE/drama-template-request.yml",
            ".github/ISSUE_TEMPLATE/agent-spec-issue.yml",
            "docs/brand/icon.svg",
            "docs/brand/icon-512.png",
            "docs/assets/social-preview.png",
            "docs/index.html",
            "docs/zh.html",
            "docs/llms.txt",
            "docs/evaluation.md",
            "docs/evaluation.zh-CN.md",
            "mcp/dramake_mcp.py",
            "mcp/server.json",
            "mcp/README.md",
            "evals/check_evals.py",
            "assets/last-letter-preview.gif",
            "assets/dramake-cover.zh.webp",
            "assets/dramake-cover.en.svg",
        )
        for rel in required_files:
            path = ROOT / rel
            self.assertTrue(path.is_file(), f"missing required asset/community file: {rel}")
            self.assertGreater(path.stat().st_size, 0, f"empty file: {rel}")

        # Verify lightweight media budgets
        self.assertLess((ROOT / "assets/last-letter-preview.gif").stat().st_size, 1500 * 1024)
        self.assertLess((ROOT / "assets/dramake-cover.zh.webp").stat().st_size, 250 * 1024)
        self.assertLess((ROOT / "assets/dramake-cover.en.svg").stat().st_size, 200 * 1024)
        self.assertLess((ROOT / "docs/assets/social-preview.png").stat().st_size, 250 * 1024)

        # Verify social-preview.png og:image and twitter:image tags in GitHub Pages
        expected_og = "https://xixihhhh.github.io/ai-short-drama-skill/assets/social-preview.png"
        for html_rel in ("docs/index.html", "docs/zh.html"):
            html_text = (ROOT / html_rel).read_text(encoding="utf-8")
            self.assertIn(f'property="og:image" content="{expected_og}"', html_text, html_rel)
            self.assertIn(f'name="twitter:image" content="{expected_og}"', html_text, html_rel)
            self.assertIn("dramake-mcp", html_text, html_rel)

        # Verify PRIVACY.md has 'What Runs Where' table
        privacy = (ROOT / "PRIVACY.md").read_text(encoding="utf-8")
        self.assertIn("What Runs Where", privacy)


if __name__ == "__main__":
    unittest.main()
