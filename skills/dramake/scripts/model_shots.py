#!/usr/bin/env python3
"""Compile timed storyboard prompts using local planning profiles. Never fetch media."""
from __future__ import annotations

from collections import Counter
import html
from pathlib import Path
import re
from urllib.parse import urlsplit

from continuity_bible import label, load_json, seconds

CATALOG = Path(__file__).resolve().parents[1] / "assets/templates/storyboard-profiles.json"
SHOT_FIELDS = {"shot_id", "model", "mode", "duration_s", "aspect_ratio", "native_audio",
               "subject", "camera", "entry_state", "exit_state", "beats",
               "first_frame", "last_frame", "references"}
FRAME_MODES = {"first_frame", "first_last_frame"}


def https_reference(value):
    """Require shareable HTTPS placeholders. Reports never repeat the URLs."""
    if (not isinstance(value, str) or not value or len(value) > 2048 or
            any(c.isspace() or ord(c) < 32 or c in "\\?#" for c in value)):
        return False
    try:
        url = urlsplit(value)
        host = (url.hostname or "").encode("idna").decode()
        return (url.scheme == "https" and url.username is None and url.port != 0 and
                not url.netloc.endswith(":") and "." in host and
                all(re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?", part)
                    for part in host.split(".")))
    except (ValueError, UnicodeError):
        return False


def media_bindings(shot, profile, emit):
    mode = shot["mode"]
    required = {"first_frame"} if mode in FRAME_MODES else set()
    if mode == "first_last_frame":
        required.add("last_frame")
    frames = {"first_frame", "last_frame"} & shot.keys()
    if frames != required:
        emit("keyframe_combination", "Match first_frame and last_frame to the selected mode.")
    for field in sorted(frames):
        if not https_reference(shot[field]):
            emit("reference_https", f"Use an HTTPS {field} URL without credentials, queries or fragments.")
    if mode in FRAME_MODES and profile.get("frame_ratio") and shot.get("aspect_ratio") != profile["frame_ratio"]:
        emit("frame_ratio", "Use adaptive for this model's frame modes. The opening frame sets the ratio.")
    if mode != "r2v":
        if "references" in shot:
            emit("reference_combination", "Use references only in r2v, separately from keyframes.")
        return {"first_last_frame": "Match both supplied keyframes.", "first_frame": "Match the opening frame.",
                "t2v": "Use the described composition."}[mode]

    refs = shot.get("references")
    if not isinstance(refs, list) or not refs:
        emit("references_required", "Provide a nonempty references list in r2v.")
        return ""
    counts, totals, bindings = Counter(), Counter(), []
    for i, ref in enumerate(refs):
        if (not isinstance(ref, dict) or not label(ref.get("type")) or
                ref["type"] not in profile["reference_max"] or not label(ref.get("role")) or
                ref.keys() - {"type", "url", "role", "duration_s"}):
            emit("reference_fields", f"Give reference {i + 1} a supported type, URL and one role.")
            continue
        kind = ref["type"]
        if not https_reference(ref.get("url")):
            emit("reference_https", f"Use an HTTPS URL without credentials, queries or fragments for reference {i + 1}.")
        counts[kind] += 1
        bindings.append(f"{kind.title()} {counts[kind]} controls {ref['role']}.")
        if kind == "image":
            if "duration_s" in ref:
                emit("reference_duration", "Still images have no duration_s.")
        else:
            low, high = profile["reference_seconds"][kind]
            length = ref.get("duration_s")
            if not seconds(length) or not low <= length <= high:
                emit("reference_duration", f"Reference {i + 1} requires {low}–{high}s of {kind}.")
            else:
                totals[kind] += round(length * 1e6)
    for kind, limit in profile["reference_max"].items():
        if counts[kind] > limit:
            emit("reference_count", f"Use at most {limit} {kind} references.")
        if kind in totals and totals[kind] > profile["reference_seconds"][kind][1] * 1e6:
            emit("reference_total", f"Shorten the combined {kind} references.")
    if counts["audio"] and shot.get("native_audio") is False:
        emit("audio_disabled", "Enable native audio before binding voice references.")
    budget = profile.get("video_plus_output_s")
    if budget and totals["video"] and type(shot.get("duration_s")) is int:
        if totals["video"] + shot["duration_s"] * 1_000_000 > budget * 1_000_000:
            emit("video_budget", f"Input video plus output must fit {budget}s. Shorten references or split the shot.")
    return " ".join(bindings)


def timed_beats(shot, emit):
    beats = shot.get("beats")
    if not isinstance(beats, list) or not beats:
        emit("missing_beats", "Write at least one timed action.")
        return ""
    previous = -1
    lines = []
    for i, beat in enumerate(beats):
        if (not isinstance(beat, dict) or beat.keys() - {"at_s", "action", "speaker", "dialogue", "sfx"} or
                not label(beat.get("action")) or any(not label(beat[k]) for k in ("speaker", "dialogue", "sfx") if k in beat)):
            emit("beat_fields", f"Check action and sound fields in beat {i + 1}.")
            continue
        at = beat.get("at_s")
        if (not seconds(at) or at <= previous or (i == 0 and at != 0) or
                (type(shot.get("duration_s")) is int and at >= shot["duration_s"])):
            emit("beat_time", "Start at 0s and place each later beat before the end of the shot.")
            continue
        previous = at
        if ("speaker" in beat) != ("dialogue" in beat):
            emit("speaker_binding", "Pair each line of dialogue with exactly one speaker.")
        if not shot.get("native_audio") and beat.keys() & {"speaker", "dialogue", "sfx"}:
            emit("audio_disabled", "Enable native audio or remove dialogue and effects.")
        text = f"[{at}s] {beat['action']}."
        if "speaker" in beat and "dialogue" in beat:
            text += f" {beat['speaker']} says “{beat['dialogue']}”"
        if "sfx" in beat:
            text += f" Sync {beat['sfx']}."
        lines.append(text)
    return " ".join(lines)


def compile_shot(shot, profiles, seen, issues, warnings, index):
    before = len(issues)
    sid = shot.get("shot_id") if isinstance(shot, dict) else None

    def emit(code, message, **extra):
        issues.append({"code": code, "shot_id": sid if label(sid) else "", "index": index,
                       "message": message, **extra})

    if not label(sid) or sid in seen:
        emit("shot_id", "Give each storyboard shot a unique shot_id.")
        return
    seen.add(sid)
    if shot.keys() - SHOT_FIELDS:
        emit("unknown_field", "Remove unsupported shot fields: " + ", ".join(sorted(shot.keys() - SHOT_FIELDS)))
    name = shot.get("model")
    profile = profiles.get(name.lower().replace(" ", "-")) if label(name) else None
    if not profile:
        emit("unknown_model", "Choose a model in storyboard-profiles.json.")
        return
    for key in ("camera", "subject", "entry_state", "exit_state"):
        if not label(shot.get(key)):
            emit("missing_direction", f"Provide a short {key} for this shot.")
    duration = shot.get("duration_s")
    low, high = profile["duration_s"]
    if type(duration) is not int or duration < low:
        emit("duration_range", f"Plan {low}–{high} whole seconds for {profile['name']}.")
    elif duration > high:
        count = (duration + high - 1) // high
        # Even pieces avoid a final fragment shorter than the minimum. Bound report size.
        length, extra = divmod(duration, count)
        plan = [{"count": n, "duration_s": seconds_per_shot}
                for n, seconds_per_shot in ((extra, length + 1), (count - extra, length)) if n]
        emit("split_shot", f"Split into {count} shots of {low}–{high}s. Carry each exit state into the next shot.",
             split=plan)
    elif duration < profile.get("generate_min_s", low):
        warnings.append({"shot_id": sid, "code": "trim_required",
                         "message": f"Plan a {duration}s edit. Generate at least {profile['generate_min_s']}s and trim."})
    if shot.get("aspect_ratio") not in profile["aspect_ratios"]:
        emit("aspect_ratio", "Choose " + ", ".join(profile["aspect_ratios"]) + ".")
    if type(shot.get("native_audio")) is not bool or shot["native_audio"] not in profile["audio"]:
        emit("native_audio", "Check the native_audio switch for this preset.")
    if shot.get("mode") not in profile["modes"]:
        emit("mode", "Choose " + ", ".join(profile["modes"]) + ".")
        return
    bindings = media_bindings(shot, profile, emit)
    beats = timed_beats(shot, emit)
    if len(issues) != before:
        return
    generate = max(duration, profile.get("generate_min_s", low))
    prompt = profile["prompt"].format(
        duration=generate, ratio=shot["aspect_ratio"], bindings=bindings, subject=shot["subject"],
        camera=shot["camera"], entry=shot["entry_state"], exit=shot["exit_state"], beats=beats,
        sound="Native speech, room tone and Foley only. No score." if shot["native_audio"] else "Silent output.")
    return {"shot_id": sid, "model": profile["name"], "duration_s": duration,
            "generate_s": generate, "prompt": prompt}


def check_model_shots(path: Path) -> dict:
    issues, warnings, prompts = [], [], []
    seen = set()
    shots = []
    try:
        profiles = load_json(CATALOG)["profiles"]
        data = load_json(path)
        if (not isinstance(data, dict) or data.get("schema") != "dramake.model-shots.v1" or
                data.keys() - {"schema", "shots"} or not isinstance(data.get("shots"), list) or not data["shots"]):
            raise ValueError("Expected dramake.model-shots.v1 with a nonempty shots list.")
        shots = data["shots"]
        for index, shot in enumerate(shots):
            prompt = compile_shot(shot, profiles, seen, issues, warnings, index)
            if prompt:
                prompts.append(prompt)
    except (ValueError, OSError, RecursionError) as error:
        issues.append({"code": "invalid_model_shots", "message": str(error)})
    return {"schema": "dramake.model-report.v1", "ok": not issues,
            "summary": {"shots": len(shots), "conflicts": len(issues)},
            "issues": issues, "warnings": warnings, "prompts": prompts}


def model_markdown(report: dict) -> str:
    lines = ["# Model storyboard · " + ("PASS" if report["ok"] else "CONFLICTS"), ""]
    for issue in report["issues"] + report["warnings"]:
        lines.append(html.escape(f"- {issue.get('shot_id', '')} · {issue['code']} · {issue['message']}"))
    for item in report["prompts"]:
        lines += ["", "## " + html.escape(item["shot_id"] + " · " + item["model"]), "", html.escape(item["prompt"])]
    return "\n".join(lines) + "\n"
