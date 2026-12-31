"""Isolation tests guaranteeing every modular Dramake sub-skill works standalone."""
from __future__ import annotations

from pathlib import Path
import re
import shutil
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]

MODULAR_SUBSKILLS = (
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

MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")


class StandaloneSubskillsTests(unittest.TestCase):
    def test_each_subskill_is_self_contained_in_isolated_directory(self):
        for skill_name in MODULAR_SUBSKILLS:
            src_dir = ROOT / "skills" / skill_name
            with self.subTest(skill=skill_name), tempfile.TemporaryDirectory() as tmp:
                isolated = Path(tmp) / skill_name
                shutil.copytree(src_dir, isolated)
                skill_md = isolated / "SKILL.md"
                self.assertTrue(skill_md.is_file(), f"{skill_name}: missing SKILL.md")

                text = skill_md.read_text(encoding="utf-8")
                lines = text.splitlines()
                self.assertTrue(text.startswith(f"---\nname: {skill_name}\n"))
                self.assertLessEqual(len(lines), 200, f"{skill_name} exceeds 200 lines ({len(lines)})")

                # Must contain zero broken parent-traversal references (e.g. ../dramake/...)
                self.assertNotIn("../", text, f"{skill_name}/SKILL.md still contains '../' parent path")

                # Every markdown link must either be an absolute URL, anchor, or exist inside the isolated folder
                for raw_target in MD_LINK_RE.findall(text):
                    target = raw_target.strip().split()[0]
                    if target.startswith(("http://", "https://", "#", "mailto:")):
                        continue
                    rel_path = target.split("#", 1)[0]
                    resolved = (isolated / rel_path).resolve()
                    self.assertTrue(
                        resolved.exists() and str(resolved).startswith(str(isolated.resolve())),
                        f"{skill_name}: broken local markdown link {raw_target!r}",
                    )

                # Must give users a clear path to install the full Dramake suite when needed
                self.assertIn("npx skills add xixihhhh/ai-short-drama-skill", text)
                self.assertIn("https://github.com/xixihhhh/ai-short-drama-skill/", text)


if __name__ == "__main__":
    unittest.main()
