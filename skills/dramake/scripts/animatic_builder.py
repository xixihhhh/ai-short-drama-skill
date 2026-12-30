#!/usr/bin/env python3
"""Build a zero-CDN, single-file interactive HTML5 animatic beatboard from Dramake manifests."""
from __future__ import annotations

import argparse
from collections import defaultdict
import html
import json
import math
from pathlib import Path
import re
import statistics
import sys
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from continuity_bible import check_bible, load_json

SHOT_SIZES: tuple[tuple[str, str, str, int, tuple[str, ...]], ...] = (
    ("ECU", "Extreme Close-Up", "大特写", 100, ("extreme close", "ecu", "大特写", "微距", "瞳孔", "指尖特写")),
    ("INS", "Insert", "插镜", 90, ("insert", "prop close", "插镜", "道具特写", "火漆", "钥匙特写", "seal")),
    ("CU", "Close-Up", "特写", 85, ("close-up", "close up", "closeup", "cu", "特写", "面部", "眼神")),
    ("OTS", "Over-the-Shoulder", "过肩", 50, ("over-the-shoulder", "over shoulder", "ots", "过肩")),
    ("POV", "POV", "主观", 35, ("pov", "first-person", "主观")),
    ("MCU", "Medium Close-Up", "中近景", 50, ("medium close", "mcu", "中近景", "近景", "胸景")),
    ("MLS", "Medium Long", "中全景", 35, ("medium long", "mls", "中全景", "七分身")),
    ("EWS", "Extreme Wide", "大远景", 24, ("extreme wide", "establishing", "ews", "大远景", "航拍", "空镜")),
    ("WS", "Wide Shot", "全景", 24, ("wide shot", "wide", "ws", "全景", "远景", "站台", "rooftop", "platform")),
    ("MS", "Medium Shot", "中景", 35, ("medium shot", "medium", "ms", "中景", "双人", "two-shot")),
)

CAMERA_MOVES: tuple[tuple[str, str, str, tuple[str, ...]], ...] = (
    ("whip", "Whip Pan", "甩镜", ("whip", "swish", "甩镜", "急甩", "急摇")),
    ("push", "Push-In", "推镜", ("push in", "push-in", "dolly in", "zoom in", "推镜", "推进", "推近", "缓推", "前推")),
    ("pull", "Pull-Out", "拉镜", ("pull back", "pull-out", "dolly back", "dolly out", "zoom out", "拉镜", "拉远", "后拉", "缓拉")),
    ("track", "Track / Follow", "跟镜", ("track", "follow", "steadicam", "handheld follow", "跟镜", "跟拍", "跟随")),
    ("dolly", "Dolly / Truck", "移镜", ("dolly", "truck", "lateral", "crane", "pedestal", "移镜", "横移", "升降", "平行移动")),
    ("pan", "Pan / Tilt", "摇镜", ("pan", "tilt", "arc", "orbit", "摇镜", "横摇", "俯仰", "环绕", "上摇", "下摇")),
    ("static", "Static", "固定", ("static", "locked", "lock-off", "tripod", "固定", "定镜")),
)

HOOK_KEYWORDS = (
    "hook", "crash", "slam", "blood", "key", "seal", "gun", "knife", "scream", "stop",
    "secret", "shock", "reveal", "urgent", "run", "glass", "shatter", "warning", "dawn",
    "悬念", "冲突", "反转", "火漆", "钥匙", "碎", "血", "惊", "撞", "危机", "质问", "秘密", "突然",
)

CLIFFHANGER_KEYWORDS = (
    "?", "？", "...", "…", "!", "！", "cliffhanger", "reveal", "twist", "secret", "promise",
    "key", "seal", "dawn", "wait", "who", "why", "unopened", "empty", "vanish", "shadow", "lock",
    "悬念", "反转", "真相", "未完", "卡点", "钥匙", "火漆", "定格", "推近", "眼神", "突然", "门开", "消失", "保证",
)

CAST_PALETTE = (
    "#6366f1", "#ec4899", "#14b8a6", "#f59e0b", "#38bdf8", "#a855f7", "#22c55e", "#f97316",
)


def _norm_text(*parts: Any) -> str:
    return " ".join(str(p).strip() for p in parts if p is not None and str(p).strip())


def _safe_float(value: Any, default: float = 0.0) -> float:
    try:
        num = float(value)
    except (TypeError, ValueError):
        return default
    return num if math.isfinite(num) else default


def _infer_shot_size(shot: dict[str, Any], index: int, total: int) -> tuple[str, str, str, int]:
    explicit = str(shot.get("shot_size") or "").strip().upper()
    focal_explicit = shot.get("focal_length_mm") or shot.get("focal_mm")
    for code, en, zh, mm, _ in SHOT_SIZES:
        if explicit == code:
            return code, en, zh, int(_safe_float(focal_explicit, mm)) if focal_explicit else mm

    blob = _norm_text(shot.get("title"), shot.get("prompt"), shot.get("camera"), shot.get("hook")).lower()
    for code, en, zh, mm, tokens in SHOT_SIZES:
        for token in tokens:
            if len(token) <= 3 and token.isascii():
                if re.search(rf"\b{re.escape(token)}\b", blob):
                    return code, en, zh, int(_safe_float(focal_explicit, mm)) if focal_explicit else mm
            elif token in blob:
                return code, en, zh, int(_safe_float(focal_explicit, mm)) if focal_explicit else mm

    mm_match = re.search(r"\b(1[68]|2[48]|35|50|85|100|135)\s*mm\b", blob)
    matched_mm = int(mm_match.group(1)) if mm_match else None
    if matched_mm:
        if matched_mm <= 24:
            return "WS", "Wide Shot", "全景", matched_mm
        if matched_mm <= 35:
            return "MS", "Medium Shot", "中景", matched_mm
        if matched_mm <= 50:
            return "MCU", "Medium Close-Up", "中近景", matched_mm
        if matched_mm <= 85:
            return "CU", "Close-Up", "特写", matched_mm
        return "ECU", "Extreme Close-Up", "大特写", matched_mm

    if index == 0:
        return "WS", "Wide Shot", "全景", int(_safe_float(focal_explicit, 24)) if focal_explicit else 24
    if index == total - 1:
        return "CU", "Close-Up", "特写", int(_safe_float(focal_explicit, 85)) if focal_explicit else 85
    if shot.get("subtitles"):
        return "MCU", "Medium Close-Up", "中近景", int(_safe_float(focal_explicit, 50)) if focal_explicit else 50
    return "MS", "Medium Shot", "中景", int(_safe_float(focal_explicit, 35)) if focal_explicit else 35


def _infer_camera_move(shot: dict[str, Any], index: int, total: int) -> tuple[str, str, str]:
    explicit = str(shot.get("camera_move") or "").strip().lower()
    for code, en, zh, _ in CAMERA_MOVES:
        if explicit == code:
            return code, en, zh
    blob = _norm_text(shot.get("camera"), shot.get("prompt"), shot.get("title")).lower()
    for code, en, zh, tokens in CAMERA_MOVES:
        if any(token in blob for token in tokens):
            return code, en, zh
    if index == 0:
        return "push", "Push-In", "推镜"
    if index == total - 1:
        return "push", "Push-In", "推镜"
    return "static", "Static", "固定"


def _load_dialogues(
    manifest: dict[str, Any],
    manifest_path: Path | None,
    dialogues_path: Path | None,
) -> list[dict[str, Any]]:
    raw_table: dict[str, Any] | None = None
    if dialogues_path is not None:
        raw_table = load_json(dialogues_path)
    elif isinstance(manifest.get("dialogues"), dict) and manifest["dialogues"].get("cues"):
        raw_table = manifest["dialogues"]
    elif manifest_path is not None and manifest_path.with_name("dialogues.v1.json").is_file():
        raw_table = load_json(manifest_path.with_name("dialogues.v1.json"))

    cues: list[dict[str, Any]] = []
    if isinstance(raw_table, dict) and isinstance(raw_table.get("cues"), list):
        for idx, cue in enumerate(raw_table["cues"], 1):
            if not isinstance(cue, dict):
                continue
            if "startUs" in cue and "endUs" in cue:
                start_s = round(_safe_float(cue["startUs"]) / 1_000_000.0, 6)
                end_s = round(_safe_float(cue["endUs"]) / 1_000_000.0, 6)
            else:
                start_s = round(_safe_float(cue.get("start_s")), 6)
                end_s = round(_safe_float(cue.get("end_s")), 6)
            text = str(cue.get("text") or "").strip()
            if not text or end_s <= start_s:
                continue
            segments = cue.get("segments") if isinstance(cue.get("segments"), list) else []
            clip_ids = [str(seg["clipId"]) for seg in segments if isinstance(seg, dict) and seg.get("clipId")]
            cues.append({
                "index": idx,
                "dialogue_id": str(cue.get("dialogueId") or cue.get("dialogue_id") or f"line-{idx:02d}"),
                "speaker": str(cue.get("speaker") or cue.get("speaker_id") or "unknown"),
                "text": text,
                "start_s": start_s,
                "end_s": end_s,
                "clip_ids": clip_ids,
                "cross_cut": len(clip_ids) > 1,
            })
        return sorted(cues, key=lambda c: (c["start_s"], c["end_s"], c["dialogue_id"]))

    # Fallback: synthesize cues from shot.subtitles projections if standalone dialogues were omitted.
    grouped: dict[str, dict[str, Any]] = {}
    for shot in manifest.get("shots") or []:
        if not isinstance(shot, dict):
            continue
        sid = str(shot.get("id") or "")
        for sub in shot.get("subtitles") or []:
            if not isinstance(sub, dict):
                continue
            text = str(sub.get("text") or "").strip()
            start_s = _safe_float(sub.get("start_s"))
            end_s = _safe_float(sub.get("end_s"))
            if not text or end_s <= start_s:
                continue
            did = str(sub.get("dialogue_id") or f"sub-{sub.get('index', len(grouped) + 1)}")
            entry = grouped.get(did)
            if entry is None:
                grouped[did] = {
                    "index": len(grouped) + 1,
                    "dialogue_id": did,
                    "speaker": str(sub.get("speaker") or sub.get("speaker_id") or "unknown"),
                    "text": text,
                    "start_s": round(start_s, 6),
                    "end_s": round(end_s, 6),
                    "clip_ids": [sid] if sid else [],
                    "cross_cut": False,
                }
            else:
                entry["start_s"] = round(min(entry["start_s"], start_s), 6)
                entry["end_s"] = round(max(entry["end_s"], end_s), 6)
                if sid and sid not in entry["clip_ids"]:
                    entry["clip_ids"].append(sid)
                entry["cross_cut"] = len(entry["clip_ids"]) > 1
    return sorted(grouped.values(), key=lambda c: (c["start_s"], c["end_s"], c["dialogue_id"]))


def _load_continuity_context(
    bible_path: Path | None,
    episode_id: str | None,
    shot_ids: list[str],
) -> dict[str, Any]:
    if bible_path is None:
        return {
            "status": "unlinked",
            "ok": None,
            "series_id": "",
            "episode_id": "",
            "conflicts": 0,
            "issues": [],
            "shot_characters": {},
            "shot_props": {},
            "shot_changes": {},
            "speaker_to_character": {},
            "shot_issues": {},
        }

    bible, report = check_bible(bible_path)
    speaker_to_char: dict[str, str] = {}
    for cid, meta in (bible.get("characters") or {}).items():
        if isinstance(meta, dict) and meta.get("speaker_id"):
            speaker_to_char[str(meta["speaker_id"])] = str(cid)

    episodes = bible.get("episodes") if isinstance(bible.get("episodes"), list) else []
    selected_ep: dict[str, Any] | None = None
    if episode_id:
        selected_ep = next((ep for ep in episodes if isinstance(ep, dict) and ep.get("episode_id") == episode_id), None)
        if selected_ep is None:
            raise ValueError(f"Unknown episode_id {episode_id!r} in {bible_path}")
    elif episodes:
        shot_set = set(shot_ids)
        selected_ep = max(
            (ep for ep in episodes if isinstance(ep, dict)),
            key=lambda ep: sum(1 for s in ep.get("shots", []) if isinstance(s, dict) and s.get("shot_id") in shot_set),
            default=episodes[0],
        )

    ep_id = str(selected_ep.get("episode_id") or "") if isinstance(selected_ep, dict) else ""
    shot_characters: dict[str, list[str]] = defaultdict(list)
    shot_props: dict[str, list[str]] = defaultdict(list)
    shot_changes: dict[str, list[str]] = defaultdict(list)

    if isinstance(selected_ep, dict):
        for sh in selected_ep.get("shots") or []:
            if not isinstance(sh, dict) or not sh.get("shot_id"):
                continue
            sid = str(sh["shot_id"])
            for cid in (sh.get("characters") or {}).keys():
                if str(cid) not in shot_characters[sid]:
                    shot_characters[sid].append(str(cid))
            for spk in sh.get("speaker_ids") or []:
                mapped = speaker_to_char.get(str(spk), str(spk))
                if mapped not in shot_characters[sid]:
                    shot_characters[sid].append(mapped)
            for pid, pstate in (sh.get("props") or {}).items():
                summary = f"{pid}:{pstate.get('owner') or pstate.get('state') or ''}".rstrip(":")
                shot_props[sid].append(summary)
            for ch in sh.get("changes") or []:
                if isinstance(ch, dict):
                    reason = str(ch.get("reason") or f"{ch.get('id')}.{ch.get('field')}->{ch.get('to')}")
                    shot_changes[sid].append(reason)

    shot_issues: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for issue in report.get("issues") or []:
        if not isinstance(issue, dict):
            continue
        if ep_id and issue.get("episode_id") and issue.get("episode_id") != ep_id:
            continue
        if issue.get("shot_id"):
            shot_issues[str(issue["shot_id"])].append(issue)

    return {
        "status": "verified" if report.get("ok") else "conflicts",
        "ok": bool(report.get("ok")),
        "series_id": str(report.get("series_id") or ""),
        "episode_id": ep_id,
        "conflicts": int(report.get("summary", {}).get("conflicts", len(report.get("issues") or []))),
        "issues": report.get("issues") or [],
        "shot_characters": dict(shot_characters),
        "shot_props": dict(shot_props),
        "shot_changes": dict(shot_changes),
        "speaker_to_character": speaker_to_char,
        "shot_issues": dict(shot_issues),
    }


def _pacing_band(duration_s: float) -> str:
    if duration_s <= 1.8:
        return "rapid"
    if duration_s <= 3.2:
        return "tight"
    if duration_s <= 5.5:
        return "steady"
    return "hold"


def diagnose_episode(
    shots: list[dict[str, Any]],
    cues: list[dict[str, Any]],
    continuity: dict[str, Any],
) -> dict[str, Any]:
    total_s = round(max((s["timeline_out_s"] for s in shots), default=0.0), 6)
    durations = [s["duration_s"] for s in shots]
    asl_s = round(sum(durations) / len(durations), 3) if durations else 0.0
    std_s = round(statistics.pstdev(durations), 3) if len(durations) > 1 else 0.0
    cuts_per_min = round((len(shots) / total_s) * 60.0, 2) if total_s > 0 else 0.0

    # 1. Hook-3s score (0-100)
    first = shots[0] if shots else None
    first_dur = first["duration_s"] if first else 0.0
    cuts_in_3s = sum(1 for s in shots[1:] if s["timeline_in_s"] <= 3.0 + 1e-6)
    cues_in_3s = [c for c in cues if c["start_s"] < 3.0]
    hook_shots = [s for s in shots if s["timeline_in_s"] < 3.0]
    hook_text = " ".join(
        _norm_text(s.get("title"), s.get("prompt"), s.get("hook")) for s in hook_shots
    ).lower() + " " + " ".join(c["text"].lower() for c in cues_in_3s)

    hook_score = 40
    hook_signals: list[str] = []
    hook_suggestions: list[str] = []
    if first is not None:
        if first_dur <= 2.5:
            hook_score += 22
            hook_signals.append(f"crisp_opening:{first_dur:.2f}s")
        elif first_dur <= 3.2:
            hook_score += 15
            hook_signals.append(f"clean_opening:{first_dur:.2f}s")
        elif first_dur <= 4.5:
            hook_score += 6
            hook_suggestions.append("Trim the opening shot under 3.0s to accelerate the visual hook.")
        else:
            hook_score -= 10
            hook_suggestions.append(f"Opening shot is {first_dur:.1f}s; split or trim before 3.0s to avoid viewer drop-off.")

        if cuts_in_3s >= 2:
            hook_score += 18
            hook_signals.append(f"early_cuts:{cuts_in_3s}")
        elif cuts_in_3s == 1:
            hook_score += 14
            hook_signals.append("early_cut:1")
        else:
            hook_suggestions.append("Add a visual cut or beat shift within the first 3.0s.")

        has_dynamic_open = any(
            s["camera_move"] in {"push", "whip", "track", "dolly"} or s["shot_size"] in {"CU", "ECU", "INS", "POV"}
            for s in hook_shots
        )
        if has_dynamic_open:
            hook_score += 10
            hook_signals.append("dynamic_visual_open")
        else:
            hook_suggestions.append("Use a push-in, whip-pan, or close-up insert inside 0–3s for visual urgency.")

        if cues_in_3s or any(kw in hook_text for kw in HOOK_KEYWORDS) or (first.get("hook")):
            hook_score += 10
            hook_signals.append("conflict_or_dialogue_hook")
        else:
            hook_suggestions.append("Introduce an immediate prop, action conflict, or dialogue hook before 3.0s.")

    hook_score = max(0, min(100, int(round(hook_score))))
    hook_grade = "strong" if hook_score >= 75 else ("solid" if hook_score >= 55 else "weak")

    # 2. Cliffhanger check (last 20% or last 5s, plus final shot)
    final = shots[-1] if shots else None
    tail_window = max(0.0, total_s - max(5.0, total_s * 0.2))
    tail_cues = [c for c in cues if c["end_s"] >= tail_window]
    cliff_score = 0
    cliff_signals: list[str] = []
    if final is not None:
        if final["duration_s"] <= 4.5:
            cliff_score += 25
            cliff_signals.append(f"tight_button:{final['duration_s']:.2f}s")
        elif final["duration_s"] <= 6.5:
            cliff_score += 14
            cliff_signals.append(f"steady_button:{final['duration_s']:.2f}s")
        else:
            cliff_score += 5

        if final["shot_size"] in {"CU", "ECU", "INS", "POV"} or final["camera_move"] in {"push", "whip", "pull"}:
            cliff_score += 25
            cliff_signals.append(f"focused_exit:{final['shot_size']}/{final['camera_move']}")

        tail_blob = " ".join([
            _norm_text(final.get("title"), final.get("prompt"), final.get("hook")),
            *[c["text"] for c in tail_cues],
        ]).lower()
        if any(kw in tail_blob for kw in CLIFFHANGER_KEYWORDS):
            cliff_score += 35
            cliff_signals.append("suspense_or_question_cue")

        if final.get("changes") or final.get("props") or (len(shots) >= 2 and final["duration_s"] < asl_s):
            cliff_score += 15
            cliff_signals.append("state_change_or_accel_cut")

    cliff_score = max(0, min(100, int(round(cliff_score))))
    cliff_passed = cliff_score >= 55
    cliff_suggestion = (
        "Strong episode-end hook; verify the final frame holds 0.5–0.8s before cut to black."
        if cliff_passed
        else "End on a tighter close-up/insert (<= 4s) with a visual reveal, unanswered question, or sudden push-in."
    )

    # 3. Pacing curve & heatmap
    curve: list[dict[str, Any]] = []
    for idx, sh in enumerate(shots):
        band = _pacing_band(sh["duration_s"])
        curve.append({
            "index": idx,
            "shot_id": sh["id"],
            "timeline_in_s": sh["timeline_in_s"],
            "timeline_out_s": sh["timeline_out_s"],
            "duration_s": sh["duration_s"],
            "ratio_to_asl": round(sh["duration_s"] / asl_s, 2) if asl_s > 0 else 1.0,
            "band": band,
        })

    # 4. Cast share
    cast_seconds: dict[str, float] = defaultdict(float)
    cast_shots: dict[str, int] = defaultdict(int)
    cast_lines: dict[str, int] = defaultdict(int)
    cast_first: dict[str, float] = {}
    speaker_map = continuity.get("speaker_to_character") or {}
    for sh in shots:
        for ch in sh.get("characters") or []:
            cast_seconds[ch] += sh["duration_s"]
            cast_shots[ch] += 1
            cast_first[ch] = min(cast_first.get(ch, sh["timeline_in_s"]), sh["timeline_in_s"])
    for cue in cues:
        cname = speaker_map.get(cue["speaker"], cue["speaker"])
        cast_lines[cname] += 1
        if cname not in cast_seconds:
            cast_seconds[cname] += max(0.0, cue["end_s"] - cue["start_s"])
            cast_first[cname] = min(cast_first.get(cname, cue["start_s"]), cue["start_s"])

    cast_share: list[dict[str, Any]] = []
    for idx, (name, secs) in enumerate(sorted(cast_seconds.items(), key=lambda kv: (-kv[1], kv[0]))):
        pct = round((secs / total_s) * 100.0, 1) if total_s > 0 else 0.0
        cast_share.append({
            "character": name,
            "screen_s": round(secs, 3),
            "share_pct": min(100.0, pct),
            "shot_count": cast_shots.get(name, 0),
            "dialogue_lines": cast_lines.get(name, 0),
            "first_seen_s": round(cast_first.get(name, 0.0), 3),
            "color": CAST_PALETTE[idx % len(CAST_PALETTE)],
        })

    return {
        "schema": "dramake.animatic-diagnostics.v1",
        "duration_s": total_s,
        "shot_count": len(shots),
        "dialogue_count": len(cues),
        "asl_s": asl_s,
        "duration_std_s": std_s,
        "cuts_per_min": cuts_per_min,
        "hook_3s": {
            "score": hook_score,
            "grade": hook_grade,
            "first_shot_s": round(first_dur, 3),
            "cuts_in_3s": cuts_in_3s,
            "dialogue_in_3s": len(cues_in_3s),
            "signals": hook_signals,
            "suggestions": hook_suggestions,
        },
        "cliffhanger": {
            "passed": cliff_passed,
            "score": cliff_score,
            "final_shot_id": final["id"] if final else "",
            "final_shot_s": round(final["duration_s"], 3) if final else 0.0,
            "signals": cliff_signals,
            "suggestion": cliff_suggestion,
        },
        "pacing_curve": curve,
        "cast_share": cast_share,
        "continuity": {
            "status": continuity["status"],
            "ok": continuity["ok"],
            "series_id": continuity["series_id"],
            "episode_id": continuity["episode_id"],
            "conflicts": continuity["conflicts"],
            "issues": continuity["issues"],
        },
    }


def build_animatic_data(
    manifest_path: Path,
    *,
    dialogues_path: Path | None = None,
    continuity_bible_path: Path | None = None,
    episode_id: str | None = None,
    title: str | None = None,
    lang: str = "en",
) -> dict[str, Any]:
    manifest = load_json(manifest_path)
    if not isinstance(manifest, dict) or not isinstance(manifest.get("shots"), list) or not manifest["shots"]:
        raise ValueError(f"Expected a shot manifest with a nonempty shots[] list: {manifest_path}")

    raw_shots = [s for s in manifest["shots"] if isinstance(s, dict)]
    shot_ids = [str(s.get("id") or s.get("shot_id") or f"S{i:02d}") for i, s in enumerate(raw_shots, 1)]
    cues = _load_dialogues(manifest, manifest_path, dialogues_path)
    continuity = _load_continuity_context(continuity_bible_path, episode_id, shot_ids)
    speaker_map = continuity["speaker_to_character"]
    shot_meta_map = (
        manifest.get("extensions", {}).get("dramake", {}).get("shot_metadata", {})
        if isinstance(manifest.get("extensions"), dict)
        else {}
    )

    shots: list[dict[str, Any]] = []
    cursor = 0.0
    total_shots = len(raw_shots)
    for idx, raw in enumerate(raw_shots):
        sid = shot_ids[idx]
        tl_in = _safe_float(raw.get("timeline_in_s"), cursor)
        dur = _safe_float(raw.get("duration_s"), 0.0)
        tl_out = _safe_float(raw.get("timeline_out_s"), tl_in + dur if dur > 0 else tl_in + 2.5)
        if dur <= 0:
            dur = max(0.1, tl_out - tl_in)
            tl_out = tl_in + dur
        cursor = tl_out

        size_code, size_en, size_zh, focal_mm = _infer_shot_size(raw, idx, total_shots)
        move_code, move_en, move_zh = _infer_camera_move(raw, idx, total_shots)

        chars: list[str] = []
        raw_chars = raw.get("characters")
        if isinstance(raw_chars, list):
            for c in raw_chars:
                if str(c).strip() and str(c).strip() not in chars:
                    chars.append(str(c).strip())
        elif isinstance(raw_chars, dict):
            for c in raw_chars.keys():
                if str(c).strip() and str(c).strip() not in chars:
                    chars.append(str(c).strip())
        for c in continuity["shot_characters"].get(sid, []):
            if c not in chars:
                chars.append(c)

        overlapping_cues = [
            c for c in cues if c["start_s"] < tl_out - 1e-6 and c["end_s"] > tl_in + 1e-6
        ]
        for cue in overlapping_cues:
            mapped = speaker_map.get(cue["speaker"], cue["speaker"])
            if mapped and mapped != "unknown" and mapped not in chars:
                chars.append(mapped)

        meta = shot_meta_map.get(sid, {}) if isinstance(shot_meta_map, dict) else {}
        issues_here = continuity["shot_issues"].get(sid, [])
        shots.append({
            "index": idx,
            "id": sid,
            "title": str(raw.get("title") or sid),
            "prompt": str(raw.get("prompt") or ""),
            "hook": str(raw.get("hook") or ""),
            "timeline_in_s": round(tl_in, 6),
            "timeline_out_s": round(tl_out, 6),
            "duration_s": round(dur, 6),
            "shot_size": size_code,
            "shot_size_en": size_en,
            "shot_size_zh": size_zh,
            "focal_length_mm": focal_mm,
            "camera_move": move_code,
            "camera_move_en": move_en,
            "camera_move_zh": move_zh,
            "transition_in": str(raw.get("transition_in") or "cut"),
            "transition_out": str(raw.get("transition_out") or "cut"),
            "characters": chars,
            "props": continuity["shot_props"].get(sid, []),
            "changes": continuity["shot_changes"].get(sid, []),
            "qa_status": str(meta.get("qa_status") or raw.get("qa_status") or "planned"),
            "continuity_issues": [
                {"code": iss.get("code", ""), "message": iss.get("message", "")} for iss in issues_here
            ],
            "dialogue_ids": [c["dialogue_id"] for c in overlapping_cues],
        })

    diagnostics = diagnose_episode(shots, cues, continuity)
    aspect_ratio = str(manifest.get("aspect_ratio") or "9:16")
    if not re.fullmatch(r"[1-9]\d*:[1-9]\d*", aspect_ratio):
        aspect_ratio = "9:16"
    resolved_title = (title or str(manifest.get("title") or manifest.get("project_id") or "Dramake Animatic")).strip()

    return {
        "schema": "dramake.animatic.v1",
        "title": resolved_title,
        "project_id": str(manifest.get("project_id") or resolved_title),
        "aspect_ratio": aspect_ratio,
        "fps": _safe_float(manifest.get("fps"), 24.0),
        "lang": "zh" if str(lang).lower().startswith("zh") else "en",
        "duration_s": diagnostics["duration_s"],
        "shots": shots,
        "dialogues": cues,
        "diagnostics": diagnostics,
    }


def _build_pacing_svg(diagnostics: dict[str, Any]) -> str:
    curve = diagnostics["pacing_curve"]
    if not curve:
        return '<svg viewBox="0 0 600 120" class="pace-svg" aria-label="Pacing chart"></svg>'
    w, h = 640, 128
    pad_l, pad_r, pad_t, pad_b = 34, 18, 16, 26
    plot_w = w - pad_l - pad_r
    plot_h = h - pad_t - pad_b
    max_d = max([c["duration_s"] for c in curve] + [4.0])
    n = len(curve)
    band_colors = {"rapid": "#f97316", "tight": "#22c55e", "steady": "#6366f1", "hold": "#eab308"}

    points: list[str] = []
    bars: list[str] = []
    dots: list[str] = []
    for i, item in enumerate(curve):
        x = pad_l + (plot_w * i / max(1, n - 1)) if n > 1 else pad_l + plot_w / 2
        y = pad_t + plot_h * (1.0 - item["duration_s"] / max_d)
        points.append(f"{x:.1f},{y:.1f}")
        bw = max(8.0, min(36.0, plot_w / max(1, n) - 4.0))
        bx = max(pad_l, min(pad_l + plot_w - bw, x - bw / 2))
        bh = max(4.0, plot_h * (item["duration_s"] / max_d))
        by = pad_t + plot_h - bh
        col = band_colors.get(item["band"], "#6366f1")
        sid = html.escape(str(item["shot_id"]))
        bars.append(
            f'<rect class="pace-bar" data-shot-idx="{i}" x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" '
            f'height="{bh:.1f}" rx="3" fill="{col}" opacity="0.26">'
            f'<title>{sid}: {item["duration_s"]:.2f}s ({item["band"]})</title></rect>'
        )
        dots.append(
            f'<circle class="pace-dot" data-shot-idx="{i}" cx="{x:.1f}" cy="{y:.1f}" r="4.5" '
            f'fill="{col}" stroke="#0b1020" stroke-width="1.5">'
            f'<title>{sid}: {item["duration_s"]:.2f}s</title></circle>'
        )

    asl_y = pad_t + plot_h * (1.0 - min(max_d, diagnostics["asl_s"]) / max_d)
    poly = f'<polyline fill="none" stroke="#93c5fd" stroke-width="2" points="{" ".join(points)}"/>' if len(points) > 1 else ""
    return (
        f'<svg id="pace-svg" viewBox="0 0 {w} {h}" class="pace-svg" role="img" aria-label="Shot duration pacing curve">'
        f'<line x1="{pad_l}" y1="{pad_t + plot_h}" x2="{w - pad_r}" y2="{pad_t + plot_h}" stroke="#334155" stroke-width="1"/>'
        f'<line x1="{pad_l}" y1="{asl_y:.1f}" x2="{w - pad_r}" y2="{asl_y:.1f}" stroke="#64748b" stroke-dasharray="4 4" stroke-width="1"/>'
        f'<text x="{pad_l - 4}" y="{asl_y + 3:.1f}" text-anchor="end" fill="#94a3b8" font-size="9">ASL</text>'
        f'<text x="{pad_l - 4}" y="{pad_t + 7}" text-anchor="end" fill="#94a3b8" font-size="9">{max_d:.0f}s</text>'
        f'<text x="{pad_l - 4}" y="{pad_t + plot_h + 3}" text-anchor="end" fill="#94a3b8" font-size="9">0s</text>'
        f'{"".join(bars)}{poly}{"".join(dots)}'
        f'</svg>'
    )


def render_animatic_html(data: dict[str, Any]) -> str:
    """Render a deterministic, zero-CDN single-file HTML5 interactive animatic beatboard."""
    diag = data["diagnostics"]
    safe_json = (
        json.dumps(data, ensure_ascii=False, separators=(",", ":"))
        .replace("</", "<\\/")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )
    title_esc = html.escape(data["title"])
    hook = diag["hook_3s"]
    cliff = diag["cliffhanger"]
    cont = diag["continuity"]
    pace_svg = _build_pacing_svg(diag)

    cast_bars: list[str] = []
    for item in diag["cast_share"]:
        cast_bars.append(
            f'<div class="cast-row">'
            f'<span class="cast-name"><i style="background:{html.escape(item["color"])}"></i>{html.escape(item["character"])}</span>'
            f'<div class="cast-track"><div class="cast-fill" style="width:{item["share_pct"]:.1f}%;background:{html.escape(item["color"])}"></div></div>'
            f'<span class="cast-val">{item["share_pct"]:.0f}% · {item["screen_s"]:.1f}s</span>'
            f'</div>'
        )
    if not cast_bars:
        cast_bars.append('<div class="muted" data-zh="未声明角色出场">No cast tags declared</div>')

    cont_badge_cls = "ok" if cont["status"] == "verified" else ("bad" if cont["status"] == "conflicts" else "muted-b")
    cont_label_en = (
        "Verified · 0 conflicts" if cont["status"] == "verified"
        else (f"{cont['conflicts']} conflict(s)" if cont["status"] == "conflicts" else "Not linked")
    )
    cont_label_zh = (
        "已通过 · 0 穿帮" if cont["status"] == "verified"
        else (f"发现 {cont['conflicts']} 处冲突" if cont["status"] == "conflicts" else "未关联圣经")
    )

    shot_cards: list[str] = []
    for sh in data["shots"]:
        badges = "".join(
            f'<span class="char-tag">{html.escape(ch)}</span>' for ch in sh["characters"]
        )
        warn_html = (
            f'<span class="conflict-tag">! {len(sh["continuity_issues"])}</span>'
            if sh["continuity_issues"] else ""
        )
        shot_cards.append(
            f'<button type="button" class="shot-card" data-shot-idx="{sh["index"]}">'
            f'<div class="sc-top"><strong>{html.escape(sh["id"])}</strong>'
            f'<span class="sc-meta">{html.escape(sh["shot_size"])} · {sh["focal_length_mm"]}mm · {html.escape(sh["camera_move"])}</span>'
            f'<span class="sc-dur">{sh["duration_s"]:.2f}s</span></div>'
            f'<div class="sc-title">{html.escape(sh["title"])}</div>'
            f'<div class="sc-tags">{badges}{warn_html}</div>'
            f'</button>'
        )

    ar_parts = data["aspect_ratio"].split(":")
    ar_w, ar_h = (int(ar_parts[0]), int(ar_parts[1])) if len(ar_parts) == 2 else (9, 16)
    is_portrait = ar_h > ar_w
    vb_w, vb_h = (270, 480) if is_portrait else ((360, 360) if ar_w == ar_h else (480, 270))

    return f"""<!DOCTYPE html>
<html lang="{html.escape(data['lang'])}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" href="data:,">
<title>{title_esc} — Dramake Interactive Animatic Beatboard</title>
<style>
:root {{
  --bg: #0b0f1a; --panel: #121827; --panel-2: #182135; --line: rgba(255,255,255,0.1);
  --ink: #eef2ff; --muted: #94a3b8; --accent: #6366f1; --accent-2: #38bdf8;
  --ok: #22c55e; --warn: #f59e0b; --bad: #ef4444;
  --mono: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  --sans: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Noto Sans SC", sans-serif;
}}
* {{ box-sizing: border-box; }}
body {{ margin: 0; font-family: var(--sans); background: var(--bg); color: var(--ink); line-height: 1.45; }}
header.bar {{ position: sticky; top: 0; z-index: 20; display: flex; flex-wrap: wrap; gap: 10px; justify-content: space-between; align-items: center; padding: 12px 20px; background: rgba(11,15,26,0.94); border-bottom: 1px solid var(--line); }}
.brand {{ display: flex; align-items: center; gap: 10px; }}
.logo {{ width: 30px; height: 30px; border-radius: 8px; background: linear-gradient(135deg,#6366f1,#ec4899); display: grid; place-items: center; font-weight: 800; font-size: 12px; color: #fff; }}
h1 {{ margin: 0; font-size: 1rem; }}
.sub {{ font-size: 0.76rem; color: var(--muted); }}
.bar-actions {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
.pill {{ font-size: 0.76rem; padding: 4px 10px; border-radius: 999px; background: var(--panel-2); border: 1px solid var(--line); font-family: var(--mono); }}
button {{ font: inherit; cursor: pointer; border: 1px solid var(--line); background: var(--panel-2); color: var(--ink); border-radius: 8px; padding: 6px 12px; font-size: 0.82rem; font-weight: 600; }}
button:hover {{ border-color: var(--accent); }}
button.primary {{ background: var(--accent); border-color: var(--accent); color: #fff; }}
main {{ max-width: 1360px; margin: 0 auto; padding: 16px 20px 44px; display: grid; gap: 16px; }}
.diag-grid {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; }}
.diag-card {{ background: var(--panel); border: 1px solid var(--line); border-radius: 12px; padding: 12px 14px; display: grid; gap: 6px; }}
.diag-k {{ font-size: 0.72rem; text-transform: uppercase; letter-spacing: .05em; color: var(--muted); }}
.diag-v {{ font-size: 1.3rem; font-weight: 800; font-family: var(--mono); }}
.diag-v.ok {{ color: var(--ok); }} .diag-v.warn {{ color: var(--warn); }} .diag-v.bad {{ color: var(--bad); }}
.diag-note {{ font-size: 0.76rem; color: var(--muted); }}
.diag-charts {{ display: grid; grid-template-columns: minmax(0, 1.5fr) minmax(0, 1fr); gap: 12px; }}
.panel {{ background: var(--panel); border: 1px solid var(--line); border-radius: 12px; padding: 14px; }}
.panel h2 {{ margin: 0 0 10px; font-size: 0.82rem; text-transform: uppercase; letter-spacing: .05em; color: var(--muted); display: flex; justify-content: space-between; align-items: center; }}
.pace-svg {{ width: 100%; height: auto; display: block; }}
.pace-bar, .pace-dot {{ cursor: pointer; }}
.cast-list {{ display: grid; gap: 8px; }}
.cast-row {{ display: grid; grid-template-columns: minmax(76px, 110px) 1fr auto; gap: 8px; align-items: center; font-size: 0.78rem; }}
.cast-name {{ display: flex; align-items: center; gap: 6px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
.cast-name i {{ width: 8px; height: 8px; border-radius: 50%; flex: none; }}
.cast-track {{ height: 8px; border-radius: 999px; background: var(--bg); overflow: hidden; }}
.cast-fill {{ height: 100%; border-radius: 999px; }}
.cast-val {{ font-family: var(--mono); font-size: 0.72rem; color: var(--muted); }}
.stage-layout {{ display: grid; grid-template-columns: minmax(0, 1.25fr) minmax(300px, 0.95fr); gap: 16px; align-items: start; }}
.player-wrap {{ background: var(--panel); border: 1px solid var(--line); border-radius: 14px; padding: 16px; display: grid; gap: 12px; }}
.frame-box {{ position: relative; margin: 0 auto; width: 100%; max-width: {320 if is_portrait else 640}px; background: #050814; border: 1px solid rgba(255,255,255,0.16); border-radius: 14px; overflow: hidden; }}
#stage-svg {{ display: block; width: 100%; height: auto; }}
.sub-bar {{ position: absolute; left: 10px; right: 10px; bottom: 10px; text-align: center; pointer-events: none; }}
.sub-chip {{ display: inline-block; background: rgba(6,10,20,0.88); border: 1px solid rgba(255,255,255,0.18); border-radius: 8px; padding: 6px 10px; font-size: 0.84rem; max-width: 96%; }}
.sub-spk {{ color: #93c5fd; font-weight: 700; margin-right: 6px; font-size: 0.76rem; }}
.sub-id {{ color: #64748b; font-family: var(--mono); font-size: 0.68rem; margin-left: 6px; }}
.sub-bar:empty {{ display: none; }}
.transport {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; justify-content: space-between; }}
.transport-left, .transport-right {{ display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }}
.tc {{ font-family: var(--mono); font-size: 0.82rem; color: #c7d2fe; }}
.scrubber {{ width: 100%; accent-color: var(--accent); cursor: pointer; }}
.timeline-strip {{ display: flex; gap: 2px; height: 28px; border-radius: 8px; overflow: hidden; background: var(--bg); padding: 2px; border: 1px solid var(--line); }}
.tl-seg {{ border: 0; border-radius: 5px; padding: 0 4px; font-size: 0.68rem; font-family: var(--mono); color: #e2e8f0; background: rgba(99,102,241,0.34); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; min-width: 14px; }}
.tl-seg.active {{ background: var(--accent); color: #fff; outline: 1px solid #fff; }}
.tl-seg.conflict {{ background: rgba(239,68,68,0.45); }}
.shot-inspector {{ background: var(--bg); border: 1px solid var(--line); border-radius: 10px; padding: 10px 12px; font-size: 0.82rem; display: grid; gap: 6px; }}
.shot-list {{ display: grid; gap: 8px; max-height: 620px; overflow: auto; }}
.shot-card {{ text-align: left; display: grid; gap: 5px; padding: 10px 12px; background: var(--panel-2); border: 1px solid var(--line); border-radius: 10px; width: 100%; }}
.shot-card.active {{ border-color: var(--accent); box-shadow: 0 0 0 1px var(--accent); }}
.sc-top {{ display: flex; justify-content: space-between; align-items: center; gap: 6px; font-size: 0.78rem; }}
.sc-meta {{ color: #93c5fd; font-family: var(--mono); font-size: 0.72rem; }}
.sc-dur {{ font-family: var(--mono); color: var(--muted); }}
.sc-title {{ font-size: 0.84rem; font-weight: 600; color: var(--ink); }}
.sc-tags {{ display: flex; flex-wrap: wrap; gap: 5px; }}
.char-tag {{ font-size: 0.7rem; padding: 1px 7px; border-radius: 999px; background: rgba(56,189,248,0.16); color: #bae6fd; }}
.conflict-tag {{ font-size: 0.7rem; padding: 1px 7px; border-radius: 999px; background: rgba(239,68,68,0.22); color: #fecaca; }}
.muted {{ color: var(--muted); font-size: 0.78rem; }}
@media (max-width: 960px) {{ .diag-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} .diag-charts, .stage-layout {{ grid-template-columns: 1fr; }} }}
@media (max-width: 520px) {{ .diag-grid {{ grid-template-columns: 1fr; }} main {{ padding: 12px; }} }}
</style>
</head>
<body>
<header class="bar">
  <div class="brand">
    <div class="logo">DM</div>
    <div>
      <h1>{title_esc}</h1>
      <div class="sub" data-zh="Dramake 离线动态分镜故事板 · 零外链单文件">Dramake Offline Interactive Animatic Beatboard · Zero-CDN</div>
    </div>
  </div>
  <div class="bar-actions">
    <span class="pill">{html.escape(data['aspect_ratio'])}</span>
    <span class="pill">{diag['shot_count']} shots · {diag['duration_s']:.2f}s</span>
    <span class="pill">{diag['dialogue_count']} cues</span>
    <button type="button" id="lang-btn">中文 / EN</button>
  </div>
</header>
<main>
  <section class="diag-grid" aria-label="Episode pacing diagnostics">
    <article class="diag-card">
      <div class="diag-k" data-zh="前 3 秒钩子评分">Hook-3s Score</div>
      <div class="diag-v {'ok' if hook['grade']=='strong' else ('warn' if hook['grade']=='solid' else 'bad')}">{hook['score']}/100</div>
      <div class="diag-note" id="hook-note">1st shot {hook['first_shot_s']:.2f}s · {hook['cuts_in_3s']} cut(s) in 3s</div>
    </article>
    <article class="diag-card">
      <div class="diag-k" data-zh="集尾卡点悬念">Episode Cliffhanger</div>
      <div class="diag-v {'ok' if cliff['passed'] else 'warn'}" id="cliff-status">{'PASS' if cliff['passed'] else 'CHECK'} · {cliff['score']}</div>
      <div class="diag-note" id="cliff-note">{html.escape(cliff['final_shot_id'])} ({cliff['final_shot_s']:.2f}s)</div>
    </article>
    <article class="diag-card">
      <div class="diag-k" data-zh="剪辑节奏 · 平均镜长">Pacing · ASL</div>
      <div class="diag-v">{diag['asl_s']:.2f}s</div>
      <div class="diag-note">{diag['cuts_per_min']:.1f} cuts/min · σ={diag['duration_std_s']:.2f}s</div>
    </article>
    <article class="diag-card">
      <div class="diag-k" data-zh="连续性校验状态">Continuity Status</div>
      <div class="diag-v {cont_badge_cls}" id="cont-status" data-zh="{html.escape(cont_label_zh)}">{html.escape(cont_label_en)}</div>
      <div class="diag-note">{html.escape(cont['series_id'] or 'Offline storyboard')}{(' / ' + html.escape(cont['episode_id'])) if cont['episode_id'] else ''}</div>
    </article>
  </section>

  <section class="diag-charts">
    <div class="panel">
      <h2><span data-zh="镜头时长节奏折线热力图">Shot Duration Pacing Curve &amp; Heatmap</span><span class="muted" data-zh="点击节点跳镜">Click node to seek</span></h2>
      {pace_svg}
    </div>
    <div class="panel">
      <h2><span data-zh="角色出场占比">Cast Screen Share</span><span class="muted">{len(diag['cast_share'])}</span></h2>
      <div class="cast-list">{"".join(cast_bars)}</div>
    </div>
  </section>

  <section class="stage-layout">
    <div class="player-wrap">
      <div class="frame-box">
        <svg id="stage-svg" viewBox="0 0 {vb_w} {vb_h}" role="img" aria-label="Animated storyboard frame"></svg>
        <div id="sub-bar" class="sub-bar" aria-live="polite"></div>
      </div>
      <input id="scrubber" class="scrubber" type="range" min="0" max="{max(0.1, diag['duration_s']):.3f}" step="0.02" value="0" aria-label="Timeline scrubber">
      <div id="timeline-strip" class="timeline-strip" aria-label="Shot segments"></div>
      <div class="transport">
        <div class="transport-left">
          <button type="button" id="prev-btn" data-zh="◀ 上一镜">◀ Prev</button>
          <button type="button" id="play-btn" class="primary" data-zh="▶ 播放">▶ Play</button>
          <button type="button" id="next-btn" data-zh="下一镜 ▶">Next ▶</button>
          <button type="button" id="speed-btn">1.0x</button>
        </div>
        <div class="transport-right">
          <span class="tc" id="tc-readout">00:00.00 / {diag['duration_s']:.2f}s</span>
        </div>
      </div>
      <div class="shot-inspector" id="inspector"></div>
    </div>

    <aside class="panel">
      <h2><span data-zh="分镜列表">Shot List</span><span class="muted" id="shot-counter">1 / {len(data['shots'])}</span></h2>
      <div class="shot-list" id="shot-list">{"".join(shot_cards)}</div>
    </aside>
  </section>
</main>
<script type="application/json" id="animatic-data">{safe_json}</script>
<script>
(function() {{
  const DATA = JSON.parse(document.getElementById('animatic-data').textContent);
  const SHOTS = DATA.shots;
  const DIALOGUES = DATA.dialogues || [];
  const TOTAL = Math.max(0.1, DATA.duration_s || 0.1);
  const VB = {{ w: {vb_w}, h: {vb_h} }};
  let zh = DATA.lang === 'zh';
  let currentTime = 0;
  let playing = false;
  let rateIdx = 1;
  const RATES = [0.75, 1.0, 1.25, 1.5];
  let rafId = 0;
  let lastTs = 0;

  const t = (en, cn) => (zh ? cn : en);
  const stageSvg = document.getElementById('stage-svg');
  const subBar = document.getElementById('sub-bar');
  const scrubber = document.getElementById('scrubber');
  const tcReadout = document.getElementById('tc-readout');
  const playBtn = document.getElementById('play-btn');
  const speedBtn = document.getElementById('speed-btn');
  const inspector = document.getElementById('inspector');
  const shotCounter = document.getElementById('shot-counter');
  const tlStrip = document.getElementById('timeline-strip');
  const labels = [...document.querySelectorAll('[data-zh]')].map(el => [el, el.textContent]);

  function esc(s) {{
    return String(s || '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
  }}
  function fmtTime(sec) {{
    const s = Math.max(0, sec);
    const mm = String(Math.floor(s / 60)).padStart(2, '0');
    const ss = (s % 60).toFixed(2).padStart(5, '0');
    return mm + ':' + ss;
  }}
  function shotIndexAt(sec) {{
    for (let i = 0; i < SHOTS.length; i++) {{
      if (sec < SHOTS[i].timeline_out_s - 1e-4 || i === SHOTS.length - 1) return i;
    }}
    return 0;
  }}
  function renderTimelineStrip() {{
    tlStrip.innerHTML = '';
    SHOTS.forEach((sh, i) => {{
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'tl-seg' + (sh.continuity_issues && sh.continuity_issues.length ? ' conflict' : '');
      btn.style.flex = String(Math.max(0.2, sh.duration_s));
      btn.textContent = sh.id;
      btn.title = sh.id + ' (' + sh.duration_s.toFixed(2) + 's)';
      btn.dataset.shotIdx = String(i);
      btn.onclick = () => seekTo(sh.timeline_in_s);
      tlStrip.appendChild(btn);
    }});
  }}
  function moveArrowSvg(move, w, h) {{
    const cx = w / 2, cy = h / 2;
    const stroke = '#38bdf8';
    if (move === 'push') {{
      return `<g stroke="${{stroke}}" stroke-width="2.5" fill="none" stroke-linecap="round">
        <path d="M26 26 L74 74 M60 74 H74 V60"/>
        <path d="M${{w-26}} 26 L${{w-74}} 74 M${{w-60}} 74 H${{w-74}} V60"/>
        <path d="M26 ${{h-26}} L74 ${{h-74}} M60 ${{h-74}} H74 V${{h-60}}"/>
        <path d="M${{w-26}} ${{h-26}} L${{w-74}} ${{h-74}} M${{w-60}} ${{h-74}} H${{w-74}} V${{h-60}}"/>
      </g>`;
    }}
    if (move === 'pull') {{
      return `<g stroke="#f59e0b" stroke-width="2.5" fill="none" stroke-linecap="round">
        <path d="M74 74 L26 26 M40 26 H26 V40"/>
        <path d="M${{w-74}} 74 L${{w-26}} 26 M${{w-40}} 26 H${{w-26}} V40"/>
        <path d="M74 ${{h-74}} L26 ${{h-26}} M40 ${{h-26}} H26 V${{h-40}}"/>
        <path d="M${{w-74}} ${{h-74}} L${{w-26}} ${{h-26}} M${{w-40}} ${{h-26}} H${{w-26}} V${{h-40}}"/>
      </g>`;
    }}
    if (move === 'pan') {{
      return `<g stroke="#a855f7" stroke-width="2.6" fill="none" stroke-linecap="round">
        <path d="M${{w*0.22}} ${{cy}} Q${{cx}} ${{cy-24}} ${{w*0.78}} ${{cy}}"/>
        <path d="M${{w*0.72}} ${{cy-9}} L${{w*0.79}} ${{cy}} L${{w*0.71}} ${{cy+8}}"/>
      </g>`;
    }}
    if (move === 'dolly') {{
      return `<g stroke="#22c55e" stroke-width="2.6" fill="none" stroke-linecap="round">
        <line x1="${{w*0.18}}" y1="${{h*0.76}}" x2="${{w*0.82}}" y2="${{h*0.76}}" stroke-dasharray="6 4"/>
        <path d="M${{w*0.24}} ${{h*0.72}} H${{w*0.76}} M${{w*0.69}} ${{h*0.67}} L${{w*0.77}} ${{h*0.72}} L${{w*0.69}} ${{h*0.77}}"/>
      </g>`;
    }}
    if (move === 'track') {{
      return `<g stroke="#14b8a6" stroke-width="2.6" fill="none" stroke-linecap="round">
        <path d="M${{w*0.18}} ${{h*0.68}} C${{w*0.38}} ${{h*0.52}}, ${{w*0.62}} ${{h*0.74}}, ${{w*0.82}} ${{h*0.56}}"/>
        <path d="M${{w*0.75}} ${{h*0.54}} L${{w*0.83}} ${{h*0.56}} L${{w*0.79}} ${{h*0.64}}"/>
      </g>`;
    }}
    if (move === 'whip') {{
      return `<g stroke="#ef4444" stroke-width="3" fill="none" stroke-linecap="round">
        <path d="M${{w*0.14}} ${{cy-12}} H${{w*0.86}} M${{w*0.76}} ${{cy-22}} L${{w*0.87}} ${{cy-12}} L${{w*0.76}} ${{cy-2}}"/>
        <path d="M${{w*0.2}} ${{cy+8}} H${{w*0.74}}" opacity="0.55" stroke-dasharray="10 6"/>
      </g>`;
    }}
    return `<g stroke="#64748b" stroke-width="1.8" fill="none">
      <path d="M22 36 V22 H36 M${{w-36}} 22 H${{w-22}} V36 M22 ${{h-36}} V${{h-22}} H36 M${{w-36}} ${{h-22}} H${{w-22}} V${{h-36}}"/>
    </g>`;
  }}
  function silhouetteSvg(size, w, h, chars) {{
    const cx = w / 2, cy = h * 0.54;
    const count = Math.max(1, Math.min(2, (chars || []).length || 1));
    if (size === 'INS' || size === 'ECU') {{
      return `<rect x="${{cx-54}}" y="${{cy-40}}" width="108" height="80" rx="12" fill="rgba(99,102,241,0.16)" stroke="#818cf8" stroke-width="2" stroke-dasharray="5 4"/>
        <circle cx="${{cx}}" cy="${{cy}}" r="22" fill="rgba(248,250,252,0.18)" stroke="#e2e8f0" stroke-width="2"/>`;
    }}
    if (size === 'CU') {{
      return `<circle cx="${{cx}}" cy="${{cy-24}}" r="36" fill="rgba(226,232,240,0.22)" stroke="#cbd5e1" stroke-width="2"/>
        <path d="M${{cx-66}} ${{h*0.88}} Q${{cx}} ${{cy+14}} ${{cx+66}} ${{h*0.88}}" fill="rgba(99,102,241,0.25)" stroke="#94a3b8" stroke-width="2"/>`;
    }}
    if (size === 'OTS') {{
      return `<path d="M10 ${{h*0.92}} Q65 ${{h*0.48}} 102 ${{h*0.92}} Z" fill="rgba(15,23,42,0.85)" stroke="#475569" stroke-width="2"/>
        <circle cx="${{w*0.64}}" cy="${{cy-18}}" r="24" fill="rgba(226,232,240,0.22)" stroke="#cbd5e1" stroke-width="2"/>
        <path d="M${{w*0.46}} ${{h*0.86}} Q${{w*0.64}} ${{cy+14}} ${{w*0.82}} ${{h*0.86}}" fill="rgba(99,102,241,0.24)" stroke="#94a3b8" stroke-width="2"/>`;
    }}
    if (size === 'WS' || size === 'EWS') {{
      const dx = count === 2 ? 40 : 0;
      const fig = (x) => `<circle cx="${{x}}" cy="${{h*0.54}}" r="11" fill="#cbd5e1" opacity="0.65"/><rect x="${{x-10}}" y="${{h*0.58}}" width="20" height="44" rx="8" fill="#818cf8" opacity="0.55"/>`;
      return `<line x1="0" y1="${{h*0.68}}" x2="${{w}}" y2="${{h*0.68}}" stroke="#334155" stroke-width="1.5"/>
        ${{count === 2 ? fig(cx - dx) + fig(cx + dx) : fig(cx)}}`;
    }}
    const dx = count === 2 ? 46 : 0;
    const bust = (x) => `<circle cx="${{x}}" cy="${{cy-24}}" r="22" fill="rgba(226,232,240,0.22)" stroke="#cbd5e1" stroke-width="1.8"/>
      <path d="M${{x-36}} ${{h*0.88}} Q${{x}} ${{cy+8}} ${{x+36}} ${{h*0.88}}" fill="rgba(99,102,241,0.25)" stroke="#94a3b8" stroke-width="1.8"/>`;
    return count === 2 ? bust(cx - dx) + bust(cx + dx) : bust(cx);
  }}
  function motionTransform(move, progress, w, h) {{
    const p = Math.max(0, Math.min(1, progress));
    if (move === 'push') {{
      const s = 1 + p * 0.14;
      return `translate(${{(w*(1-s))/2}},${{(h*(1-s))/2}}) scale(${{s.toFixed(3)}})`;
    }}
    if (move === 'pull') {{
      const s = 1.14 - p * 0.14;
      return `translate(${{(w*(1-s))/2}},${{(h*(1-s))/2}}) scale(${{s.toFixed(3)}})`;
    }}
    if (move === 'pan' || move === 'dolly') {{
      return `translate(${{((p - 0.5) * 26).toFixed(1)}},0)`;
    }}
    if (move === 'track') {{
      return `translate(${{((p - 0.5) * 18).toFixed(1)}},${{(Math.sin(p * Math.PI) * -8).toFixed(1)}})`;
    }}
    if (move === 'whip') {{
      return `translate(${{((p - 0.5) * 44).toFixed(1)}},0)`;
    }}
    return '';
  }}
  function renderFrame() {{
    const idx = shotIndexAt(currentTime);
    const sh = SHOTS[idx];
    const progress = (currentTime - sh.timeline_in_s) / Math.max(0.05, sh.duration_s);
    const w = VB.w, h = VB.h;
    const xform = motionTransform(sh.camera_move, progress, w, h);
    const moveLabel = t(sh.camera_move_en, sh.camera_move_zh);
    const sizeLabel = sh.shot_size + ' · ' + sh.focal_length_mm + 'mm';
    const charBadges = (sh.characters || []).slice(0, 4).map((ch, i) =>
      `<g transform="translate(${{12 + i * 64}},${{h - 36}})"><rect width="58" height="20" rx="10" fill="rgba(15,23,42,0.86)" stroke="#38bdf8" stroke-width="1"/><text x="29" y="13.5" text-anchor="middle" fill="#e0f2fe" font-size="9.5" font-weight="600">${{esc(ch.slice(0, 8))}}</text></g>`
    ).join('');
    stageSvg.innerHTML = `
      <defs>
        <linearGradient id="bg-g" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#172038"/><stop offset="100%" stop-color="#090d18"/>
        </linearGradient>
      </defs>
      <rect width="${{w}}" height="${{h}}" fill="url(#bg-g)"/>
      <g stroke="rgba(255,255,255,0.08)" stroke-width="1">
        <line x1="${{w/3}}" y1="0" x2="${{w/3}}" y2="${{h}}"/><line x1="${{2*w/3}}" y1="0" x2="${{2*w/3}}" y2="${{h}}"/>
        <line x1="0" y1="${{h/3}}" x2="${{w}}" y2="${{h/3}}"/><line x1="0" y1="${{2*h/3}}" x2="${{w}}" y2="${{2*h/3}}"/>
      </g>
      <g transform="${{xform}}">
        ${{silhouetteSvg(sh.shot_size, w, h, sh.characters)}}
      </g>
      ${{moveArrowSvg(sh.camera_move, w, h)}}
      <rect x="10" y="10" width="${{w-20}}" height="28" rx="8" fill="rgba(7,11,22,0.82)" stroke="rgba(255,255,255,0.14)"/>
      <text x="20" y="28" fill="#f8fafc" font-size="11.5" font-weight="700">${{esc(sh.id)}}</text>
      <text x="${{w/2}}" y="28" text-anchor="middle" fill="#93c5fd" font-size="10.5" font-weight="700">${{esc(sizeLabel)}}</text>
      <text x="${{w-20}}" y="28" text-anchor="end" fill="#fbbf24" font-size="10.5" font-weight="700">${{esc(moveLabel)}}</text>
      <text x="${{w/2}}" y="${{h*0.18}}" text-anchor="middle" fill="#cbd5e1" font-size="11" font-weight="600">${{esc(sh.title.slice(0, 34))}}</text>
      ${{charBadges}}
    `;

    const activeCue = DIALOGUES.find(c => currentTime >= c.start_s - 1e-4 && currentTime < c.end_s);
    if (activeCue) {{
      subBar.innerHTML = `<span class="sub-chip"><span class="sub-spk">${{esc(activeCue.speaker)}}</span>${{esc(activeCue.text)}}<span class="sub-id">${{esc(activeCue.dialogue_id)}}</span></span>`;
    }} else {{
      subBar.innerHTML = '';
    }}

    scrubber.value = String(currentTime);
    tcReadout.textContent = fmtTime(currentTime) + ' / ' + fmtTime(TOTAL);
    shotCounter.textContent = (idx + 1) + ' / ' + SHOTS.length;

    document.querySelectorAll('.shot-card').forEach(el => el.classList.toggle('active', Number(el.dataset.shotIdx) === idx));
    document.querySelectorAll('.tl-seg').forEach(el => el.classList.toggle('active', Number(el.dataset.shotIdx) === idx));
    document.querySelectorAll('.pace-dot').forEach(el => el.setAttribute('r', Number(el.dataset.shotIdx) === idx ? '6.5' : '4.5'));

    inspector.innerHTML = `
      <div><strong>${{esc(sh.id)}}</strong> · ${{esc(t(sh.shot_size_en, sh.shot_size_zh))}} (${{sh.focal_length_mm}}mm) · ${{esc(moveLabel)}} · ${{sh.timeline_in_s.toFixed(2)}}s→${{sh.timeline_out_s.toFixed(2)}}s</div>
      <div class="muted">${{esc(sh.prompt || sh.title)}}</div>
      ${{sh.continuity_issues && sh.continuity_issues.length ? '<div style="color:#fca5a5">' + esc(sh.continuity_issues.map(i => i.code + ': ' + i.message).join(' | ')) + '</div>' : ''}}
    `;
  }}

  function seekTo(sec) {{
    currentTime = Math.max(0, Math.min(TOTAL, sec));
    renderFrame();
  }}
  function stepShot(delta) {{
    const idx = Math.max(0, Math.min(SHOTS.length - 1, shotIndexAt(currentTime) + delta));
    seekTo(SHOTS[idx].timeline_in_s);
  }}
  function togglePlay() {{
    playing = !playing;
    playBtn.textContent = playing ? t('❚❚ Pause', '❚❚ 暂停') : t('▶ Play', '▶ 播放');
    if (playing) {{
      if (currentTime >= TOTAL - 0.02) currentTime = 0;
      lastTs = performance.now();
      rafId = requestAnimationFrame(tick);
    }} else if (rafId) {{
      cancelAnimationFrame(rafId);
    }}
  }}
  function tick(ts) {{
    if (!playing) return;
    const dt = Math.min(0.1, (ts - lastTs) / 1000) * RATES[rateIdx];
    lastTs = ts;
    currentTime += dt;
    if (currentTime >= TOTAL) {{
      currentTime = TOTAL;
      playing = false;
      playBtn.textContent = t('▶ Play', '▶ 播放');
      renderFrame();
      return;
    }}
    renderFrame();
    rafId = requestAnimationFrame(tick);
  }}
  function applyLang() {{
    document.documentElement.lang = zh ? 'zh-CN' : 'en';
    for (const [el, en] of labels) el.textContent = t(en, el.dataset.zh);
    playBtn.textContent = playing ? t('❚❚ Pause', '❚❚ 暂停') : t('▶ Play', '▶ 播放');
    renderFrame();
  }}

  renderTimelineStrip();
  document.getElementById('prev-btn').onclick = () => stepShot(-1);
  document.getElementById('next-btn').onclick = () => stepShot(1);
  playBtn.onclick = togglePlay;
  speedBtn.onclick = () => {{ rateIdx = (rateIdx + 1) % RATES.length; speedBtn.textContent = RATES[rateIdx].toFixed(2).replace(/\\.00$/, '.0') + 'x'; }};
  scrubber.oninput = () => seekTo(Number(scrubber.value));
  document.getElementById('lang-btn').onclick = () => {{ zh = !zh; applyLang(); }};
  document.querySelectorAll('.shot-card').forEach(el => {{ el.onclick = () => seekTo(SHOTS[Number(el.dataset.shotIdx)].timeline_in_s); }});
  document.querySelectorAll('.pace-bar, .pace-dot').forEach(el => {{ el.onclick = () => seekTo(SHOTS[Number(el.dataset.shotIdx)].timeline_in_s); }});
  document.addEventListener('keydown', (e) => {{
    if (e.target && /INPUT|TEXTAREA|SELECT/.test(e.target.tagName)) return;
    if (e.code === 'Space') {{ e.preventDefault(); togglePlay(); }}
    else if (e.code === 'ArrowLeft') {{ e.preventDefault(); stepShot(-1); }}
    else if (e.code === 'ArrowRight') {{ e.preventDefault(); stepShot(1); }}
  }});
  applyLang();
}})();
</script>
</body>
</html>
"""


def build_animatic_file(
    manifest_path: Path,
    *,
    dialogues_path: Path | None = None,
    continuity_bible_path: Path | None = None,
    episode_id: str | None = None,
    output_html: Path | None = None,
    title: str | None = None,
    lang: str = "en",
) -> tuple[dict[str, Any], str]:
    data = build_animatic_data(
        manifest_path,
        dialogues_path=dialogues_path,
        continuity_bible_path=continuity_bible_path,
        episode_id=episode_id,
        title=title,
        lang=lang,
    )
    html_text = render_animatic_html(data)
    if output_html is not None:
        output_html.parent.mkdir(parents=True, exist_ok=True)
        output_html.write_text(html_text, encoding="utf-8")
    return data, html_text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest_pos", nargs="?", type=Path, help="Path to shot-manifest.json")
    parser.add_argument("--manifest", type=Path, help="Path to shot-manifest.json")
    parser.add_argument("--dialogues", type=Path, help="Optional path to dialogues.v1.json")
    parser.add_argument("--continuity-bible", type=Path, help="Optional path to continuity-bible.json")
    parser.add_argument("--episode-id", help="Optional episode_id inside continuity-bible.json")
    parser.add_argument("--title", help="Optional beatboard title override")
    parser.add_argument("--lang", choices=("en", "zh"), default="en", help="Initial UI language (default: en)")
    parser.add_argument("--output", "-o", type=Path, help="Output single-file HTML path")
    parser.add_argument("--report-json", help="Optional diagnostics JSON output path (use '-' for stdout)")
    args = parser.parse_args(argv)

    manifest_path = args.manifest or args.manifest_pos
    if manifest_path is None:
        parser.error("provide shot-manifest.json positionally or via --manifest")

    try:
        data, _ = build_animatic_file(
            manifest_path,
            dialogues_path=args.dialogues,
            continuity_bible_path=args.continuity_bible,
            episode_id=args.episode_id,
            output_html=args.output,
            title=args.title,
            lang=args.lang,
        )
    except (OSError, ValueError) as exc:
        print(f"Animatic build error: {exc}", file=sys.stderr)
        return 1

    diag = data["diagnostics"]
    report_payload = {
        "schema": data["schema"],
        "title": data["title"],
        "aspect_ratio": data["aspect_ratio"],
        "output_html": str(args.output) if args.output else None,
        "diagnostics": diag,
    }
    if args.report_json == "-":
        print(json.dumps(report_payload, indent=2, ensure_ascii=False))
    else:
        if args.report_json:
            out_r = Path(args.report_json)
            out_r.parent.mkdir(parents=True, exist_ok=True)
            out_r.write_text(json.dumps(report_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(
            f"Built animatic beatboard: {data['title']} ({diag['shot_count']} shots, {diag['duration_s']:.2f}s, "
            f"hook_3s={diag['hook_3s']['score']}/100, cliffhanger={'PASS' if diag['cliffhanger']['passed'] else 'CHECK'}, "
            f"continuity={diag['continuity']['status']})"
            + (f" -> {args.output}" if args.output else "")
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
