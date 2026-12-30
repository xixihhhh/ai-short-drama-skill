#!/usr/bin/env python3
"""Zero-dependency MCP stdio JSON-RPC 2.0 server for Dramake's 7 deterministic offline tools.

Requires only Python 3.9+/3.10+ stdlib (plus local FFmpeg/ffprobe for media tools).
Delegates 100% of execution directly to skills/dramake/scripts/ without duplicating logic.
Supports both standard MCP newline-delimited JSON-RPC (2024-11-05 / 2025-03-26)
and Content-Length framed stdio messages.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "skills" / "dramake" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))
from continuity_bible import check_bible, markdown

SERVER_NAME = "dramake-mcp"
SUPPORTED_PROTOCOLS = ("2025-03-26", "2024-11-05")
DEFAULT_PROTOCOL = "2024-11-05"

MANIFEST_FLAGS: tuple[tuple[str, str, str], ...] = (
    ("model_shots", "--model-shots", "model-shots.json"),
    ("continuity_bible", "--continuity-bible", "continuity-bible.json"),
    ("continuity", "--continuity", "continuity-ledger.csv"),
    ("block_manifest", "--block-manifest", "block-manifest.csv"),
    ("shot_plan", "--shot-plan", "shot-plan.csv"),
    ("voice_bible", "--voice-bible", "voice-bible.csv"),
    ("audio_continuity", "--audio-continuity", "audio-continuity.csv"),
    ("cost", "--cost", "cost-plan.csv"),
    ("coverage", "--coverage", "coverage-plan.csv"),
    ("spend", "--spend", "spend-ledger.csv"),
    ("jobs", "--jobs", "generation-jobs.csv"),
    ("spatial", "--spatial", "spatial-plan.csv"),
    ("story_memory", "--story-memory", "story-memory.csv"),
    ("candidates", "--candidates", "candidate-scorecard.csv"),
    ("timeline", "--timeline", "edit-timeline.csv"),
)


def _read_server_version() -> str:
    skill_md = REPO_ROOT / "skills" / "dramake" / "SKILL.md"
    if skill_md.is_file():
        match = re.search(r"(?m)^\s*version:\s*(.+?)\s*$", skill_md.read_text(encoding="utf-8"))
        if match:
            return match.group(1).strip()
    return "1.4.0"


SERVER_VERSION = _read_server_version()


TOOLS: list[dict[str, Any]] = [
    {
        "name": "init_project",
        "description": (
            "Scaffold a Dramake short-drama project skeleton with scope-matched templates "
            "(script, pack, or full), separate deliverables/ and qa/ directories, and optionally "
            "strip QA/self-check tables from a Markdown shooting script."
        ),
        "annotations": {
            "readOnlyHint": False,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_dir": {
                    "type": "string",
                    "description": "Target directory to scaffold (optional if clean_script is provided).",
                },
                "scope": {
                    "type": "string",
                    "enum": ["script", "pack", "full"],
                    "default": "pack",
                    "description": "Template bundle depth: script, pack, or full (18 templates).",
                },
                "format": {
                    "type": "string",
                    "enum": ["standalone-90s", "serialized", "anthology", "live-action-90s"],
                    "default": "standalone-90s",
                    "description": "Target drama format preset.",
                },
                "lang": {
                    "type": "string",
                    "enum": ["en", "zh"],
                    "default": "en",
                    "description": "Template language (en or zh).",
                },
                "title": {
                    "type": "string",
                    "description": "Optional project title (defaults to target_dir basename).",
                },
                "clean_deliverable": {
                    "type": "boolean",
                    "default": True,
                    "description": "Isolate client-facing deliverables/ from internal qa/ checklists.",
                },
                "clean_script": {
                    "type": "object",
                    "description": "Optional pair of Markdown paths to strip QA tables and gate tags.",
                    "properties": {
                        "input_path": {"type": "string"},
                        "output_path": {"type": "string"},
                    },
                    "required": ["input_path", "output_path"],
                    "additionalProperties": False,
                },
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "validate_plan",
        "description": (
            "Validate Dramake's 13 production CSV manifests (continuity, blocks, shots, voice bible, "
            "audio continuity, cost, coverage, spend, jobs, spatial, story memory, candidate scorecard, "
            "edit timeline), optional local delivery checks and multi-episode continuity. "
            "Return model-specific storyboard prompts and boundary checks, plus a continuity_patch "
            "for wardrobe, injuries, props, speakers and timing."
        ),
        "annotations": {
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_dir": {
                    "type": "string",
                    "description": "Optional directory to auto-discover standard Dramake CSV manifests.",
                },
                "continuity_bible": {"type": "string", "description": "Multi-episode continuity-bible.json path."},
                "model_shots": {"type": "string", "description": "Local dramake.model-shots.v1 JSON path."},
                "continuity": {"type": "string", "description": "Path to continuity-ledger.csv."},
                "block_manifest": {"type": "string", "description": "Path to block-manifest.csv."},
                "shot_plan": {"type": "string", "description": "Path to shot-plan.csv."},
                "voice_bible": {"type": "string", "description": "Path to voice-bible.csv."},
                "audio_continuity": {"type": "string", "description": "Path to audio-continuity.csv."},
                "cost": {"type": "string", "description": "Path to cost-plan.csv."},
                "coverage": {"type": "string", "description": "Path to coverage-plan.csv."},
                "spend": {"type": "string", "description": "Path to spend-ledger.csv."},
                "jobs": {"type": "string", "description": "Path to generation-jobs.csv."},
                "spatial": {"type": "string", "description": "Path to spatial-plan.csv."},
                "story_memory": {"type": "string", "description": "Path to story-memory.csv."},
                "candidates": {"type": "string", "description": "Path to candidate-scorecard.csv."},
                "timeline": {"type": "string", "description": "Path to edit-timeline.csv."},
                "delivery": {
                    "type": "boolean",
                    "default": False,
                    "description": "Enable --delivery verification (requires timeline, jobs, candidates).",
                },
                "media_root": {
                    "type": "string",
                    "description": "Optional base directory for relative media paths (requires delivery=true).",
                },
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "continuity_patch",
        "description": (
            "Preview exact per-shot edits. Pass the returned patch unchanged to apply in memory and "
            "recheck the episode bible. Returns patched_bible only after a clean check. Never writes files."
        ),
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": False},
        "inputSchema": {
            "type": "object",
            "properties": {
                "continuity_bible": {"type": "string", "description": "Local continuity-bible.json path."},
                "patch": {"type": "object", "description": "Reviewed dramake.continuity-patch.v1 object."},
            },
            "required": ["continuity_bible"],
            "additionalProperties": False,
        },
    },
    {
        "name": "estimate_cost",
        "description": (
            "Compute offline best, expected, and capped request counts and spend from a Dramake "
            "cost-plan.csv before authorizing any paid generation calls."
        ),
        "annotations": {
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
        "inputSchema": {
            "type": "object",
            "properties": {
                "csv_path": {
                    "type": "string",
                    "description": "Path to cost-plan.csv.",
                },
            },
            "required": ["csv_path"],
            "additionalProperties": False,
        },
    },
    {
        "name": "render_roughcut",
        "description": (
            "Assemble edit-timeline.csv locally with FFmpeg into a rough-cut MP4, zero-CDN phone-frame "
            "storyboard.html review page (with 9:16 safe zones and Agent revision prompt), CMX 3600 "
            "edit.edl, Jianying/CapCut draft, shot-manifest.json and dialogues.v1.json for RevCut and CutBridge."
        ),
        "annotations": {
            "readOnlyHint": False,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
        "inputSchema": {
            "type": "object",
            "properties": {
                "timeline": {
                    "type": "string",
                    "description": "Path to edit-timeline.csv.",
                },
                "out_dir": {
                    "type": "string",
                    "description": "Full bundle directory for MP4, HTML, EDL, Jianying, shot-manifest.json and dialogues.v1.json.",
                },
                "shot_plan": {"type": "string", "description": "Optional path to shot-plan.csv."},
                "srt": {"type": "string", "description": "Optional path to UTF-8 .srt subtitle file."},
                "dialogue_map": {"type": "string", "description": "CSV mapping SRT index to dialogue_id, speaker_id and semantic_revision."},
                "continuity_bible": {"type": "string", "description": "Timed episode script in continuity-bible.json. Requires episode_id."},
                "episode_id": {"type": "string", "description": "Select one episode from continuity_bible."},
                "project_id": {"type": "string", "description": "Stable project ID shared across revisions."},
                "revision": {"type": "string", "default": "r1", "description": "Edit revision label."},
                "media_root": {"type": "string", "description": "Optional base directory for relative source_uri paths."},
                "fps": {"type": "number", "default": 24.0, "description": "Timeline frame rate (default 24)."},
                "title": {"type": "string", "description": "Optional sequence title."},
                "aspect_ratio": {"type": "string", "description": "Optional aspect ratio override (e.g. 9:16, 16:9)."},
                "output_mp4": {"type": "string", "description": "Optional explicit MP4 output path."},
                "output_html": {"type": "string", "description": "Optional explicit storyboard.html output path."},
                "output_edl": {"type": "string", "description": "Optional explicit CMX 3600 EDL output path."},
                "output_jianying": {"type": "string", "description": "Optional explicit Jianying draft directory."},
                "output_manifest": {"type": "string", "description": "Optional explicit shot-manifest.json path."},
                "output_dialogues": {"type": "string", "description": "Optional dialogues.v1.json path. Defaults beside the manifest."},
                "burn_timecode": {"type": "boolean", "default": False, "description": "Burn timecode overlay into MP4."},
                "burn_srt": {"type": "string", "description": "Optional SRT file to burn into MP4."},
            },
            "required": ["timeline"],
            "additionalProperties": False,
        },
    },
    {
        "name": "check_export",
        "description": (
            "Run offline pre-release technical QA on an exported video: display orientation "
            "(rotation + SAR), required audio streams, UTF-8 SRT cue bounds, and optional "
            "PySceneDetect hard-cut parity against edit-timeline.csv."
        ),
        "annotations": {
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
        "inputSchema": {
            "type": "object",
            "properties": {
                "video": {"type": "string", "description": "Path to exported MP4/video file."},
                "layout": {
                    "type": "string",
                    "enum": ["portrait", "landscape", "square"],
                    "description": "Expected display orientation.",
                },
                "require_audio": {
                    "type": "boolean",
                    "default": False,
                    "description": "Fail if the video has no audio track.",
                },
                "srt": {"type": "string", "description": "Optional UTF-8 .srt subtitle file."},
                "scene_list": {"type": "string", "description": "Optional PySceneDetect CSV (use with edit_timeline)."},
                "edit_timeline": {"type": "string", "description": "Optional edit-timeline.csv (use with scene_list)."},
                "cut_tolerance_ms": {
                    "type": "integer",
                    "default": 100,
                    "minimum": 0,
                    "description": "Maximum allowed cut timing difference in milliseconds (default 100).",
                },
            },
            "required": ["video"],
            "additionalProperties": False,
        },
    },
    {
        "name": "reference_frames",
        "description": (
            "Generate paged 12-frame per-cell timecoded review contact sheets through the final "
            "frame (action='sheets') or extract the exact decoded tail frame (action='tail')."
        ),
        "annotations": {
            "readOnlyHint": False,
            "destructiveHint": False,
            "idempotentHint": False,
            "openWorldHint": False,
        },
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["sheets", "tail"],
                    "default": "sheets",
                    "description": "'sheets' for paged 12-frame timecoded contact sheets + CSV, 'tail' for exact final frame.",
                },
                "source": {"type": "string", "description": "Path to source video file."},
                "output": {"type": "string", "description": "Output .jpg or .png file path (must not already exist)."},
                "interval": {
                    "type": "number",
                    "default": 2.5,
                    "description": "Sampling interval in seconds when action='sheets' (default 2.5).",
                },
            },
            "required": ["source", "output"],
            "additionalProperties": False,
        },
    },
]

TOOL_NAMES = {tool["name"] for tool in TOOLS}


def _check_clean_str(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip() or "\x00" in value:
        raise ValueError(f"invalid string parameter: {field}")
    return value.strip()


def _resolve_input_path(raw: str) -> Path:
    path = Path(raw)
    if path.is_absolute():
        return path
    cwd_candidate = Path.cwd() / path
    if cwd_candidate.exists():
        return cwd_candidate.resolve()
    repo_candidate = REPO_ROOT / path
    if repo_candidate.exists():
        return repo_candidate.resolve()
    return cwd_candidate.resolve()


def _resolve_output_path(raw: str) -> Path:
    path = Path(raw)
    if path.is_absolute():
        return path
    return (Path.cwd() / path).resolve()


def _run_script(script_name: str, argv: list[str]) -> subprocess.CompletedProcess[str]:
    script_path = SCRIPTS_DIR / script_name
    if not script_path.is_file():
        raise FileNotFoundError(f"Dramake script not found: {script_path}")
    return subprocess.run(
        [sys.executable, str(script_path), *argv],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )


def _handle_init_project(args: dict[str, Any]) -> tuple[bool, dict[str, Any]]:
    argv: list[str] = []
    target_path: Path | None = None
    if "target_dir" in args and args["target_dir"] is not None:
        target_path = _resolve_output_path(_check_clean_str(args["target_dir"], "target_dir"))
        argv.append(str(target_path))

    if "scope" in args and args["scope"] is not None:
        argv.extend(["--scope", _check_clean_str(args["scope"], "scope")])
    if "format" in args and args["format"] is not None:
        argv.extend(["--format", _check_clean_str(args["format"], "format")])
    if "lang" in args and args["lang"] is not None:
        argv.extend(["--lang", _check_clean_str(args["lang"], "lang")])
    if "title" in args and args["title"] is not None:
        argv.extend(["--title", _check_clean_str(args["title"], "title")])
    if "clean_deliverable" in args and args["clean_deliverable"] is not None:
        if not isinstance(args["clean_deliverable"], bool):
            raise ValueError("clean_deliverable must be a boolean")
        argv.append("--clean-deliverable" if args["clean_deliverable"] else "--no-clean-deliverable")

    cleaned_out: Path | None = None
    if "clean_script" in args and args["clean_script"] is not None:
        cs = args["clean_script"]
        if not isinstance(cs, dict):
            raise ValueError("clean_script must be an object with input_path and output_path")
        in_p = _resolve_input_path(_check_clean_str(cs.get("input_path"), "clean_script.input_path"))
        cleaned_out = _resolve_output_path(_check_clean_str(cs.get("output_path"), "clean_script.output_path"))
        argv.extend(["--clean-script", str(in_p), str(cleaned_out)])

    if target_path is None and cleaned_out is None:
        raise ValueError("provide target_dir or clean_script")

    proc = _run_script("init_project.py", argv)
    created_files: list[str] = []
    if proc.returncode == 0 and target_path is not None and target_path.is_dir():
        created_files = sorted(
            p.relative_to(target_path).as_posix()
            for p in target_path.rglob("*")
            if p.is_file()
        )
    payload: dict[str, Any] = {
        "ok": proc.returncode == 0,
        "exit_code": proc.returncode,
        "stdout": proc.stdout.strip(),
        "stderr": proc.stderr.strip(),
        "target_dir": str(target_path) if target_path else None,
        "created_files": created_files,
    }
    if cleaned_out is not None:
        payload["cleaned_script"] = str(cleaned_out)
    return proc.returncode == 0, payload


def _discover_manifests(project_dir: Path) -> dict[str, Path]:
    found: dict[str, Path] = {}
    search_dirs = [
        project_dir,
        project_dir / "bible",
        project_dir / "episodes" / "ep01",
        project_dir / "manifests",
        project_dir / "qa",
    ]
    for param, _flag, filename in MANIFEST_FLAGS:
        for directory in search_dirs:
            candidate = directory / filename
            if candidate.is_file():
                found[param] = candidate.resolve()
                break
    return found


def _handle_validate_plan(args: dict[str, Any]) -> tuple[bool, dict[str, Any]]:
    resolved: dict[str, Path] = {}
    if "project_dir" in args and args["project_dir"] is not None:
        proj_dir = _resolve_input_path(_check_clean_str(args["project_dir"], "project_dir"))
        if not proj_dir.is_dir():
            raise ValueError(f"project_dir does not exist or is not a directory: {proj_dir}")
        resolved.update(_discover_manifests(proj_dir))

    for param, _flag, _filename in MANIFEST_FLAGS:
        if param in args and args[param] is not None:
            resolved[param] = _resolve_input_path(_check_clean_str(args[param], param))

    if not resolved:
        raise ValueError("provide at least one manifest path or a project_dir containing Dramake CSV manifests")

    argv: list[str] = []
    for param, flag, _filename in MANIFEST_FLAGS:
        if param in resolved:
            argv.extend([flag, str(resolved[param])])

    delivery = bool(args.get("delivery", False))
    if delivery:
        argv.append("--delivery")
    if "media_root" in args and args["media_root"] is not None:
        argv.extend(["--media-root", str(_resolve_input_path(_check_clean_str(args["media_root"], "media_root")))])

    structured = "continuity_bible" in resolved or "model_shots" in resolved
    if structured:
        argv.extend(["--report-json", "-"])
    proc = _run_script("validate_plan.py", argv)
    error_lines = [line for line in (proc.stdout + "\n" + proc.stderr).splitlines() if line.strip()] if proc.returncode != 0 else []
    payload: dict[str, Any] = {
        "ok": proc.returncode == 0,
        "exit_code": proc.returncode,
        "delivery": delivery,
        "validated_files": {k: str(v) for k, v in resolved.items()},
        "stdout": proc.stdout.strip(),
        "stderr": proc.stderr.strip(),
        "errors": error_lines,
    }
    if structured and proc.stdout.strip():
        report = json.loads(proc.stdout)
        if "continuity_bible" in resolved:
            payload["continuity_report"] = report
            payload["continuity_markdown"] = markdown(report)
            payload["continuity_patch"] = report["continuity_patch"]
        if "model_shots" in resolved:
            payload["model_report"] = report.get("model_report", report)
        payload["stdout"] = "Plan validation passed" if report["ok"] else "Plan conflicts found"
        payload["errors"] = [issue["message"] for issue in report["issues"]]
    return proc.returncode == 0, payload


def _handle_continuity_patch(args: dict[str, Any]) -> tuple[bool, dict[str, Any]]:
    source = _resolve_input_path(_check_clean_str(args.get("continuity_bible"), "continuity_bible"))
    if args.keys() - {"continuity_bible", "patch"} or ("patch" in args and not isinstance(args["patch"], dict)):
        raise ValueError("Use continuity_bible with an optional reviewed patch object.")
    bible, report = check_bible(source, args.get("patch"))
    patch = report["continuity_patch"]
    ok = not patch["unresolved"]
    payload = {"ok": ok, "continuity_report": report, "continuity_patch": patch}
    if "patch" in args:
        payload["patched_bible"] = bible
    return ok, payload


def _handle_estimate_cost(args: dict[str, Any]) -> tuple[bool, dict[str, Any]]:
    csv_path = _resolve_input_path(_check_clean_str(args.get("csv_path"), "csv_path"))
    proc = _run_script("estimate_cost.py", [str(csv_path)])
    lines = [line.strip() for line in proc.stdout.splitlines() if line.strip()]
    total_line = next((line for line in reversed(lines) if line.startswith("TOTAL")), None)
    route_lines = [line for line in lines if not line.startswith("TOTAL")]
    payload: dict[str, Any] = {
        "ok": proc.returncode == 0,
        "exit_code": proc.returncode,
        "csv_path": str(csv_path),
        "routes": route_lines,
        "total": total_line,
        "stdout": proc.stdout.strip(),
        "stderr": proc.stderr.strip(),
    }
    return proc.returncode == 0, payload


def _handle_render_roughcut(args: dict[str, Any]) -> tuple[bool, dict[str, Any]]:
    timeline_path = _resolve_input_path(_check_clean_str(args.get("timeline"), "timeline"))
    argv: list[str] = ["--timeline", str(timeline_path)]

    out_dir: Path | None = None
    if "out_dir" in args and args["out_dir"] is not None:
        out_dir = _resolve_output_path(_check_clean_str(args["out_dir"], "out_dir"))
        argv.extend(["--out-dir", str(out_dir)])

    for key, flag in (("shot_plan", "--shot-plan"), ("srt", "--srt"), ("media_root", "--media-root"),
                      ("burn_srt", "--burn-srt"), ("continuity_bible", "--continuity-bible"),
                      ("dialogue_map", "--dialogue-map")):
        if key in args and args[key] is not None:
            argv.extend([flag, str(_resolve_input_path(_check_clean_str(args[key], key)))])

    explicit_outputs: dict[str, Path] = {}
    for key, flag in (
        ("output_mp4", "--output-mp4"),
        ("output_html", "--output-html"),
        ("output_edl", "--output-edl"),
        ("output_jianying", "--output-jianying"),
        ("output_manifest", "--output-manifest"),
        ("output_dialogues", "--output-dialogues"),
    ):
        if key in args and args[key] is not None:
            resolved_out = _resolve_output_path(_check_clean_str(args[key], key))
            explicit_outputs[key] = resolved_out
            argv.extend([flag, str(resolved_out)])

    if out_dir is None and not explicit_outputs:
        raise ValueError("specify out_dir or at least one output_* path")

    if "fps" in args and args["fps"] is not None:
        if not isinstance(args["fps"], (int, float)) or isinstance(args["fps"], bool):
            raise ValueError("fps must be a positive number")
        argv.extend(["--fps", str(args["fps"])])
    if "title" in args and args["title"] is not None:
        argv.extend(["--title", _check_clean_str(args["title"], "title")])
    for key in ("project_id", "episode_id", "revision"):
        if args.get(key) is not None:
            argv.append("--" + key.replace("_", "-") + "=" + _check_clean_str(args[key], key))
    if "aspect_ratio" in args and args["aspect_ratio"] is not None:
        argv.extend(["--aspect-ratio", _check_clean_str(args["aspect_ratio"], "aspect_ratio")])
    if args.get("burn_timecode"):
        argv.append("--burn-timecode")

    proc = _run_script("render_roughcut.py", argv)
    artifacts: dict[str, str] = {}
    if proc.returncode == 0:
        if out_dir is not None:
            for override, name, path in (
                ("output_mp4", "roughcut_mp4", out_dir / "roughcut.mp4"),
                ("output_html", "storyboard_html", out_dir / "storyboard.html"),
                ("output_edl", "edit_edl", out_dir / "edit.edl"),
                ("output_jianying", "jianying_draft", out_dir / "jianying" / "draft_content.json"),
                ("output_manifest", "shot_manifest", out_dir / "shot-manifest.json"),
            ):
                if override not in explicit_outputs and path.exists():
                    artifacts[name] = str(path)
        for key, path in explicit_outputs.items():
            if path.exists():
                artifacts[key] = str(path)
        manifest = explicit_outputs.get("output_manifest") or (out_dir / "shot-manifest.json" if out_dir else None)
        sidecar = explicit_outputs.get("output_dialogues") or (manifest.with_name("dialogues.v1.json") if manifest else None)
        if sidecar and sidecar.is_file():
            artifacts["dialogues"] = str(sidecar)

    payload: dict[str, Any] = {
        "ok": proc.returncode == 0,
        "exit_code": proc.returncode,
        "out_dir": str(out_dir) if out_dir else None,
        "artifacts": artifacts,
        "stdout": proc.stdout.strip(),
        "stderr": proc.stderr.strip(),
    }
    return proc.returncode == 0, payload


def _handle_check_export(args: dict[str, Any]) -> tuple[bool, dict[str, Any]]:
    video_path = _resolve_input_path(_check_clean_str(args.get("video"), "video"))
    argv: list[str] = [str(video_path)]
    if "layout" in args and args["layout"] is not None:
        argv.extend(["--layout", _check_clean_str(args["layout"], "layout")])
    if args.get("require_audio"):
        argv.append("--require-audio")
    for key, flag in (("srt", "--srt"), ("scene_list", "--scene-list"), ("edit_timeline", "--edit-timeline")):
        if key in args and args[key] is not None:
            argv.extend([flag, str(_resolve_input_path(_check_clean_str(args[key], key)))])
    if "cut_tolerance_ms" in args and args["cut_tolerance_ms"] is not None:
        if not isinstance(args["cut_tolerance_ms"], int) or isinstance(args["cut_tolerance_ms"], bool):
            raise ValueError("cut_tolerance_ms must be an integer")
        argv.extend(["--cut-tolerance-ms", str(args["cut_tolerance_ms"])])

    proc = _run_script("check_export.py", argv)
    payload: dict[str, Any] = {
        "ok": proc.returncode == 0,
        "exit_code": proc.returncode,
        "video": str(video_path),
        "report": proc.stdout.strip(),
        "stderr": proc.stderr.strip(),
    }
    return proc.returncode == 0, payload


def _handle_reference_frames(args: dict[str, Any]) -> tuple[bool, dict[str, Any]]:
    action = _check_clean_str(args.get("action", "sheets"), "action")
    if action not in {"sheets", "tail"}:
        raise ValueError("action must be 'sheets' or 'tail'")
    source = _resolve_input_path(_check_clean_str(args.get("source"), "source"))
    output = _resolve_output_path(_check_clean_str(args.get("output"), "output"))
    output.parent.mkdir(parents=True, exist_ok=True)

    argv: list[str] = [action]
    if action == "sheets" and "interval" in args and args["interval"] is not None:
        if not isinstance(args["interval"], (int, float)) or isinstance(args["interval"], bool):
            raise ValueError("interval must be a positive number")
        argv.extend(["--interval", str(args["interval"])])
    argv.extend([str(source), str(output)])

    proc = _run_script("reference_frames.py", argv)
    manifest_csv = output.with_suffix(".csv")
    payload: dict[str, Any] = {
        "ok": proc.returncode == 0,
        "exit_code": proc.returncode,
        "action": action,
        "source": str(source),
        "output": str(output),
        "manifest_csv": str(manifest_csv) if (action == "sheets" and manifest_csv.is_file()) else None,
        "stdout": proc.stdout.strip(),
        "stderr": proc.stderr.strip(),
    }
    return proc.returncode == 0, payload


HANDLERS = {
    "init_project": _handle_init_project,
    "validate_plan": _handle_validate_plan,
    "continuity_patch": _handle_continuity_patch,
    "estimate_cost": _handle_estimate_cost,
    "render_roughcut": _handle_render_roughcut,
    "check_export": _handle_check_export,
    "reference_frames": _handle_reference_frames,
}


class StdioTransport:
    """Reads and writes MCP JSON-RPC 2.0 messages supporting NDJSON and Content-Length framing."""

    def __init__(self, inp: Any = None, out: Any = None) -> None:
        self.inp = inp or sys.stdin.buffer
        self.out = out or sys.stdout.buffer
        self.framing = "ndjson"

    def read_message(self) -> dict[str, Any] | None:
        while True:
            raw_line = self.inp.readline()
            if not raw_line:
                return None
            stripped = raw_line.strip()
            if not stripped:
                continue

            lower = stripped.lower()
            if lower.startswith(b"content-length:"):
                self.framing = "content-length"
                content_length = int(stripped.split(b":", 1)[1].strip())
                while True:
                    hdr = self.inp.readline()
                    if not hdr or hdr in (b"\r\n", b"\n"):
                        break
                body = self.inp.read(content_length)
                if not body:
                    return None
                return json.loads(body.decode("utf-8"))

            self.framing = "ndjson"
            return json.loads(stripped.decode("utf-8"))

    def write_message(self, message: dict[str, Any]) -> None:
        encoded = json.dumps(message, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        if self.framing == "content-length":
            header = f"Content-Length: {len(encoded)}\r\n\r\n".encode("ascii")
            self.out.write(header)
            self.out.write(encoded)
        else:
            self.out.write(encoded + b"\n")
        self.out.flush()


def _jsonrpc_error(msg_id: Any, code: int, message: str, data: Any = None) -> dict[str, Any]:
    err: dict[str, Any] = {"code": code, "message": message}
    if data is not None:
        err["data"] = data
    return {"jsonrpc": "2.0", "id": msg_id, "error": err}


def _jsonrpc_result(msg_id: Any, result: dict[str, Any]) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": msg_id, "result": result}


def handle_request(msg: dict[str, Any]) -> dict[str, Any] | None:
    if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0":
        return _jsonrpc_error(msg.get("id") if isinstance(msg, dict) else None, -32600, "Invalid JSON-RPC 2.0 request")

    method = msg.get("method")
    msg_id = msg.get("id")
    is_notification = "id" not in msg
    params = msg.get("params") if isinstance(msg.get("params"), dict) else {}

    if not isinstance(method, str):
        if is_notification:
            return None
        return _jsonrpc_error(msg_id, -32600, "Missing method")

    if method == "initialize":
        requested = params.get("protocolVersion")
        negotiated = requested if requested in SUPPORTED_PROTOCOLS else DEFAULT_PROTOCOL
        return _jsonrpc_result(
            msg_id,
            {
                "protocolVersion": negotiated,
                "capabilities": {
                    "tools": {"listChanged": False},
                },
                "serverInfo": {
                    "name": SERVER_NAME,
                    "version": SERVER_VERSION,
                },
                "instructions": (
                    "Dramake offline deterministic production MCP server (zero cloud API keys). "
                    "Use init_project, validate_plan, continuity_patch, estimate_cost, render_roughcut, check_export, "
                    "and reference_frames to scaffold, verify, rough-cut, and QA AI short dramas."
                ),
            },
        )

    if method in ("notifications/initialized", "notifications/cancelled", "initialized"):
        return None if is_notification else _jsonrpc_result(msg_id, {})

    if method == "ping":
        return None if is_notification else _jsonrpc_result(msg_id, {})

    if method == "tools/list":
        return _jsonrpc_result(msg_id, {"tools": TOOLS})

    if method == "resources/list":
        return _jsonrpc_result(msg_id, {"resources": []})

    if method == "prompts/list":
        return _jsonrpc_result(msg_id, {"prompts": []})

    if method == "tools/call":
        tool_name = params.get("name")
        arguments = params.get("arguments")
        if arguments is None:
            arguments = {}
        if not isinstance(tool_name, str) or tool_name not in HANDLERS:
            return _jsonrpc_error(msg_id, -32602, f"Unknown tool: {tool_name!r}")
        if not isinstance(arguments, dict):
            return _jsonrpc_error(msg_id, -32602, "Tool arguments must be a JSON object")

        try:
            ok, payload = HANDLERS[tool_name](arguments)
        except (ValueError, FileNotFoundError, OSError) as exc:
            payload = {"ok": False, "error": str(exc)}
            ok = False

        return _jsonrpc_result(
            msg_id,
            {
                "content": [
                    {
                        "type": "text",
                        "text": json.dumps(payload, ensure_ascii=False, indent=2),
                    }
                ],
                "isError": not ok,
            },
        )

    if is_notification:
        return None
    return _jsonrpc_error(msg_id, -32601, f"Method not found: {method}")


def serve_stdio() -> int:
    transport = StdioTransport()
    while True:
        try:
            msg = transport.read_message()
        except json.JSONDecodeError as exc:
            transport.write_message(_jsonrpc_error(None, -32700, f"Parse error: {exc}"))
            continue
        except (OSError, ValueError) as exc:
            sys.stderr.write(f"[dramake-mcp] transport error: {exc}\n")
            sys.stderr.flush()
            return 1

        if msg is None:
            return 0

        response = handle_request(msg)
        if response is not None:
            transport.write_message(response)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Dramake zero-dependency MCP stdio server")
    parser.add_argument("--version", action="store_true", help="Print server name and version and exit")
    args = parser.parse_args(argv)
    if args.version:
        print(f"{SERVER_NAME} {SERVER_VERSION}")
        return 0
    return serve_stdio()


if __name__ == "__main__":
    raise SystemExit(main())
