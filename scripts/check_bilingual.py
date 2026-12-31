#!/usr/bin/env python3
"""Verify Dramake's bilingual documentation, modular sub-skills, and version parity."""

from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

MODULAR_SKILLS = (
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


def frontmatter_value(path: Path, key: str) -> str:
    text = path.read_text(encoding="utf-8")
    match = re.search(rf"(?m)^\s*{re.escape(key)}:\s*(.+?)\s*$", text)
    return match.group(1).strip() if match else ""


def h2_count(path: Path) -> int:
    text = path.read_text(encoding="utf-8")
    in_fence = False
    count = 0
    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence and line.startswith("## "):
            count += 1
    return count


def main() -> None:
    pairs: list[tuple[Path, Path]] = [
        (ROOT / "README.md", ROOT / "README.zh-CN.md"),
        (ROOT / "CHANGELOG.md", ROOT / "CHANGELOG.en.md"),
        (ROOT / "CONTRIBUTING.md", ROOT / "CONTRIBUTING.en.md"),
        (ROOT / "benchmarks/tested-observations.md", ROOT / "benchmarks/tested-observations.en.md"),
        (ROOT / "evals/benchmark-report.md", ROOT / "evals/benchmark-report.en.md"),
        (ROOT / "docs/evaluation.md", ROOT / "docs/evaluation.zh-CN.md"),
        (ROOT / "skills/dramake/SKILL.md", ROOT / "skills/dramake/SKILL.en.md"),
    ]

    ref_files = sorted((ROOT / "skills/dramake/references").glob("*.md"))
    for path in ref_files:
        pairs.append((path, path.parent / "en" / path.name))
    for path in sorted((ROOT / "skills/dramake/assets/templates").glob("*.md")):
        pairs.append((path, path.parent / "en" / path.name))
    for path in sorted((ROOT / "examples").glob("*/README.md")):
        pairs.append((path, path.with_name("README.en.md")))
    for path in sorted((ROOT / ".github/ISSUE_TEMPLATE").glob("*.md")):
        if not path.name.endswith(".en.md"):
            pairs.append((path, path.with_name(path.stem + ".en.md")))

    errors: list[str] = []
    if len(ref_files) < 24:
        errors.append(f"expected at least 24 reference pairs, found {len(ref_files)}")

    for first, second in pairs:
        if not first.is_file():
            errors.append(f"missing doc: {first.relative_to(ROOT)}")
        if not second.is_file():
            errors.append(f"missing mirror: {second.relative_to(ROOT)}")
        if first.is_file() and first.stat().st_size == 0:
            errors.append(f"empty doc: {first.relative_to(ROOT)}")
        if second.is_file() and second.stat().st_size == 0:
            errors.append(f"empty mirror: {second.relative_to(ROOT)}")

    # Ensure README.en.md alias exists and matches English-first README.md
    readme_en = ROOT / "README.en.md"
    if not readme_en.is_file() or readme_en.stat().st_size == 0:
        errors.append("missing or empty README.en.md compatibility mirror")
    elif readme_en.read_text(encoding="utf-8") != (ROOT / "README.md").read_text(encoding="utf-8"):
        errors.append("README.en.md is out of sync with README.md")

    # Multilingual READMEs (JA / KO / ES) + 5-language switcher bar
    multilingual_readmes = (
        ROOT / "README.md",
        ROOT / "README.zh-CN.md",
        ROOT / "README.ja.md",
        ROOT / "README.ko.md",
        ROOT / "README.es.md",
    )
    switcher_tokens = (
        "[English](README.md)",
        "[简体中文](README.zh-CN.md)",
        "[日本語](README.ja.md)",
        "[한국어](README.ko.md)",
        "[Español](README.es.md)",
    )
    for rpath in multilingual_readmes:
        if not rpath.is_file() or rpath.stat().st_size == 0:
            errors.append(f"missing or empty multilingual README: {rpath.name}")
            continue
        rtext = rpath.read_text(encoding="utf-8")
        for token in switcher_tokens:
            if token not in rtext:
                errors.append(f"{rpath.name} missing language switcher entry {token}")

    # Structural H2 heading parity on key bilingual & multilingual pairs
    heading_parity_pairs = (
        (ROOT / "README.md", ROOT / "README.zh-CN.md"),
        (ROOT / "README.md", ROOT / "README.ja.md"),
        (ROOT / "README.md", ROOT / "README.ko.md"),
        (ROOT / "README.md", ROOT / "README.es.md"),
        (ROOT / "CHANGELOG.md", ROOT / "CHANGELOG.en.md"),
        (ROOT / "CONTRIBUTING.md", ROOT / "CONTRIBUTING.en.md"),
        (ROOT / "docs/evaluation.md", ROOT / "docs/evaluation.zh-CN.md"),
        (ROOT / "evals/benchmark-report.md", ROOT / "evals/benchmark-report.en.md"),
        (ROOT / "skills/dramake/references/mcp-bridges.md", ROOT / "skills/dramake/references/en/mcp-bridges.md"),
    )
    for left, right in heading_parity_pairs:
        if left.is_file() and right.is_file() and h2_count(left) != h2_count(right):
            errors.append(
                f"H2 heading count mismatch: {left.relative_to(ROOT)} ({h2_count(left)}) "
                f"!= {right.relative_to(ROOT)} ({h2_count(right)})"
            )

    zh_skill = ROOT / "skills/dramake/SKILL.md"
    en_skill = ROOT / "skills/dramake/SKILL.en.md"
    for key in ("name", "version"):
        if frontmatter_value(zh_skill, key) != frontmatter_value(en_skill, key):
            errors.append(f"SKILL frontmatter mismatch: {key}")

    for skill_path in (zh_skill, en_skill):
        line_count = len(skill_path.read_text(encoding="utf-8").splitlines())
        if line_count > 500:
            errors.append(f"{skill_path.relative_to(ROOT)} exceeds 500 lines ({line_count})")

    version = frontmatter_value(zh_skill, "version")
    citation = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    if not re.search(rf"(?m)^version:\s*{re.escape(version)}\s*$", citation):
        errors.append(f"CITATION.cff version does not match SKILL {version}")

    for readme in (*multilingual_readmes, ROOT / "README.en.md"):
        if readme.is_file() and f"Skill-v{version}" not in readme.read_text(encoding="utf-8"):
            errors.append(f"README badge version mismatch: {readme.name}")

    mcp_server_json = ROOT / "mcp/server.json"
    if mcp_server_json.is_file():
        mcp_meta = json.loads(mcp_server_json.read_text(encoding="utf-8"))
        if mcp_meta.get("version") != version:
            errors.append(f"mcp/server.json version does not match {version}")
    else:
        errors.append("missing mcp/server.json")

    # Modular sub-skill version parity
    for skill_name in MODULAR_SKILLS:
        path = ROOT / "skills" / skill_name / "SKILL.md"
        if not path.is_file():
            errors.append(f"missing modular sub-skill: {path.relative_to(ROOT)}")
            continue
        if frontmatter_value(path, "name") != skill_name:
            errors.append(f"modular skill name mismatch in {path.relative_to(ROOT)}")
        if frontmatter_value(path, "version") != version:
            errors.append(f"modular skill version mismatch in {path.relative_to(ROOT)}: expected {version}")

    # Ecosystem manifest version parity
    marketplace_path = ROOT / ".claude-plugin/marketplace.json"
    if marketplace_path.is_file():
        marketplace = json.loads(marketplace_path.read_text(encoding="utf-8"))
        plugins = marketplace.get("plugins") or []
        if not plugins or plugins[0].get("version") != version:
            errors.append(f".claude-plugin/marketplace.json version does not match {version}")
    else:
        errors.append("missing .claude-plugin/marketplace.json")

    clawhub_path = ROOT / ".clawhub/manifest.json"
    if clawhub_path.is_file():
        clawhub = json.loads(clawhub_path.read_text(encoding="utf-8"))
        if clawhub.get("version") != version:
            errors.append(f".clawhub/manifest.json version does not match {version}")
    else:
        errors.append("missing .clawhub/manifest.json")

    if errors:
        print("\n".join(errors))
        raise SystemExit(1)
    print(
        f"Dramake bilingual check passed: {len(pairs)} document pairs, "
        f"{len(MODULAR_SKILLS)} modular sub-skills, version {version}"
    )


if __name__ == "__main__":
    main()
