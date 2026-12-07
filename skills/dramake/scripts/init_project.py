#!/usr/bin/env python3
"""Scaffold a Dramake short-drama project and strip QA tables for clean deliverables."""
from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path
import re
import shutil
import sys

SKILL_ROOT = Path(__file__).resolve().parents[1]
TEMPLATES_ROOT = SKILL_ROOT / "assets" / "templates"

VALID_SCOPES = ("script", "pack", "full")
VALID_FORMATS = ("standalone-90s", "serialized", "anthology", "live-action-90s")
VALID_LANGS = ("zh", "en")

LOCALIZED_MD_TEMPLATES = {
    "production-brief.md",
    "character-bible.md",
    "prop-bible.md",
    "qa-report.md",
}

SCOPE_TEMPLATES: dict[str, tuple[str, ...]] = {
    "script": (
        "production-brief.md",
        "character-bible.md",
        "shot-plan.csv",
    ),
    "pack": (
        "production-brief.md",
        "character-bible.md",
        "shot-plan.csv",
        "block-manifest.csv",
        "continuity-ledger.csv",
        "voice-bible.csv",
        "audio-continuity.csv",
        "cost-plan.csv",
        "model-card.yaml",
    ),
    "full": (
        "production-brief.md",
        "character-bible.md",
        "prop-bible.md",
        "qa-report.md",
        "model-card.yaml",
        "audio-continuity.csv",
        "block-manifest.csv",
        "candidate-scorecard.csv",
        "continuity-ledger.csv",
        "cost-plan.csv",
        "coverage-plan.csv",
        "edit-timeline.csv",
        "generation-jobs.csv",
        "shot-plan.csv",
        "spatial-plan.csv",
        "spend-ledger.csv",
        "story-memory.csv",
        "voice-bible.csv",
    ),
}

FORMAT_DEFAULTS: dict[str, dict[str, object]] = {
    "standalone-90s": {"aspect_ratio": "9:16", "target_duration_s": 90, "fps": 24, "episodes": 1},
    "serialized": {"aspect_ratio": "9:16", "target_duration_s": 90, "fps": 24, "episodes": 10},
    "anthology": {"aspect_ratio": "9:16", "target_duration_s": 120, "fps": 24, "episodes": 6},
    "live-action-90s": {"aspect_ratio": "16:9", "target_duration_s": 90, "fps": 24, "episodes": 1},
}

QA_HEADING_RE = re.compile(
    r"(?:"
    r"\b(?:qa|self[- ]?check|gate(?:s|\s+check|\s+report)?|checklist|"
    r"quality\s+(?:check|assurance|gate)|validation|audit|"
    r"continuity\s+(?:check|ledger|audit)|review\s+notes?|scorecard|rubric)\b"
    r"|自检|质检|门禁|验收|检查表|自查|连续性检查|质量审核|评审表|打分表"
    r")",
    re.IGNORECASE,
)

QA_TABLE_HEADER_RE = re.compile(
    r"(?:"
    r"\b(?:qa|gate|self[- ]?check|pass\s*/\s*fail|checker|check\s*item|"
    r"must[-_ ]?hit|p0|p1|scorecard|verdict|audit|continuity\s*check)\b"
    r"|自检|质检|门禁|是否通过|检查项|验收|核对|评审|打分"
    r")",
    re.IGNORECASE,
)

TABLE_SEP_RE = re.compile(r"^\s*\|?(?:\s*:?-{2,}:?\s*\|)+\s*:?-{2,}:?\s*\|?\s*$")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
QA_BLOCKQUOTE_RE = re.compile(
    r"^\s*>\s*(?:\*\*)?(?:QA|Self[- ]?Check|Gate|Check|Audit|自检|质检|门禁|验收)(?:\*\*)?\s*[:：]",
    re.IGNORECASE,
)
QA_HTML_COMMENT_RE = re.compile(
    r"<!--\s*(?:QA|GATE|SELF[- ]?CHECK|CHECK|P[0-2]|自检|门禁).*?-->",
    re.IGNORECASE | re.DOTALL,
)
QA_TASK_LINE_RE = re.compile(
    r"^\s*[-*]\s+\[[ xX]\]\s+.*(?:"
    r"\b(?:qa|gate|check|verify|must[-_ ]?hit|p0|continuity|pass)\b"
    r"|自检|质检|门禁|核对|验收|检查|通过"
    r")",
    re.IGNORECASE,
)
INLINE_QA_TAG_RE = re.compile(
    r"(?:"
    r"\[(?:QA|GATE|CHECK|MUST[-_ ]?HIT|P[0-2]|G\d+)(?:[-_ :]?[A-Za-z0-9.]+)?\]"
    r"|\((?:QA|Gate|Check)\s*[:=][^)]*\)"
    r"|【(?:自检|质检|门禁|验收|核对|P[0-2])[^】]*】"
    r")",
    re.IGNORECASE,
)
LEADING_QA_PREFIX_RE = re.compile(
    r"^(?:QA|GATE|G)-?\d+(?:\.\d+)*\s*[:\-–—]\s*",
    re.IGNORECASE,
)


def _yaml_quote(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def _is_pipe_row(line: str) -> bool:
    stripped = line.strip()
    return stripped.startswith("|") and stripped.count("|") >= 2


def strip_qa_tables(markdown_text: str) -> str:
    """Strip QA/self-check sections, QA markdown tables, and internal gate numbering.

    Preserves story scenes, dialogue, camera/visual prompts, and normal tables so the
    resulting markdown is clean and directly usable for production / video models.
    """
    text = QA_HTML_COMMENT_RE.sub("", markdown_text.replace("\r\n", "\n").replace("\r", "\n"))
    lines = text.split("\n")
    output: list[str] = []

    in_fence = False
    fence_marker = ""
    skip_heading_level: int | None = None
    i = 0
    total = len(lines)

    while i < total:
        line = lines[i]
        stripped = line.strip()

        # Track fenced code blocks verbatim unless inside a skipped QA section.
        fence_match = re.match(r"^(`{3,}|~{3,})", stripped)
        if fence_match:
            marker = fence_match.group(1)[0]
            if not in_fence:
                in_fence = True
                fence_marker = marker
            elif marker == fence_marker:
                in_fence = False
                fence_marker = ""
            if skip_heading_level is None:
                output.append(line.rstrip())
            i += 1
            continue

        if in_fence:
            if skip_heading_level is None:
                output.append(line.rstrip())
            i += 1
            continue

        # Handle headings and QA section skipping.
        heading_match = HEADING_RE.match(line)
        if heading_match:
            hashes, raw_title = heading_match.groups()
            level = len(hashes)
            if skip_heading_level is not None and level <= skip_heading_level:
                skip_heading_level = None
            if skip_heading_level is not None:
                i += 1
                continue
            cleaned_title = INLINE_QA_TAG_RE.sub("", raw_title).strip()
            cleaned_title = LEADING_QA_PREFIX_RE.sub("", cleaned_title).strip()
            cleaned_title = re.sub(r"\s{2,}", " ", cleaned_title)
            if QA_HEADING_RE.search(cleaned_title):
                skip_heading_level = level
                i += 1
                continue
            output.append(f"{hashes} {cleaned_title}" if cleaned_title else hashes)
            i += 1
            continue

        if skip_heading_level is not None:
            i += 1
            continue

        # Detect and strip standalone QA / self-check Markdown tables.
        if i + 1 < total and _is_pipe_row(line) and TABLE_SEP_RE.match(lines[i + 1]):
            if QA_TABLE_HEADER_RE.search(line):
                i += 2
                while i < total and _is_pipe_row(lines[i]):
                    i += 1
                continue

        # Strip QA callout blockquotes.
        if QA_BLOCKQUOTE_RE.match(line):
            i += 1
            while i < total and lines[i].lstrip().startswith(">"):
                i += 1
            continue

        # Strip QA checklist items.
        if QA_TASK_LINE_RE.match(line):
            i += 1
            continue

        # Clean inline QA/gate tags and internal QA prefixes on regular lines.
        cleaned = INLINE_QA_TAG_RE.sub("", line)
        leading_ws = cleaned[: len(cleaned) - len(cleaned.lstrip())]
        body = cleaned.lstrip()
        body = LEADING_QA_PREFIX_RE.sub("", body)
        body = re.sub(r"[ \t]{2,}", " ", body).rstrip()
        if cleaned != line and not body:
            # Line consisted exclusively of QA tags.
            i += 1
            continue
        output.append(f"{leading_ws}{body}" if body else "")
        i += 1

    # Collapse 3+ consecutive blank lines down to 2 (one empty line between blocks).
    normalized = "\n".join(output)
    normalized = re.sub(r"\n{3,}", "\n\n", normalized).strip()
    return f"{normalized}\n" if normalized else ""


def _destination_relpath(filename: str, clean_deliverable: bool) -> Path:
    if filename in {"production-brief.md", "character-bible.md", "prop-bible.md", "voice-bible.csv"}:
        return Path("bible") / filename
    if filename in {"cost-plan.csv", "spend-ledger.csv", "model-card.yaml"}:
        return Path("manifests") / filename
    if filename in {"continuity-ledger.csv", "candidate-scorecard.csv", "qa-report.md"}:
        if clean_deliverable:
            return Path("qa") / filename
        if filename == "qa-report.md":
            return Path("manifests") / filename
        return Path("episodes") / "ep01" / filename
    return Path("episodes") / "ep01" / filename


def _template_source(filename: str, lang: str) -> Path:
    if lang == "en" and filename in LOCALIZED_MD_TEMPLATES:
        candidate = TEMPLATES_ROOT / "en" / filename
        if candidate.is_file():
            return candidate
    source = TEMPLATES_ROOT / filename
    if not source.is_file():
        raise FileNotFoundError(f"missing template: {source}")
    return source


def _render_project_yaml(
    *,
    title: str,
    fmt: str,
    scope: str,
    lang: str,
    clean_deliverable: bool,
    installed_files: list[str],
) -> str:
    defaults = FORMAT_DEFAULTS[fmt]
    lines = [
        'schema_version: "1.0"',
        f"title: {_yaml_quote(title)}",
        f"format: {fmt}",
        f"scope: {scope}",
        f"lang: {lang}",
        f"clean_deliverable: {'true' if clean_deliverable else 'false'}",
        f"aspect_ratio: {_yaml_quote(str(defaults['aspect_ratio']))}",
        f"fps: {defaults['fps']}",
        f"target_duration_s: {defaults['target_duration_s']}",
        f"created_at: {date.today().isoformat()}",
        "paths:",
        "  bible: bible",
        "  episodes: episodes",
        "  manifests: manifests",
    ]
    if clean_deliverable:
        lines.extend([
            "  deliverables: deliverables",
            "  qa: qa",
        ])
    lines.append("templates:")
    for rel in sorted(installed_files):
        lines.append(f"  - {rel}")
    return "\n".join(lines) + "\n"


def _write_clean_deliverable_starters(target: Path, title: str, fmt: str, lang: str) -> list[str]:
    deliverables_dir = target / "deliverables"
    qa_dir = target / "qa"
    deliverables_dir.mkdir(parents=True, exist_ok=True)
    qa_dir.mkdir(parents=True, exist_ok=True)

    created: list[str] = []
    if lang == "zh":
        script_content = (
            f"# {title}\n\n"
            f"- 形态：{fmt}\n"
            "- 用途：纯净生产剧本（不含自检表、门禁编号或内部评审备注）\n\n"
            "## 第1场：\n\n"
            "【画面】\n\n"
            "【对白 / 声音】\n"
        )
        prompts_content = (
            f"# {title} — 模型提示词交付包\n\n"
            "## Shot 01\n\n"
            "```\n"
            "在此填写可直接粘贴给视频/图像模型的纯净提示词。\n"
            "```\n"
        )
        checklist_content = (
            f"# {title} — QA 与门禁检查清单\n\n"
            "本目录存放所有内部质量校验、连续性账本与门禁报告；不要混入 `deliverables/`。\n\n"
            "- [ ] 角色身份与服装锚点核对完成\n"
            "- [ ] 镜头节奏与时长满足目标形态\n"
            "- [ ] 交付前使用 `init_project.py --clean-script` 清理所有自检表与内部编号\n"
        )
    else:
        script_content = (
            f"# {title}\n\n"
            f"- Format: {fmt}\n"
            "- Purpose: Clean production script (free of QA numbering and self-check tables)\n\n"
            "## Scene 1:\n\n"
            "[Visual]\n\n"
            "[Dialogue / Sound]\n"
        )
        prompts_content = (
            f"# {title} — Clean Model Prompt Pack\n\n"
            "## Shot 01\n\n"
            "```\n"
            "Write direct, copy-paste-ready video/image model prompts here.\n"
            "```\n"
        )
        checklist_content = (
            f"# {title} — QA & Gate Checklist\n\n"
            "Keep all validation checklists, continuity ledgers, and gate reports here; "
            "do not mix them into `deliverables/`.\n\n"
            "- [ ] Verify character identity and wardrobe anchors\n"
            "- [ ] Verify shot pacing and runtime against target format\n"
            "- [ ] Strip QA tables before delivery with `init_project.py --clean-script`\n"
        )

    for rel, content in (
        ("deliverables/script.md", script_content),
        ("deliverables/prompts.md", prompts_content),
        ("qa/gate-checklist.md", checklist_content),
    ):
        dest = target / rel
        if not dest.exists():
            dest.write_text(content, encoding="utf-8")
        created.append(rel)
    return created


def scaffold_project(
    target_dir: Path,
    *,
    scope: str = "pack",
    fmt: str = "standalone-90s",
    lang: str = "en",
    title: str | None = None,
    clean_deliverable: bool = True,
) -> dict[str, object]:
    if scope not in VALID_SCOPES:
        raise ValueError(f"unsupported scope {scope!r}; expected one of {VALID_SCOPES}")
    if fmt not in VALID_FORMATS:
        raise ValueError(f"unsupported format {fmt!r}; expected one of {VALID_FORMATS}")
    if lang not in VALID_LANGS:
        raise ValueError(f"unsupported lang {lang!r}; expected one of {VALID_LANGS}")

    target = Path(target_dir).resolve()
    project_title = (title or target.name or "Untitled Drama").strip()

    for subdir in ("bible", "episodes/ep01", "manifests"):
        (target / subdir).mkdir(parents=True, exist_ok=True)

    installed_templates: list[str] = []
    for filename in SCOPE_TEMPLATES[scope]:
        src = _template_source(filename, lang)
        rel = _destination_relpath(filename, clean_deliverable)
        dst = target / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        installed_templates.append(rel.as_posix())

    extra_files: list[str] = []
    if clean_deliverable:
        extra_files = _write_clean_deliverable_starters(target, project_title, fmt, lang)

    project_yaml = target / "project.yaml"
    project_yaml.write_text(
        _render_project_yaml(
            title=project_title,
            fmt=fmt,
            scope=scope,
            lang=lang,
            clean_deliverable=clean_deliverable,
            installed_files=installed_templates,
        ),
        encoding="utf-8",
    )

    return {
        "target_dir": str(target),
        "title": project_title,
        "scope": scope,
        "format": fmt,
        "lang": lang,
        "clean_deliverable": clean_deliverable,
        "project_yaml": str(project_yaml),
        "templates": installed_templates,
        "extras": extra_files,
    }


def clean_script_file(input_path: Path, output_path: Path) -> Path:
    src = Path(input_path)
    dst = Path(output_path)
    raw = src.read_text(encoding="utf-8")
    cleaned = strip_qa_tables(raw)
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(cleaned, encoding="utf-8")
    return dst


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target_dir", nargs="?", type=Path, help="directory to initialize")
    parser.add_argument("--scope", choices=VALID_SCOPES, default="pack", help="template bundle scope")
    parser.add_argument("--format", dest="fmt", choices=VALID_FORMATS, default="standalone-90s", help="drama format")
    parser.add_argument("--lang", choices=VALID_LANGS, default="en", help="template language (zh or en)")
    parser.add_argument("--title", help="optional project title (defaults to directory name)")
    parser.add_argument(
        "--clean-deliverable",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="create separate deliverables/ and qa/ directories (default: enabled)",
    )
    parser.add_argument(
        "--clean-script",
        nargs=2,
        metavar=("IN_MD", "OUT_MD"),
        help="strip QA/self-check tables and internal numbering from IN_MD into OUT_MD",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.clean_script:
        in_path, out_path = Path(args.clean_script[0]), Path(args.clean_script[1])
        clean_script_file(in_path, out_path)
        print(f"Cleaned script written to {out_path}")
        if not args.target_dir:
            return 0

    if not args.target_dir:
        parser.error("target_dir is required unless --clean-script is used")

    result = scaffold_project(
        args.target_dir,
        scope=args.scope,
        fmt=args.fmt,
        lang=args.lang,
        title=args.title,
        clean_deliverable=args.clean_deliverable,
    )
    print(
        f"Initialized Dramake project '{result['title']}' at {result['target_dir']} "
        f"(scope={result['scope']}, format={result['format']}, lang={result['lang']}, "
        f"templates={len(result['templates'])}, clean_deliverable={result['clean_deliverable']})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
