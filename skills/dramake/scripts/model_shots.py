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
SHOT_FIELDS = {
    "shot_id", "model", "mode", "duration_s", "aspect_ratio", "native_audio",
    "subject", "camera", "entry_state", "exit_state", "beats",
    "first_frame", "last_frame", "references", "resolution", "source_video",
    "source_audio", "audio_language",
}
FRAME_MODES = {"first_frame", "first_last_frame"}
VIDEO_SOURCE_MODES = {"continue-video", "video_edit", "video_extend"}
AUDIO_SOURCE_MODES = {"a2v"}
VALID_RESOLUTIONS = {"480p", "720p", "1080p", "1440p", "2k", "4k"}
MODEL_ALIASES = {
    "meta-muse-video-2": "muse-video-2",
    "muse-2": "muse-video-2",
    "openai-sora": "sora",
    "openai-sora-2": "sora-2",
    "openai-sora-2-pro": "sora-2-pro",
    "sand-ai/magi-2/text-to-video": "magi-2",
    "sand-ai/magi-2.5/text-to-video": "magi-2.5",
    "meta/muse-video-2": "muse-video-2",
    "google/veo-3.1": "veo-3.1",
    "vidu/vidu-q3": "vidu-q3",
    "fal-ai/ltx-2/text-to-video/fast": "ltx-2",
    "ltx-2.5": "ltx-2.5-fast",
    "ltx2.5": "ltx-2.5-fast",
    "ltx2.5-fast": "ltx-2.5-fast",
    "lightricks/ltx-2.5-fast": "ltx-2.5-fast",
    "fal-ai/ltx-2.5/text-to-video/fast": "ltx-2.5-fast",
    "comfyui/ltx-2.5": "ltx-2.5-fast",
    "ltx2.5-pro": "ltx-2.5-pro",
    "lightricks/ltx-2.5-pro": "ltx-2.5-pro",
    "fal-ai/ltx-2.5/text-to-video/pro": "ltx-2.5-pro",
    "doubao-seedance-2-6-261215": "seedance-2.6",
    "doubao-seedance-2-6-flash-261215": "seedance-2.6-flash",
    "wan3.0-video": "wan-3.0",
    "happywan-prime": "happywan",
    "happy-wan": "happywan",
    "happywan-(wan-4.0)": "happywan",
    "wan-4.0": "happywan",
    "wan4.0": "happywan",
    "wan-4": "happywan",
    "alibaba/happywan": "happywan",
    "alibaba/happy-wan/text-to-video": "happywan",
}


def normalize_model_key(raw: str) -> str:
    key = raw.strip().lower().replace(" ", "-")
    return MODEL_ALIASES.get(key, key)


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


def _validate_references(refs, shot, profile, emit):
    ref_max = profile.get("reference_max") or {}
    ref_secs = profile.get("reference_seconds") or {}
    counts, totals, bindings = Counter(), Counter(), []
    for i, ref in enumerate(refs):
        if (not isinstance(ref, dict) or not label(ref.get("type")) or
                ref["type"] not in ref_max or not label(ref.get("role")) or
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
            low, high = ref_secs[kind]
            length = ref.get("duration_s")
            if not seconds(length) or not low <= length <= high:
                emit("reference_duration", f"Reference {i + 1} requires {low}–{high}s of {kind}.")
            else:
                totals[kind] += round(length * 1e6)
    for kind, limit in ref_max.items():
        if counts[kind] > limit:
            emit("reference_count", f"Use at most {limit} {kind} references.")
        if kind in totals and kind in ref_secs and totals[kind] > ref_secs[kind][1] * 1e6:
            emit("reference_total", f"Shorten the combined {kind} references.")
    total_max = profile.get("reference_total_max")
    if total_max and sum(counts.values()) > total_max:
        emit("reference_total_count", f"Use at most {total_max} combined references across image, video and audio.")
    if counts["audio"] and shot.get("native_audio") is False:
        emit("audio_disabled", "Enable native audio before binding voice references.")
    budget = profile.get("video_plus_output_s")
    if budget and totals["video"] and type(shot.get("duration_s")) is int:
        if totals["video"] + shot["duration_s"] * 1_000_000 > budget * 1_000_000:
            emit("video_budget", f"Input video plus output must fit {budget}s. Shorten references or split the shot.")
    return " ".join(bindings)


def media_bindings(shot, profile, emit):
    mode = shot["mode"]
    required_frames = {"first_frame"} if mode in FRAME_MODES else set()
    if mode == "first_last_frame":
        required_frames.add("last_frame")
    frames = {"first_frame", "last_frame"} & shot.keys()
    if frames != required_frames:
        emit("keyframe_combination", "Match first_frame and last_frame to the selected mode.")
    for field in sorted(frames):
        if not https_reference(shot[field]):
            emit("reference_https", f"Use an HTTPS {field} URL without credentials, queries or fragments.")
    if mode in FRAME_MODES and profile.get("frame_ratio") and shot.get("aspect_ratio") != profile["frame_ratio"]:
        emit("frame_ratio", "Use adaptive for this model's frame modes. The opening frame sets the ratio.")

    if mode in AUDIO_SOURCE_MODES:
        if "source_audio" not in shot:
            emit("keyframe_combination", f"Provide an HTTPS source_audio URL for {mode} mode.")
        elif not https_reference(shot["source_audio"]):
            emit("reference_https", "Use an HTTPS source_audio URL without credentials, queries or fragments.")
        if shot.get("native_audio") is False:
            emit("audio_disabled", "Enable native audio for Audio-to-Video (a2v) mode.")
        if "source_video" in shot:
            emit("keyframe_combination", "Use source_video only in continue-video, video_edit, or video_extend modes.")
        if "references" in shot:
            emit("reference_combination", "Use references only in r2v, separately from Audio-to-Video (a2v).")
        return "Drive lip-sync, multi-shot cut timing and pacing directly from the supplied source audio."

    if "source_audio" in shot:
        emit("keyframe_combination", "Use source_audio only in a2v (Audio-to-Video) mode.")

    if mode in VIDEO_SOURCE_MODES:
        if "source_video" not in shot:
            emit("keyframe_combination", f"Provide an HTTPS source_video URL for {mode} mode.")
        elif not https_reference(shot["source_video"]):
            emit("reference_https", "Use an HTTPS source_video URL without credentials, queries or fragments.")
        lead = {
            "continue-video": "Continue smoothly from the supplied source video.",
            "video_edit": "Edit the supplied source video while preserving unaffected canon.",
            "video_extend": "Extend continuously from the tail of the supplied source video.",
        }[mode]
        if "references" in shot:
            refs = shot.get("references")
            if not isinstance(refs, list) or not refs:
                emit("references_required", "Provide a nonempty references list when attaching references.")
                return lead
            if not profile.get("reference_max"):
                emit("reference_combination", "This model does not accept references.")
                return lead
            extra = _validate_references(refs, shot, profile, emit)
            return f"{lead} {extra}".strip()
        return lead

    if "source_video" in shot:
        emit("keyframe_combination", "Use source_video only in continue-video, video_edit, or video_extend modes.")

    if mode != "r2v":
        if "references" in shot:
            emit("reference_combination", "Use references only in r2v, separately from keyframes.")
        return {
            "first_last_frame": "Match both supplied keyframes.",
            "first_frame": "Match the opening frame.",
            "t2v": "Use the described composition.",
        }[mode]

    refs = shot.get("references")
    if not isinstance(refs, list) or not refs:
        emit("references_required", "Provide a nonempty references list in r2v.")
        return ""
    return _validate_references(refs, shot, profile, emit)


def _split_discrete_468(duration: int) -> tuple[list[dict[str, int]], int]:
    """O(1) decomposition into allowed discrete 4/6/8s slots (with trim_s=1 when odd)."""
    trim_s = 1 if duration % 2 else 0
    target = duration + trim_s
    q, r = divmod(target, 8)
    counts = Counter()
    if r == 0:
        counts[8] = q
    elif r == 6:
        if q:
            counts[8] = q
        counts[6] = 1
    elif r == 4:
        if q:
            counts[8] = q
        counts[4] = 1
    else:  # r == 2 -> borrow one 8s block and turn 10s into 6s + 4s
        if q - 1 > 0:
            counts[8] = q - 1
        counts[6] = 1
        counts[4] = 1
    plan = [{"count": counts[d], "duration_s": d} for d in (8, 6, 4) if counts[d]]
    return plan, trim_s


def timed_beats(shot, profile, emit):
    beats = shot.get("beats")
    if not isinstance(beats, list) or not beats:
        emit("missing_beats", "Write at least one timed action.")
        return "", False
    previous = -1
    previous_end = 0
    valid_beats = []
    has_music = False
    supports_ranges = bool(profile.get("supports_time_ranges"))
    supports_score = bool(profile.get("supports_score"))
    allowed_beat_keys = {"at_s", "action", "speaker", "dialogue", "sfx"}
    if supports_ranges:
        allowed_beat_keys.add("end_s")
    if supports_score:
        allowed_beat_keys.add("music")

    for i, beat in enumerate(beats):
        if (not isinstance(beat, dict) or beat.keys() - allowed_beat_keys or
                not label(beat.get("action")) or
                any(not label(beat[k]) for k in ("speaker", "dialogue", "sfx", "music") if k in beat)):
            emit("beat_fields", f"Check action and sound fields in beat {i + 1}.")
            continue
        at = beat.get("at_s")
        if (not seconds(at) or at <= previous or (i == 0 and at != 0) or
                (type(shot.get("duration_s")) is int and at >= shot["duration_s"])):
            emit("beat_time", "Start at 0s and place each later beat before the end of the shot.")
            continue
        if "end_s" in beat:
            end_s = beat.get("end_s")
            if (not seconds(end_s) or end_s <= at or at < previous_end or
                    (type(shot.get("duration_s")) is int and end_s > shot["duration_s"])):
                emit("beat_time", "Keep beat time ranges non-overlapping and within shot duration.")
                continue
            previous_end = end_s
        elif previous_end and at < previous_end:
            emit("beat_time", "Keep beat time ranges non-overlapping and within shot duration.")
            continue
        previous = at
        if ("speaker" in beat) != ("dialogue" in beat):
            emit("speaker_binding", "Pair each line of dialogue with exactly one speaker.")
        if not shot.get("native_audio") and beat.keys() & {"speaker", "dialogue", "sfx", "music"}:
            emit("audio_disabled", "Enable native audio or remove dialogue and effects.")
        if "music" in beat:
            has_music = True
        valid_beats.append(beat)

    lines = []
    quoted_tc = bool(profile.get("supports_quoted_timecode_dialogue"))
    dur = shot.get("duration_s")
    for idx, beat in enumerate(valid_beats):
        at = beat["at_s"]
        if supports_ranges:
            if "end_s" in beat:
                end_s = beat["end_s"]
            elif idx + 1 < len(valid_beats):
                end_s = valid_beats[idx + 1]["at_s"]
            else:
                end_s = dur
            stamp = f"[{at}-{end_s}s]"
        else:
            stamp = f"[{at}s]"
        text = f"{stamp} {beat['action']}."
        if "speaker" in beat and "dialogue" in beat:
            if quoted_tc:
                text += f' {beat["speaker"]} says "{beat["dialogue"]}"'
            else:
                text += f" {beat['speaker']} says “{beat['dialogue']}”"
        if "sfx" in beat:
            text += f" Sync {beat['sfx']}."
        if "music" in beat:
            text += f" Score: {beat['music']}."
        lines.append(text)
    return " ".join(lines), has_music


def compile_shot(shot, profiles, deprecated_models, seen, issues, warnings, index):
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
    norm_key = normalize_model_key(name) if label(name) else ""
    if norm_key in deprecated_models:
        dep = deprecated_models[norm_key]
        emit(
            "deprecated_model",
            f"{dep['name']} is retired (OpenAI Sora API shut down on {dep['retired_on']}). "
            f"Replace with an active model: {', '.join(dep['alternatives'])}.",
            retired_on=dep["retired_on"],
            alternatives=dep["alternatives"],
        )
        return
    profile = profiles.get(norm_key) if norm_key else None
    if not profile:
        emit("unknown_model", "Choose an active model in storyboard-profiles.json.")
        return
    for key in ("camera", "subject", "entry_state", "exit_state"):
        if not label(shot.get(key)):
            emit("missing_direction", f"Provide a short {key} for this shot.")

    # Duration validation (continuous range or strict discrete allowed_durations_s such as Veo 3.1 4/6/8s)
    duration = shot.get("duration_s")
    low, high = profile["duration_s"]
    allowed_discrete = profile.get("allowed_durations_s")
    if type(duration) is not int or duration < low:
        if allowed_discrete:
            allowed_str = "/".join(str(d) for d in allowed_discrete)
            emit("duration_range", f"Plan discrete {allowed_str}s whole seconds for {profile['name']}.")
        else:
            emit("duration_range", f"Plan {low}–{high} whole seconds for {profile['name']}.")
    elif duration > high:
        if allowed_discrete == [4, 6, 8]:
            plan, trim_s = _split_discrete_468(duration)
            total_shots = sum(p["count"] for p in plan)
            trim_note = " Trim 1s in edit because Veo 3.1 only accepts discrete 4/6/8s slots." if trim_s else ""
            emit(
                "split_shot",
                f"Split into {total_shots} discrete 4/6/8s shots for {profile['name']}. "
                f"Carry each exit state into the next shot.{trim_note}",
                split=plan,
            )
        else:
            count = (duration + high - 1) // high
            # Even pieces avoid a final fragment shorter than the minimum. Bound report size.
            length, extra = divmod(duration, count)
            plan = [{"count": n, "duration_s": seconds_per_shot}
                    for n, seconds_per_shot in ((extra, length + 1), (count - extra, length)) if n]
            emit("split_shot", f"Split into {count} shots of {low}–{high}s. Carry each exit state into the next shot.",
                 split=plan)
    elif allowed_discrete and duration not in allowed_discrete:
        allowed_str = ", ".join(f"{d}s" for d in allowed_discrete)
        emit(
            "duration_discrete",
            f"{profile['name']} only supports discrete durations ({allowed_str}); "
            f"got {duration}s. Adjust to a valid slot or split into discrete shots.",
            allowed_durations_s=allowed_discrete,
        )
    elif duration < profile.get("generate_min_s", low):
        warnings.append({"shot_id": sid, "code": "trim_required",
                         "message": f"Plan a {duration}s edit. Generate at least {profile['generate_min_s']}s and trim."})

    # Optional resolution check (e.g. Muse Video 2 native 720p or LTX-2.5 Pro 720p/1080p upscale warning)
    if "resolution" in shot:
        res = shot.get("resolution")
        if not label(res) or res.strip().lower() not in VALID_RESOLUTIONS:
            emit("resolution", "Choose resolution from 480p, 720p, 1080p, 1440p, 2K, or 4K.")
        else:
            res_norm = res.strip().lower()
            if res_norm in profile.get("upscale_warning_resolutions", []):
                warnings.append({
                    "shot_id": sid,
                    "code": "upscale_required",
                    "message": (
                        f"{profile['name']} generates natively at {profile['native_resolution']} "
                        f"{profile['native_fps']}fps; delivering {res} requires external upscaling in post."
                    ),
                })

    # Optional audio_language check (e.g. Vidu Q3 zh/en/ja)
    if "audio_language" in shot:
        lang = shot.get("audio_language")
        supported_langs = profile.get("audio_languages")
        if not label(lang) or (supported_langs and lang.strip().lower() not in supported_langs):
            choices = ", ".join(supported_langs) if supported_langs else "valid language code"
            emit("audio_language", f"Choose audio_language from {choices}.")

    if shot.get("aspect_ratio") not in profile["aspect_ratios"]:
        emit("aspect_ratio", "Choose " + ", ".join(profile["aspect_ratios"]) + ".")
    if type(shot.get("native_audio")) is not bool or shot["native_audio"] not in profile["audio"]:
        emit("native_audio", "Check the native_audio switch for this preset.")
    if shot.get("mode") not in profile["modes"]:
        emit("mode", "Choose " + ", ".join(profile["modes"]) + ".")
        return
    bindings = media_bindings(shot, profile, emit)
    beats, has_music = timed_beats(shot, profile, emit)
    if len(issues) != before:
        return
    generate = max(duration, profile.get("generate_min_s", low))
    if not shot["native_audio"]:
        sound_text = "Silent output."
    elif has_music:
        sound_text = "Native dialogue, Foley, room tone and directed score."
    else:
        sound_text = "Native speech, room tone and Foley only. No score."
    prompt = profile["prompt"].format(
        duration=generate, ratio=shot["aspect_ratio"], bindings=bindings, subject=shot["subject"],
        camera=shot["camera"], entry=shot["entry_state"], exit=shot["exit_state"], beats=beats,
        sound=sound_text)
    max_chars = profile.get("prompt_max_chars")
    if max_chars and len(prompt) > max_chars:
        emit("prompt_length", f"Compiled prompt ({len(prompt)} chars) exceeds {profile['name']} limit of {max_chars} chars.")
        return
    result = {
        "shot_id": sid,
        "model": profile["name"],
        "official_model_id": profile["official_model_id"],
        "license_tier": profile["license_tier"],
        "provenance_disclosure": profile["provenance_disclosure"],
        "duration_s": duration,
        "generate_s": generate,
        "prompt": prompt,
    }
    if profile.get("provider_model_ids"):
        result["provider_model_ids"] = profile["provider_model_ids"]
    return result


def check_model_shots(path: Path) -> dict:
    issues, warnings, prompts = [], [], []
    seen = set()
    shots = []
    try:
        catalog = load_json(CATALOG)
        profiles = catalog["profiles"]
        deprecated_models = catalog.get("deprecated_models", {})
        data = load_json(path)
        if (not isinstance(data, dict) or data.get("schema") != "dramake.model-shots.v1" or
                data.keys() - {"schema", "shots"} or not isinstance(data.get("shots"), list) or not data["shots"]):
            raise ValueError("Expected dramake.model-shots.v1 with a nonempty shots list.")
        shots = data["shots"]
        for index, shot in enumerate(shots):
            prompt = compile_shot(shot, profiles, deprecated_models, seen, issues, warnings, index)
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
