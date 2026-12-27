#!/usr/bin/env python3
"""Assemble a Dramake edit-timeline.csv into an MP4 roughcut, HTML review board,
CMX3600 EDL, Jianying/CapCut draft, and cross-repo shot-manifest.json."""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
from dataclasses import dataclass, field
from fractions import Fraction
import html
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import uuid

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from continuity_bible import check_bible
from timeline_delivery import EPSILON, MEDIA_TRACKS, TRANSITION, dialogue_clock, project_dialogues, validate_tracks

AUDIO_TRACK_TYPES = {"dialogue", "ambience", "music", "sfx", "audio"}
OVERLAY_TRACK_TYPES = {"overlay", "title", "graphic", "vfx"}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".tif", ".tiff"}
VALID_MANIFEST_TRACK_KINDS = ("video", "audio", "subtitle", "overlay")
REQUIRED_COLUMNS = (
    "event_id",
    "track_type",
    "source_uri",
    "source_in_s",
    "source_out_s",
    "timeline_in_s",
    "timeline_out_s",
    "speed",
)
SRT_TIME_RE = re.compile(
    r"(\d{2,}):([0-5]\d):([0-5]\d)[,.](\d{3})\s*-->\s*(\d{2,}):([0-5]\d):([0-5]\d)[,.](\d{3})"
)


@dataclass
class TimelineEvent:
    event_id: str
    track_type: str
    track_id: str
    block_id: str
    job_id: str
    source_uri: str
    source_in_s: float
    source_out_s: float
    timeline_in_s: float
    timeline_out_s: float
    speed: float
    frame_transform: str
    transition_in: str
    transition_out: str
    audio_route: str
    caption_id: str
    title_layer_id: str
    grade_id: str
    accepted_range_id: str
    provenance_note: str
    qa_status: str
    raw: dict[str, str] = field(default_factory=dict)

    @property
    def duration_s(self) -> float:
        return self.timeline_out_s - self.timeline_in_s

    @property
    def source_duration_s(self) -> float:
        return self.source_out_s - self.source_in_s


@dataclass
class SubtitleCue:
    index: int
    start_s: float
    end_s: float
    text: str
    dialogue_id: str = ""
    speaker: str = "unknown"
    semantic_revision: int = 1


def parse_srt(path: Path) -> list[SubtitleCue]:
    contents = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n").replace("\r", "\n").strip()
    if not contents:
        return []
    cues: list[SubtitleCue] = []
    blocks = re.split(r"\n[ \t]*\n+", contents)
    for fallback_idx, block in enumerate(blocks, 1):
        lines = [line for line in block.strip().splitlines() if line is not None]
        if not lines:
            continue
        cue_index = fallback_idx
        if lines[0].strip().isdigit():
            cue_index = int(lines[0].strip())
            lines = lines[1:]
        if not lines:
            continue
        match = SRT_TIME_RE.match(lines[0].strip())
        if not match:
            raise ValueError(f"SRT cue {fallback_idx}: invalid timestamp line {lines[0]!r}")
        h1, m1, s1, ms1, h2, m2, s2, ms2 = map(int, match.groups())
        start_s = h1 * 3600 + m1 * 60 + s1 + ms1 / 1000.0
        end_s = h2 * 3600 + m2 * 60 + s2 + ms2 / 1000.0
        text = "\n".join(line.strip() for line in lines[1:] if line.strip())
        if not text:
            raise ValueError(f"SRT cue {fallback_idx}: empty subtitle text")
        if end_s <= start_s:
            raise ValueError(f"SRT cue {fallback_idx}: end must be after start")
        cues.append(SubtitleCue(index=cue_index, start_s=start_s, end_s=end_s, text=text))
    return cues


def episode_dialogues(path: Path, episode_id: str) -> tuple[str, list[SubtitleCue]]:
    bible, report = check_bible(path)
    if not report["ok"]:
        raise ValueError("Continuity check failed: " + report["issues"][0]["message"])
    episode = next((ep for ep in bible["episodes"] if ep["episode_id"] == episode_id), None)
    if episode is None:
        raise ValueError(f"Unknown episode_id {episode_id!r}")
    return bible["series_id"], [
        SubtitleCue(i, line["start_s"], line["end_s"], line["text"], line["dialogue_id"],
                    line["speaker_id"], line.get("semantic_revision", 1))
        for i, line in enumerate(episode.get("script", []), 1)
    ]


def bind_dialogue_map(cues: list[SubtitleCue], path: Path) -> None:
    """Join explicit production identities to SRT cue numbers in this edit only."""
    by_index = {cue.index: cue for cue in cues}
    if len(cues) != len(by_index):
        raise ValueError("Duplicate SRT cue number in dialogue map input")
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not {"cue_index", "dialogue_id", "speaker_id"} <= set(reader.fieldnames or ()):
            raise ValueError("Dialogue map requires cue_index, dialogue_id and speaker_id")
        for line, row in enumerate(reader, 2):
            index = int(row["cue_index"] or "")
            cue = by_index.pop(index, None)
            if cue is None or not (row["dialogue_id"] or "").strip() or None in row:
                raise ValueError(f"{path}:{line}: check cue_index and dialogue_id")
            cue.dialogue_id = row["dialogue_id"].strip()
            cue.speaker = (row["speaker_id"] or "").strip()
            cue.semantic_revision = int(row.get("semantic_revision") or "1")
    if by_index:
        raise ValueError(f"Dialogue map missing SRT cues {sorted(by_index)}")


def timeline_dialogues(events: list[TimelineEvent]) -> list[SubtitleCue]:
    lines = []
    for ev in sorted(events, key=lambda e: e.timeline_in_s):
        if ev.track_type not in {"dialogue", "caption", "subtitle"}:
            continue
        text = (ev.raw.get("dialogue_text") or ev.raw.get("text") or "").strip()
        if text:
            lines.append(SubtitleCue(
                len(lines) + 1, ev.timeline_in_s, ev.timeline_out_s, text,
                (ev.raw.get("dialogue_id") or "").strip(),
                (ev.raw.get("speaker_id") or "unknown").strip(),
                int(ev.raw.get("semantic_revision") or "1"),
            ))
    return lines


def load_shot_plan(path: Path | None) -> dict[str, list[dict[str, str]]]:
    if path is None:
        return {}
    by_key: dict[str, list[dict[str, str]]] = defaultdict(list)
    with path.open(newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            if row.get("block_id"):
                by_key[f"block:{row['block_id'].strip()}"].append(row)
            if row.get("shot_id"):
                by_key[f"shot:{row['shot_id'].strip()}"].append(row)
    return by_key


def _prompt_for_event(event: TimelineEvent, shot_plan: dict[str, list[dict[str, str]]]) -> str:
    rows = shot_plan.get(f"shot:{event.event_id}") or shot_plan.get(f"block:{event.block_id}") or []
    if not rows:
        return event.provenance_note
    parts: list[str] = []
    for row in rows:
        segments: list[str] = []
        if row.get("subject_action"):
            segments.append(row["subject_action"].strip())
        cam = " -> ".join(
            value.strip()
            for value in (row.get("camera_start", ""), row.get("camera_path", ""), row.get("camera_end", ""))
            if value and value.strip()
        )
        if cam:
            segments.append(f"camera: {cam}")
        if row.get("directorial_intention"):
            segments.append(f"intent: {row['directorial_intention'].strip()}")
        if row.get("dialogue_or_sound"):
            segments.append(f"audio: {row['dialogue_or_sound'].strip()}")
        if row.get("notes"):
            segments.append(row["notes"].strip())
        if segments:
            prefix = f"{row['shot_id'].strip()}: " if row.get("shot_id") and len(rows) > 1 else ""
            parts.append(prefix + "; ".join(segments))
    return " | ".join(parts)


def load_timeline(path: Path) -> list[TimelineEvent]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError(f"empty edit-timeline CSV: {path}")
        missing = [col for col in REQUIRED_COLUMNS if col not in reader.fieldnames]
        if missing:
            raise ValueError(f"edit-timeline CSV missing columns: {', '.join(missing)}")
        rows = list(reader)

    if not rows:
        raise ValueError(f"edit-timeline CSV has no events: {path}")

    events: list[TimelineEvent] = []
    tracks: dict[tuple[str, str], list[tuple[float, float, dict[str, str]]]] = defaultdict(list)
    errors: list[str] = []
    seen_events = set()

    for idx, raw in enumerate(rows, 1):
        event_id = (raw.get("event_id") or f"E{idx:02d}").strip()
        track_type = (raw.get("track_type") or "").strip().lower()
        track_id = (raw.get("track_id") or "main").strip() or "main"
        if not re.fullmatch(r"[^\x00-\x1f\x7f]{1,160}", event_id) or event_id in seen_events:
            errors.append(f"{event_id}: invalid or duplicate event_id")
            continue
        seen_events.add(event_id)
        if track_type == "video" and not 1 <= len((raw.get("source_uri") or "").strip()) <= 4096:
            errors.append(f"{event_id}: expected a source_uri for the video")
            continue
        try:
            src_in = float(raw["source_in_s"])
            src_out = float(raw["source_out_s"])
            tl_in = float(raw["timeline_in_s"])
            tl_out = float(raw["timeline_out_s"])
            speed = float(raw["speed"])
        except (ValueError, TypeError) as exc:
            errors.append(f"{event_id}: invalid numeric timing ({exc})")
            continue
        if not all(math.isfinite(v) for v in (src_in, src_out, tl_in, tl_out, speed)) or speed <= 0:
            errors.append(f"{event_id}: expected finite edit times and positive speed")
            continue
        if src_out <= src_in or tl_out <= tl_in or src_in < 0 or tl_in < 0:
            errors.append(f"{event_id}: source and timeline intervals must be positive")
            continue
        if abs((src_out - src_in) / speed - (tl_out - tl_in)) > EPSILON:
            errors.append(f"{event_id}: source range / speed does not match timeline duration")
            continue

        tracks[(track_type, track_id)].append((tl_in, tl_out, raw))
        events.append(
            TimelineEvent(
                event_id=event_id,
                track_type=track_type,
                track_id=track_id,
                block_id=(raw.get("block_id") or "").strip(),
                job_id=(raw.get("job_id") or "").strip(),
                source_uri=(raw.get("source_uri") or "").strip(),
                source_in_s=src_in,
                source_out_s=src_out,
                timeline_in_s=tl_in,
                timeline_out_s=tl_out,
                speed=speed,
                frame_transform=(raw.get("frame_transform") or "fit").strip().lower(),
                transition_in=(raw.get("transition_in") or "cut").strip().lower(),
                transition_out=(raw.get("transition_out") or "cut").strip().lower(),
                audio_route=(raw.get("audio_route") or "").strip().lower(),
                caption_id=(raw.get("caption_id") or "").strip(),
                title_layer_id=(raw.get("title_layer_id") or "").strip(),
                grade_id=(raw.get("grade_id") or "").strip(),
                accepted_range_id=(raw.get("accepted_range_id") or "").strip(),
                provenance_note=(raw.get("provenance_note") or "").strip(),
                qa_status=(raw.get("qa_status") or "pending").strip(),
                raw=dict(raw),
            )
        )

    if not any(ev.track_type == "video" and ev.track_id == "main" for ev in events):
        errors.append("timeline requires at least one primary video event (track_type=video, track_id=main)")
    errors.extend(validate_tracks(tracks))
    if errors:
        raise ValueError("Invalid edit-timeline.csv:\n  - " + "\n  - ".join(errors))

    events.sort(key=lambda ev: (0 if (ev.track_type == "video" and ev.track_id == "main") else 1, ev.track_type, ev.track_id, ev.timeline_in_s))
    return events


def probe_media(path: Path, cache: dict[Path, dict[str, object]]) -> dict[str, object] | None:
    resolved = path.resolve()
    if resolved in cache:
        return cache[resolved]
    if not resolved.is_file():
        return None
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_format",
            "-show_streams",
            "-of",
            "json",
            str(resolved),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        return None
    payload = json.loads(result.stdout)
    streams = payload.get("streams", [])
    video = next(
        (s for s in streams if s.get("codec_type") == "video" and not s.get("disposition", {}).get("attached_pic")),
        None,
    )
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    width = int(video["width"]) if video and video.get("width") else 1080
    height = int(video["height"]) if video and video.get("height") else 1920
    ratio_str = f"{width}:{height}"
    if width > 0 and height > 0:
        divisor = math.gcd(width, height)
        ratio_str = f"{width // divisor}:{height // divisor}"
    duration_raw = None
    if video and video.get("duration") not in (None, "N/A"):
        duration_raw = video["duration"]
    elif audio and audio.get("duration") not in (None, "N/A"):
        duration_raw = audio["duration"]
    elif payload.get("format", {}).get("duration") not in (None, "N/A"):
        duration_raw = payload["format"]["duration"]
    duration_s = float(duration_raw) if duration_raw is not None else 0.0
    fps_val = 24.0
    if video:
        rate = video.get("avg_frame_rate") or video.get("r_frame_rate")
        if rate and rate not in ("0/0", "N/A"):
            try:
                fps_val = float(Fraction(rate))
            except (ValueError, ZeroDivisionError):
                pass
    info: dict[str, object] = {
        "width": width,
        "height": height,
        "aspect_ratio": ratio_str,
        "duration_s": duration_s,
        "fps": fps_val,
        "has_video": video is not None,
        "has_audio": audio is not None,
    }
    cache[resolved] = info
    return info


def _atempo_filters(speed: float) -> str:
    if abs(speed - 1.0) <= 1e-6:
        return ""
    factors: list[float] = []
    remaining = speed
    while remaining > 2.0:
        factors.append(2.0)
        remaining /= 2.0
    while remaining < 0.5:
        factors.append(0.5)
        remaining /= 0.5
    factors.append(remaining)
    return ",".join(f"atempo={f:.6f}" for f in factors) + ","


def _escape_ffmpeg_filter_path(path: Path) -> str:
    value = str(path.resolve())
    for ch in ("\\", ":", "'", "[", "]", ",", ";"):
        value = value.replace(ch, f"\\{ch}")
    return value


def _fps_string(fps: float) -> str:
    rate = dialogue_clock(fps)
    return str(rate["num"]) if rate["den"] == 1 else f"{rate['num']}/{rate['den']}"


def render_mp4(
    events: list[TimelineEvent],
    media_root: Path,
    output_path: Path,
    *,
    fps: float = 24.0,
    burn_timecode: bool = False,
    burn_srt: Path | None = None,
    probe_cache: dict[Path, dict[str, object]] | None = None,
) -> Path:
    cache = probe_cache if probe_cache is not None else {}
    video_events = sorted(
        (ev for ev in events if ev.track_type == "video" and ev.track_id == "main"),
        key=lambda ev: ev.timeline_in_s,
    )
    audio_events = sorted(
        (ev for ev in events if ev.track_type in AUDIO_TRACK_TYPES),
        key=lambda ev: ev.timeline_in_s,
    )

    # Resolve inputs and verify all referenced media files exist.
    input_paths: list[Path] = []
    input_index: dict[Path, int] = {}
    for ev in [*video_events, *audio_events]:
        source = (media_root / ev.source_uri).resolve()
        if not source.is_file():
            raise FileNotFoundError(f"{ev.event_id}: missing source media {source}")
        if source not in input_index:
            input_index[source] = len(input_paths)
            input_paths.append(source)

    first_info = probe_media((media_root / video_events[0].source_uri).resolve(), cache)
    if not first_info or not first_info["has_video"]:
        raise ValueError(f"{video_events[0].event_id}: source has no video stream")
    width = max(2, int(first_info["width"]) - (int(first_info["width"]) % 2))
    height = max(2, int(first_info["height"]) - (int(first_info["height"]) % 2))
    fps_str = _fps_string(fps)

    filter_parts: list[str] = []

    # 1. Prepare each primary video segment.
    for idx, ev in enumerate(video_events):
        src = (media_root / ev.source_uri).resolve()
        in_idx = input_index[src]
        if ev.frame_transform in {"fill", "crop"}:
            scale_expr = f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height}"
        else:
            scale_expr = (
                f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
                f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2"
            )
        filter_parts.append(
            f"[{in_idx}:v]"
            f"trim=start={ev.source_in_s:.6f}:end={ev.source_out_s:.6f},"
            f"setpts=(PTS-STARTPTS)/{ev.speed:.6f},"
            f"fps={fps_str},"
            f"trim=duration={ev.duration_s:.6f},"
            f"{scale_expr},setsar=1,format=yuv420p,settb=AVTB[v{idx}]"
        )

    # 2. Join primary video segments via xfade (dissolve) or concat (cut).
    current_v = "v0"
    current_end = video_events[0].timeline_out_s
    for idx in range(1, len(video_events)):
        ev = video_events[idx]
        overlap = current_end - ev.timeline_in_s
        next_label = f"vj{idx}"
        if overlap > EPSILON:
            match = TRANSITION.fullmatch(ev.transition_in)
            dur = float(match.group(2)) if match else overlap
            offset = ev.timeline_in_s
            filter_parts.append(
                f"[{current_v}][v{idx}]xfade=transition=fade:duration={dur:.6f}:offset={offset:.6f},settb=AVTB[{next_label}]"
            )
        else:
            filter_parts.append(
                f"[{current_v}][v{idx}]concat=n=2:v=1:a=0,fps={fps_str},settb=AVTB[{next_label}]"
            )
        current_v = next_label
        current_end = ev.timeline_out_s

    # 3. Apply optional burn-ins (timecode & subtitles) to the assembled video stream.
    post_v_filters: list[str] = []
    if burn_timecode:
        tc_rate = max(1, int(round(fps)))
        post_v_filters.append(
            f"drawtext=timecode='00\\:00\\:00\\:00':r={tc_rate}:"
            f"box=1:boxcolor=black@0.65:boxborderw=4:fontcolor=white:"
            f"fontsize=max(12\\,h/14):x=(w-tw)/2:y=h-th-8"
        )
    if burn_srt is not None:
        if not burn_srt.is_file():
            raise FileNotFoundError(f"missing SRT file for burn-in: {burn_srt}")
        escaped_srt = _escape_ffmpeg_filter_path(burn_srt)
        post_v_filters.append(f"subtitles='{escaped_srt}'")

    if post_v_filters:
        filter_parts.append(f"[{current_v}]{','.join(post_v_filters)},format=yuv420p[vout]")
    else:
        filter_parts.append(f"[{current_v}]format=yuv420p[vout]")

    # 4. Prepare audio streams (embedded video audio + separate audio tracks).
    audio_mix_inputs: list[str] = []
    embedded_audio_flags = []
    for ev in video_events:
        info = probe_media((media_root / ev.source_uri).resolve(), cache)
        use_embedded = bool(info and info["has_audio"]) and ev.audio_route not in {"mute", "none", "off"}
        embedded_audio_flags.append(use_embedded)

    if any(embedded_audio_flags):
        for idx, (ev, has_aud) in enumerate(zip(video_events, embedded_audio_flags)):
            if has_aud:
                in_idx = input_index[(media_root / ev.source_uri).resolve()]
                atempo = _atempo_filters(ev.speed)
                filter_parts.append(
                    f"[{in_idx}:a]"
                    f"atrim=start={ev.source_in_s:.6f}:end={ev.source_out_s:.6f},"
                    f"asetpts=PTS-STARTPTS,{atempo}"
                    f"atrim=duration={ev.duration_s:.6f},"
                    f"aresample=48000,aformat=channel_layouts=stereo[va{idx}]"
                )
            else:
                filter_parts.append(
                    f"anullsrc=r=48000:cl=stereo,atrim=duration={ev.duration_s:.6f},asetpts=PTS-STARTPTS[va{idx}]"
                )
        current_a = "va0"
        current_a_end = video_events[0].timeline_out_s
        for idx in range(1, len(video_events)):
            ev = video_events[idx]
            overlap = current_a_end - ev.timeline_in_s
            next_a = f"vaj{idx}"
            if overlap > EPSILON:
                match = TRANSITION.fullmatch(ev.transition_in)
                dur = float(match.group(2)) if match else overlap
                filter_parts.append(f"[{current_a}][va{idx}]acrossfade=d={dur:.6f}[{next_a}]")
            else:
                filter_parts.append(f"[{current_a}][va{idx}]concat=n=2:v=0:a=1[{next_a}]")
            current_a = next_a
            current_a_end = ev.timeline_out_s
        audio_mix_inputs.append(current_a)

    for idx, ev in enumerate(audio_events):
        in_idx = input_index[(media_root / ev.source_uri).resolve()]
        atempo = _atempo_filters(ev.speed)
        delay_ms = max(0, int(round(ev.timeline_in_s * 1000)))
        filter_parts.append(
            f"[{in_idx}:a]"
            f"atrim=start={ev.source_in_s:.6f}:end={ev.source_out_s:.6f},"
            f"asetpts=PTS-STARTPTS,{atempo}"
            f"atrim=duration={ev.duration_s:.6f},"
            f"aresample=48000,aformat=channel_layouts=stereo,"
            f"adelay={delay_ms}|{delay_ms}[ea{idx}]"
        )
        audio_mix_inputs.append(f"ea{idx}")

    has_output_audio = bool(audio_mix_inputs)
    if len(audio_mix_inputs) == 1:
        filter_parts.append(f"[{audio_mix_inputs[0]}]anull[aout]")
    elif len(audio_mix_inputs) > 1:
        joined = "".join(f"[{label}]" for label in audio_mix_inputs)
        filter_parts.append(f"{joined}amix=inputs={len(audio_mix_inputs)}:duration=longest:normalize=0[aout]")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-y", "-v", "error"]
    for src in input_paths:
        cmd.extend(["-i", str(src)])
    cmd.extend([
        "-filter_complex",
        ";".join(filter_parts),
        "-map",
        "[vout]",
    ])
    if has_output_audio:
        cmd.extend(["-map", "[aout]", "-c:a", "aac", "-b:a", "192k"])
    cmd.extend([
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "20",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(output_path),
    ])

    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg failed ({result.returncode}): {result.stderr.strip()}")
    return output_path


def seconds_to_timecode(seconds: float, fps: float) -> str:
    """Convert seconds to SMPTE timecode (drop-frame ';' for 29.97, non-drop ':' otherwise)."""
    is_drop = abs(fps - 29.97) < 0.01
    if is_drop:
        nominal = 30
        total_frames = max(0, int(round(seconds * (30000.0 / 1001.0))))
        # Standard SMPTE 29.97 drop-frame conversion: drop 2 frames every minute except every 10th.
        d = total_frames // 17982
        m = total_frames % 17982
        extra = 2 * ((m - 2) // 1798) if m >= 2 else 0
        frame_num = total_frames + 18 * d + extra
        ff = frame_num % nominal
        total_sec = frame_num // nominal
        ss = total_sec % 60
        mm = (total_sec // 60) % 60
        hh = total_sec // 3600
        return f"{hh:02d}:{mm:02d}:{ss:02d};{ff:02d}"
    nominal = max(1, int(round(fps)))
    total_frames = max(0, int(round(seconds * fps)))
    ff = total_frames % nominal
    total_sec = total_frames // nominal
    ss = total_sec % 60
    mm = (total_sec // 60) % 60
    hh = total_sec // 3600
    return f"{hh:02d}:{mm:02d}:{ss:02d}:{ff:02d}"


def _reel_name(source_uri: str, fallback_idx: int) -> str:
    stem = Path(source_uri).stem
    cleaned = re.sub(r"[^A-Za-z0-9]", "", stem).upper()
    if not cleaned:
        cleaned = f"REEL{fallback_idx:03d}"
    return cleaned[:8]


def export_cmx3600_edl(
    events: list[TimelineEvent],
    output_path: Path,
    *,
    title: str,
    fps: float = 24.0,
) -> Path:
    is_drop = abs(fps - 29.97) < 0.01
    fcm = "DROP FRAME" if is_drop else "NON-DROP FRAME"
    safe_title = re.sub(r"[\r\n]+", " ", title).strip() or "DRAMAKE_ROUGHCUT"

    video_events = sorted(
        (ev for ev in events if ev.track_type == "video" and ev.track_id == "main"),
        key=lambda ev: ev.timeline_in_s,
    )
    audio_events = sorted(
        (ev for ev in events if ev.track_type in AUDIO_TRACK_TYPES),
        key=lambda ev: ev.timeline_in_s,
    )

    lines = [
        f"TITLE: {safe_title}",
        f"FCM: {fcm}",
        "",
    ]

    edit_num = 1
    for idx, ev in enumerate(video_events):
        reel = _reel_name(ev.source_uri, idx + 1)
        rec_in = ev.timeline_in_s
        rec_out = ev.timeline_out_s
        src_in = ev.source_in_s
        src_out = ev.source_out_s

        # For CMX3600 dissolves, clip A ends at the dissolve start (clip B timeline_in_s).
        if idx + 1 < len(video_events):
            nxt = video_events[idx + 1]
            if ev.timeline_out_s - nxt.timeline_in_s > EPSILON:
                rec_out = nxt.timeline_in_s
                src_out = src_in + (rec_out - rec_in) * ev.speed

        trans_match = TRANSITION.fullmatch(ev.transition_in)
        if idx > 0 and trans_match and video_events[idx - 1].timeline_out_s - ev.timeline_in_s > EPSILON:
            dissolve_frames = max(1, int(round(float(trans_match.group(2)) * fps)))
            trans_field = f"D    {dissolve_frames:03d}"
        else:
            trans_field = "C       "

        lines.append(
            f"{edit_num:03d}  {reel:<8} {'V':<5} {trans_field} "
            f"{seconds_to_timecode(src_in, fps)} {seconds_to_timecode(src_out, fps)} "
            f"{seconds_to_timecode(rec_in, fps)} {seconds_to_timecode(rec_out, fps)}"
        )
        if abs(ev.speed - 1.0) > 1e-4:
            effective_fps = fps * ev.speed
            lines.append(
                f"M2   {reel:<8} {effective_fps:05.1f}                {seconds_to_timecode(src_in, fps)}"
            )
        lines.append(f"* FROM CLIP NAME: {ev.source_uri}")
        lines.append(
            f"* COMMENT: event_id={ev.event_id} block_id={ev.block_id or '-'} "
            f"speed={ev.speed:g} qa_status={ev.qa_status}"
        )
        lines.append("")
        edit_num += 1

    for idx, ev in enumerate(audio_events, 1):
        reel = _reel_name(ev.source_uri, idx)
        lines.append(
            f"{edit_num:03d}  {reel:<8} {'A':<5} {'C       '} "
            f"{seconds_to_timecode(ev.source_in_s, fps)} {seconds_to_timecode(ev.source_out_s, fps)} "
            f"{seconds_to_timecode(ev.timeline_in_s, fps)} {seconds_to_timecode(ev.timeline_out_s, fps)}"
        )
        if abs(ev.speed - 1.0) > 1e-4:
            lines.append(
                f"M2   {reel:<8} {fps * ev.speed:05.1f}                {seconds_to_timecode(ev.source_in_s, fps)}"
            )
        lines.append(f"* FROM CLIP NAME: {ev.source_uri}")
        lines.append(
            f"* COMMENT: event_id={ev.event_id} track={ev.track_type}/{ev.track_id} qa_status={ev.qa_status}"
        )
        lines.append("")
        edit_num += 1

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines), encoding="utf-8")
    return output_path


def _us(seconds: float) -> int:
    return int(round(seconds * 1_000_000))


def _stable_uuid(seed: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"dramake:{seed}")).upper()


def export_jianying_draft(
    events: list[TimelineEvent],
    media_root: Path,
    output_dir: Path,
    *,
    title: str,
    fps: float = 24.0,
    subtitles: list[SubtitleCue] | None = None,
    probe_cache: dict[Path, dict[str, object]] | None = None,
) -> Path:
    cache = probe_cache if probe_cache is not None else {}
    output_dir.mkdir(parents=True, exist_ok=True)

    video_events = sorted(
        (ev for ev in events if ev.track_type == "video"),
        key=lambda ev: (0 if ev.track_id == "main" else 1, ev.track_id, ev.timeline_in_s),
    )
    audio_events = sorted(
        (ev for ev in events if ev.track_type in AUDIO_TRACK_TYPES),
        key=lambda ev: (ev.track_type, ev.track_id, ev.timeline_in_s),
    )
    cues = subtitles or []

    total_duration_s = max(
        [ev.timeline_out_s for ev in events] + ([cue.end_s for cue in cues] if cues else [0.0])
    )
    total_duration_us = _us(total_duration_s)

    first_info = probe_media((media_root / video_events[0].source_uri).resolve(), cache)
    canvas_w = int(first_info["width"]) if first_info else 1080
    canvas_h = int(first_info["height"]) if first_info else 1920

    draft_id = _stable_uuid(f"draft:{title}:{total_duration_us}")
    materials_videos: list[dict[str, object]] = []
    materials_audios: list[dict[str, object]] = []
    materials_texts: list[dict[str, object]] = []
    materials_speeds: list[dict[str, object]] = []
    materials_transitions: list[dict[str, object]] = []

    video_tracks_map: dict[str, list[dict[str, object]]] = defaultdict(list)
    for idx, ev in enumerate(video_events):
        src_path = (media_root / ev.source_uri).resolve()
        info = probe_media(src_path, cache)
        mat_id = _stable_uuid(f"vmat:{ev.event_id}:{idx}")
        speed_id = _stable_uuid(f"vspeed:{ev.event_id}:{idx}")
        seg_id = _stable_uuid(f"vseg:{ev.event_id}:{idx}")
        src_total_s = float(info["duration_s"]) if info and float(info["duration_s"]) > 0 else ev.source_out_s

        materials_videos.append({
            "id": mat_id,
            "material_id": mat_id,
            "material_name": Path(ev.source_uri).name,
            "path": str(src_path),
            "type": "video",
            "duration": _us(src_total_s),
            "width": int(info["width"]) if info else canvas_w,
            "height": int(info["height"]) if info else canvas_h,
            "has_audio": bool(info["has_audio"]) if info else False,
        })
        materials_speeds.append({
            "id": speed_id,
            "mode": 0,
            "speed": ev.speed,
            "type": "speed",
        })
        extra_refs = [speed_id]
        trans_out_match = TRANSITION.fullmatch(ev.transition_out)
        if trans_out_match:
            trans_id = _stable_uuid(f"vtrans:{ev.event_id}:{idx}")
            materials_transitions.append({
                "id": trans_id,
                "name": "Dissolve",
                "duration": _us(float(trans_out_match.group(2))),
                "is_overlap": True,
                "type": "transition",
            })
            extra_refs.append(trans_id)

        video_tracks_map[ev.track_id].append({
            "id": seg_id,
            "material_id": mat_id,
            "source_timerange": {"start": _us(ev.source_in_s), "duration": _us(ev.source_duration_s)},
            "target_timerange": {"start": _us(ev.timeline_in_s), "duration": _us(ev.duration_s)},
            "speed": ev.speed,
            "volume": 0.0 if ev.audio_route in {"mute", "none", "off"} else 1.0,
            "visible": True,
            "extra_material_refs": extra_refs,
            "clip": {
                "alpha": 1.0,
                "flip": {"horizontal": False, "vertical": False},
                "rotation": 0.0,
                "scale": {"x": 1.0, "y": 1.0},
                "transform": {"x": 0.0, "y": 0.0},
            },
            "dramake_event_id": ev.event_id,
        })

    audio_tracks_map: dict[str, list[dict[str, object]]] = defaultdict(list)
    for idx, ev in enumerate(audio_events):
        src_path = (media_root / ev.source_uri).resolve()
        info = probe_media(src_path, cache)
        mat_id = _stable_uuid(f"amat:{ev.event_id}:{idx}")
        speed_id = _stable_uuid(f"aspeed:{ev.event_id}:{idx}")
        seg_id = _stable_uuid(f"aseg:{ev.event_id}:{idx}")
        src_total_s = float(info["duration_s"]) if info and float(info["duration_s"]) > 0 else ev.source_out_s

        materials_audios.append({
            "id": mat_id,
            "name": Path(ev.source_uri).name,
            "path": str(src_path),
            "type": ev.track_type,
            "duration": _us(src_total_s),
        })
        materials_speeds.append({
            "id": speed_id,
            "mode": 0,
            "speed": ev.speed,
            "type": "speed",
        })
        audio_tracks_map[f"{ev.track_type}:{ev.track_id}"].append({
            "id": seg_id,
            "material_id": mat_id,
            "source_timerange": {"start": _us(ev.source_in_s), "duration": _us(ev.source_duration_s)},
            "target_timerange": {"start": _us(ev.timeline_in_s), "duration": _us(ev.duration_s)},
            "speed": ev.speed,
            "volume": 1.0,
            "extra_material_refs": [speed_id],
            "dramake_event_id": ev.event_id,
        })

    tracks: list[dict[str, object]] = []
    for track_id, segs in video_tracks_map.items():
        tracks.append({
            "id": _stable_uuid(f"vtrack:{track_id}"),
            "name": f"video/{track_id}",
            "type": "video",
            "attribute": 0,
            "flag": 0,
            "segments": segs,
        })
    for track_key, segs in audio_tracks_map.items():
        tracks.append({
            "id": _stable_uuid(f"atrack:{track_key}"),
            "name": track_key,
            "type": "audio",
            "attribute": 0,
            "flag": 0,
            "segments": segs,
        })

    if cues:
        text_segments: list[dict[str, object]] = []
        for cue in cues:
            mat_id = _stable_uuid(f"tmat:{cue.index}:{cue.start_s}")
            seg_id = _stable_uuid(f"tseg:{cue.index}:{cue.start_s}")
            text_payload = json.dumps(
                {
                    "text": cue.text,
                    "styles": [
                        {
                            "fill": {"content": {"solid": {"color": [1.0, 1.0, 1.0]}}},
                            "range": [0, len(cue.text)],
                            "size": 8.0,
                        }
                    ],
                },
                ensure_ascii=False,
            )
            materials_texts.append({
                "id": mat_id,
                "type": "subtitle",
                "content": text_payload,
                "font_size": 8.0,
            })
            text_segments.append({
                "id": seg_id,
                "material_id": mat_id,
                "target_timerange": {"start": _us(cue.start_s), "duration": _us(cue.end_s - cue.start_s)},
                "visible": True,
            })
        tracks.append({
            "id": _stable_uuid("ttrack:subtitles"),
            "name": "subtitles",
            "type": "text",
            "attribute": 0,
            "flag": 0,
            "segments": text_segments,
        })

    draft_content = {
        "id": draft_id,
        "name": title,
        "version": 360000,
        "new_version": "110.0.0",
        "fps": fps,
        "duration": total_duration_us,
        "canvas_config": {
            "width": canvas_w,
            "height": canvas_h,
            "ratio": "original",
        },
        "materials": {
            "videos": materials_videos,
            "audios": materials_audios,
            "texts": materials_texts,
            "speeds": materials_speeds,
            "transitions": materials_transitions,
            "canvases": [],
            "sound_channel_mappings": [],
            "vocal_separations": [],
        },
        "tracks": tracks,
    }

    now_us = int(time.time() * 1_000_000)
    draft_meta_info = {
        "draft_id": draft_id,
        "draft_name": title,
        "draft_fold_path": str(output_dir.resolve()),
        "draft_root_path": str(output_dir.resolve().parent),
        "tm_draft_create": now_us,
        "tm_draft_modified": now_us,
        "tm_duration": total_duration_us,
        "draft_removable_storage_device": "",
        "draft_materials": [
            {"type": 0, "value": [{"id": m["id"], "file_Path": m["path"], "duration": m["duration"]} for m in materials_videos]},
            {"type": 1, "value": [{"id": m["id"], "file_Path": m["path"], "duration": m["duration"]} for m in materials_audios]},
            {"type": 2, "value": [{"id": m["id"], "type": m["type"]} for m in materials_texts]},
        ],
    }

    (output_dir / "draft_content.json").write_text(
        json.dumps(draft_content, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (output_dir / "draft_meta_info.json").write_text(
        json.dumps(draft_meta_info, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return output_dir


def _media_kind_for_uri(source_uri: str) -> str:
    return "image" if Path(source_uri).suffix.lower() in IMAGE_EXTENSIONS else "video"


def _shot_title_for_event(event: TimelineEvent, shot_plan: dict[str, list[dict[str, str]]]) -> str:
    rows = shot_plan.get(f"shot:{event.event_id}") or shot_plan.get(f"block:{event.block_id}") or []
    for row in rows:
        for key in ("directorial_intention", "subject_action", "narrative_job"):
            val = (row.get(key) or "").strip()
            if val:
                return val
    if event.provenance_note:
        return event.provenance_note
    if event.accepted_range_id and ":" in event.accepted_range_id:
        label = event.accepted_range_id.split(":", 1)[1].strip()
        if label:
            return f"{event.event_id} · {label}"
    if event.block_id:
        return f"{event.event_id} ({event.block_id})"
    return event.event_id


def _manifest_track_kind(track_type: str, track_id: str) -> str:
    tt = track_type.strip().lower()
    if tt == "video":
        return "video" if track_id == "main" else "overlay"
    if tt in AUDIO_TRACK_TYPES:
        return "audio"
    if tt in {"caption", "subtitle"}:
        return "subtitle"
    if tt in OVERLAY_TRACK_TYPES:
        return "overlay"
    return "overlay"


def _serialize_aux_event(ev: TimelineEvent) -> dict[str, object]:
    return {
        "id": ev.event_id,
        "track_type": ev.track_type,
        "track_id": ev.track_id,
        "block_id": ev.block_id,
        "job_id": ev.job_id,
        "source_uri": ev.source_uri,
        "source_in_s": round(ev.source_in_s, 6),
        "source_out_s": round(ev.source_out_s, 6),
        "timeline_in_s": round(ev.timeline_in_s, 6),
        "timeline_out_s": round(ev.timeline_out_s, 6),
        "duration_s": round(ev.duration_s, 6),
        "speed": ev.speed,
        "transition_in": ev.transition_in,
        "transition_out": ev.transition_out,
        "audio_route": ev.audio_route,
        "qa_status": ev.qa_status,
        "provenance_note": ev.provenance_note,
    }


def build_shot_manifest(
    events: list[TimelineEvent],
    media_root: Path,
    *,
    title: str,
    project_id: str | None = None,
    revision: str = "r1",
    fps: float = 24.0,
    aspect_ratio: str | None = None,
    shot_plan: dict[str, list[dict[str, str]]] | None = None,
    subtitles: list[SubtitleCue] | None = None,
    probe_cache: dict[Path, dict[str, object]] | None = None,
    deliverables: dict[str, object] | None = None,
) -> dict[str, object]:
    cache = probe_cache if probe_cache is not None else {}
    cues = subtitles if subtitles is not None else timeline_dialogues(events)
    plan = shot_plan or {}

    primary_video = sorted(
        (ev for ev in events if ev.track_type == "video" and ev.track_id == "main"),
        key=lambda ev: ev.timeline_in_s,
    )
    total_duration_s = round(max(ev.timeline_out_s for ev in events), 6)
    dialogues, projections = project_dialogues(
        primary_video, cues, project_id=project_id or title,
        revision=revision, fps=fps, duration_s=total_duration_s,
    )
    if dialogues["fps"]["den"] == 1001:
        fps = dialogues["fps"]["num"] / 1001
    resolved_aspect = aspect_ratio
    width, height = 1080, 1920
    if primary_video:
        info = probe_media((media_root / primary_video[0].source_uri).resolve(), cache)
        if info:
            width = int(info["width"])
            height = int(info["height"])
            if not resolved_aspect:
                resolved_aspect = str(info["aspect_ratio"])
    if not resolved_aspect:
        resolved_aspect = "9:16"
    if not re.fullmatch(r"[1-9]\d*:[1-9]\d*", resolved_aspect):
        raise ValueError("Expected an aspect ratio like 9:16")

    tracks_summary: list[dict[str, object]] = []
    audio_events_out: list[dict[str, object]] = []
    grouped: dict[tuple[str, str], list[TimelineEvent]] = defaultdict(list)
    for ev in events:
        grouped[(ev.track_type, ev.track_id)].append(ev)

    for (track_type, track_id), items in grouped.items():
        items_sorted = sorted(items, key=lambda item: item.timeline_in_s)
        kind = _manifest_track_kind(track_type, track_id)
        if kind == "video" and track_id == "main":
            tid = "v1"
            label = "Main Video"
        elif kind == "audio":
            tid = f"audio:{track_type}:{track_id}"
            label = f"Audio · {track_type}/{track_id}"
        elif kind == "subtitle":
            tid = f"subtitle:{track_type}:{track_id}"
            label = f"Subtitles ({track_id})"
        else:
            tid = f"overlay:{track_type}:{track_id}"
            label = f"Overlay · {track_type}/{track_id}"

        track_entry: dict[str, object] = {
            "id": tid,
            "kind": kind,
            "label": label,
            "name": label,
            "event_count": len(items_sorted),
            "duration_s": round(max(item.timeline_out_s for item in items_sorted), 6),
        }
        if kind == "audio":
            serialized = [_serialize_aux_event(item) for item in items_sorted]
            track_entry["track_type"] = track_type
            track_entry["events"] = serialized
            audio_events_out.extend(serialized)
        elif kind == "overlay":
            track_entry["track_type"] = track_type
            track_entry["events"] = [_serialize_aux_event(item) for item in items_sorted]
        tracks_summary.append(track_entry)

    if cues:
        tracks_summary.append({
            "id": "subtitle:main",
            "kind": "subtitle",
            "label": "Subtitles",
            "name": "Subtitles",
            "event_count": len(cues),
            "duration_s": round(max(cue.end_s for cue in cues), 6),
            "events": [
                {
                    "index": cue.index,
                    "dialogue_id": record["dialogueId"],
                    "speaker_id": record["speaker"],
                    "start_s": round(cue.start_s, 6),
                    "end_s": round(cue.end_s, 6),
                    "text": cue.text,
                }
                for cue, record in zip(cues, dialogues["cues"])
            ],
        })

    # Unified v1.0 contract: shots[] contains ONLY primary visual shots (never audio/subtitle rows).
    shots: list[dict[str, object]] = []
    shot_meta: dict[str, dict[str, object]] = {}
    blocks_seen: dict[str, dict[str, object]] = {}

    for idx, ev in enumerate(primary_video):
        overlapping_subs = projections[ev.event_id]
        prompt_text = _prompt_for_event(ev, plan)
        shot_title = _shot_title_for_event(ev, plan)
        hook_text = (overlapping_subs[0]["text"] if idx == 0 and overlapping_subs else None)
        shots.append({
            "id": ev.event_id,
            "track_id": "v1",
            "title": shot_title,
            "media_kind": _media_kind_for_uri(ev.source_uri),
            "source_uri": ev.source_uri,
            "source_in_s": round(ev.source_in_s, 6),
            "source_out_s": round(ev.source_out_s, 6),
            "timeline_in_s": round(ev.timeline_in_s, 6),
            "timeline_out_s": round(ev.timeline_out_s, 6),
            "duration_s": round(ev.duration_s, 6),
            "speed": ev.speed,
            "transition_in": ev.transition_in,
            "transition_out": ev.transition_out,
            "prompt": prompt_text,
            "hook": hook_text,
            "score": None,
            "subtitles": overlapping_subs,
        })
        shot_meta[ev.event_id] = {
            "block_id": ev.block_id,
            "job_id": ev.job_id,
            "track_type": ev.track_type,
            "track_id": ev.track_id,
            "frame_transform": ev.frame_transform,
            "audio_route": ev.audio_route,
            "caption_id": ev.caption_id,
            "title_layer_id": ev.title_layer_id,
            "grade_id": ev.grade_id,
            "accepted_range_id": ev.accepted_range_id,
            "provenance_note": ev.provenance_note,
            "qa_status": ev.qa_status,
        }
        if ev.block_id:
            entry = blocks_seen.setdefault(
                ev.block_id,
                {
                    "block_id": ev.block_id,
                    "job_ids": [],
                    "shot_ids": [],
                    "qa_statuses": [],
                },
            )
            if ev.job_id and ev.job_id not in entry["job_ids"]:
                entry["job_ids"].append(ev.job_id)
            entry["shot_ids"].append(ev.event_id)
            if ev.qa_status and ev.qa_status not in entry["qa_statuses"]:
                entry["qa_statuses"].append(ev.qa_status)

    if len(tracks_summary) > 256 or len(shots) > 100000:
        raise ValueError("Too many tracks or shots for shot-manifest 1.0")
    track_ids = {track["id"] for track in tracks_summary}
    if len(track_ids) != len(tracks_summary) or any(
            not re.fullmatch(r"[^\x00-\x1f\x7f]{1,160}", tid) for tid in track_ids):
        raise ValueError("Duplicate or invalid manifest track ID")
    return {
        "schema_version": "1.0",
        "source_tool": "dramake",
        "project_id": dialogues["projectId"],
        "dialogues": dialogues,
        "title": title,
        "fps": fps,
        "aspect_ratio": resolved_aspect,
        "duration_s": total_duration_s,
        "tracks": tracks_summary,
        "shots": shots,
        "audio_events": audio_events_out,
        "extensions": {
            "dramake": {
                "schema_profile": "director-handoff-v1",
                "resolution": {"width": width, "height": height},
                "blocks": list(blocks_seen.values()),
                "shot_metadata": shot_meta,
                "deliverables": dict(deliverables) if deliverables else {},
            }
        },
    }


def export_shot_manifest(
    events: list[TimelineEvent],
    media_root: Path,
    output_path: Path,
    *,
    title: str,
    project_id: str | None = None,
    revision: str = "r1",
    output_dialogues: Path | None = None,
    fps: float = 24.0,
    aspect_ratio: str | None = None,
    shot_plan: dict[str, list[dict[str, str]]] | None = None,
    subtitles: list[SubtitleCue] | None = None,
    probe_cache: dict[Path, dict[str, object]] | None = None,
    deliverables: dict[str, object] | None = None,
) -> Path:
    manifest = build_shot_manifest(
        events,
        media_root,
        title=title,
        project_id=project_id,
        revision=revision,
        fps=fps,
        aspect_ratio=aspect_ratio,
        shot_plan=shot_plan,
        subtitles=subtitles,
        probe_cache=probe_cache,
        deliverables=deliverables,
    )
    sidecar = output_dialogues or output_path.with_name("dialogues.v1.json")
    if sidecar.resolve() == output_path.resolve():
        raise ValueError("Use separate paths for the manifest and dialogues")
    write_json(sidecar, manifest["dialogues"])
    write_json(output_path, manifest)
    return output_path


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


def _format_runtime(seconds: float) -> str:
    ms = int(round((seconds - math.floor(seconds)) * 1000))
    total = int(math.floor(seconds))
    if ms == 1000:
        total += 1
        ms = 0
    hh = total // 3600
    mm = (total % 3600) // 60
    ss = total % 60
    return f"{hh:02d}:{mm:02d}:{ss:02d}.{ms:03d}"


def _aspect_css(aspect_ratio: str) -> tuple[str, bool]:
    parts = aspect_ratio.split(":")
    if len(parts) == 2:
        try:
            w, h = float(parts[0]), float(parts[1])
            if w > 0 and h > 0:
                return f"{w:g} / {h:g}", (h > w)
        except ValueError:
            pass
    return "9 / 16", True


def export_html_board(
    events: list[TimelineEvent],
    media_root: Path,
    output_path: Path,
    *,
    title: str,
    fps: float = 24.0,
    aspect_ratio: str | None = None,
    shot_plan: dict[str, list[dict[str, str]]] | None = None,
    subtitles: list[SubtitleCue] | None = None,
    probe_cache: dict[Path, dict[str, object]] | None = None,
    video_src: str | None = None,
    deliverables: dict[str, object] | None = None,
    manifest: dict[str, object] | None = None,
) -> Path:
    manifest = manifest or build_shot_manifest(
        events,
        media_root,
        title=title,
        fps=fps,
        aspect_ratio=aspect_ratio,
        shot_plan=shot_plan,
        subtitles=subtitles,
        probe_cache=probe_cache,
        deliverables=deliverables,
    )
    shots = manifest["shots"]
    audio_events = manifest["audio_events"]
    dramake_ext = manifest["extensions"]["dramake"]
    shot_meta = dramake_ext["shot_metadata"]
    total_s = max(float(manifest["duration_s"]), 0.001)
    safe_json = (
        json.dumps(manifest, ensure_ascii=False)
        .replace("</", "<\\/")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )

    resolved_video_src = (video_src or "").strip()
    if resolved_video_src.lower().startswith(("http://", "https://", "javascript:", "vbscript:")):
        resolved_video_src = ""

    qa_counts: dict[str, int] = defaultdict(int)
    for shot in shots:
        meta = shot_meta.get(str(shot["id"]), {})
        qa_counts[str(meta.get("qa_status") or "pending").lower()] += 1
    qa_summary = " · ".join(f"{html.escape(k)}: {v}" for k, v in sorted(qa_counts.items()))

    aspect_css, is_portrait = _aspect_css(str(manifest["aspect_ratio"]))
    default_zone = "douyin" if is_portrait else "off"

    # Build static timeline lanes (video + audio + subtitles) so the board is rich even without JS.
    lanes_html: list[str] = []
    video_bars: list[str] = []
    for shot in shots:
        meta = shot_meta.get(str(shot["id"]), {})
        status_cls = re.sub(r"[^a-z0-9_-]", "", str(meta.get("qa_status") or "pending").lower()) or "pending"
        left_pct = (float(shot["timeline_in_s"]) / total_s) * 100.0
        width_pct = max(2.5, (float(shot["duration_s"]) / total_s) * 100.0)
        has_dissolve = "dissolve" in str(shot["transition_in"]) or "dissolve" in str(shot["transition_out"])
        video_bars.append(
            f'<button type="button" class="clip clip-{status_cls}" '
            f'data-shot-id="{html.escape(str(shot["id"]))}" '
            f'data-start="{float(shot["timeline_in_s"]):.6f}" '
            f'style="left:{left_pct:.3f}%;width:{width_pct:.3f}%" '
            f'title="{html.escape(str(shot["id"]))} ({shot["timeline_in_s"]}s-{shot["timeline_out_s"]}s)">'
            f'<span class="clip-id">{html.escape(str(shot["id"]))}</span>'
            f'<span class="clip-dur">{float(shot["duration_s"]):.2f}s'
            f'{" · dissolve" if has_dissolve else ""}</span>'
            f"</button>"
        )
    lanes_html.append(
        f'<div class="lane">'
        f'<div class="lane-label">video/main</div>'
        f'<div class="lane-track">{"".join(video_bars)}</div>'
        f"</div>"
    )

    audio_by_lane: dict[str, list[dict[str, object]]] = defaultdict(list)
    for aev in audio_events:
        audio_by_lane[f"{aev['track_type']}/{aev['track_id']}"].append(aev)
    for lane_name, lane_items in audio_by_lane.items():
        bars: list[str] = []
        for item in lane_items:
            left_pct = (float(item["timeline_in_s"]) / total_s) * 100.0
            width_pct = max(2.5, (float(item["duration_s"]) / total_s) * 100.0)
            bars.append(
                f'<button type="button" class="clip clip-audio" '
                f'data-start="{float(item["timeline_in_s"]):.6f}" '
                f'style="left:{left_pct:.3f}%;width:{width_pct:.3f}%" '
                f'title="{html.escape(str(item["id"]))} · {html.escape(str(item["source_uri"]))}">'
                f'<span class="clip-id">{html.escape(str(item["id"]))}</span>'
                f'<span class="clip-dur">{float(item["duration_s"]):.2f}s</span>'
                f"</button>"
            )
        lanes_html.append(
            f'<div class="lane">'
            f'<div class="lane-label">{html.escape(lane_name)}</div>'
            f'<div class="lane-track">{"".join(bars)}</div>'
            f"</div>"
        )

    if subtitles:
        sub_bars: list[str] = []
        for cue in subtitles:
            left_pct = (cue.start_s / total_s) * 100.0
            width_pct = max(2.5, ((cue.end_s - cue.start_s) / total_s) * 100.0)
            sub_bars.append(
                f'<button type="button" class="clip clip-sub" '
                f'data-start="{cue.start_s:.6f}" '
                f'style="left:{left_pct:.3f}%;width:{width_pct:.3f}%" '
                f'title="{html.escape(cue.text)}">'
                f'<span class="clip-id">#{cue.index}</span>'
                f'<span class="clip-dur">{html.escape(cue.text[:28])}</span>'
                f"</button>"
            )
        lanes_html.append(
            f'<div class="lane">'
            f'<div class="lane-label">subtitle/main</div>'
            f'<div class="lane-track">{"".join(sub_bars)}</div>'
            f"</div>"
        )

    cards_html: list[str] = []
    for shot in shots:
        sid = str(shot["id"])
        meta = shot_meta.get(sid, {})
        status = str(meta.get("qa_status") or "pending")
        status_cls = re.sub(r"[^a-z0-9_-]", "", status.lower()) or "pending"
        block_id = str(meta.get("block_id") or "")
        accepted_range = str(meta.get("accepted_range_id") or "—")
        subs_text = " / ".join(s["text"] for s in shot["subtitles"])
        cards_html.append(
            f'<article class="card" data-shot-id="{html.escape(sid)}" '
            f'data-start="{float(shot["timeline_in_s"]):.6f}" '
            f'data-track="video" data-qa="{html.escape(status.lower())}">'
            f'<header class="card-head">'
            f'<div class="card-title-row">'
            f'<strong>{html.escape(sid)}</strong> '
            f'<span class="muted">{html.escape(str(shot["media_kind"]))}'
            f'{(" · " + html.escape(block_id)) if block_id else ""}</span>'
            f'</div>'
            f'<div class="card-actions-inline">'
            f'<button type="button" class="mini-btn seek-btn" data-seek="{float(shot["timeline_in_s"]):.6f}">▶ {float(shot["timeline_in_s"]):.2f}s</button>'
            f'<span class="badge badge-{status_cls}">{html.escape(status)}</span>'
            f'</div>'
            f"</header>"
            f'<div class="shot-title">{html.escape(str(shot["title"]))}</div>'
            f'<dl class="meta">'
            f"<div><dt>Timeline</dt><dd>{float(shot['timeline_in_s']):.3f}s → {float(shot['timeline_out_s']):.3f}s "
            f"({float(shot['duration_s']):.3f}s)</dd></div>"
            f"<div><dt>Source</dt><dd>{html.escape(str(shot['source_uri']))} "
            f"[{float(shot['source_in_s']):.3f}s–{float(shot['source_out_s']):.3f}s @ {shot['speed']}x]</dd></div>"
            f"<div><dt>Transitions</dt><dd>{html.escape(str(shot['transition_in']))} → "
            f"{html.escape(str(shot['transition_out']))}</dd></div>"
            f"<div><dt>Accepted Range</dt><dd>{html.escape(accepted_range)}</dd></div>"
            f"</dl>"
            + (f'<p class="prompt"><strong>Prompt / Notes:</strong> {html.escape(str(shot["prompt"]))}</p>' if shot["prompt"] else "")
            + (f'<p class="subs"><strong>Subtitles:</strong> {html.escape(subs_text)}</p>' if subs_text else "")
            + f'<div class="rev-box" data-rev-shot="{html.escape(sid)}">'
            f'<div class="rev-row">'
            f'<button type="button" class="rev-state active" data-state="keep">Keep</button>'
            f'<button type="button" class="rev-state" data-state="revise">Revise</button>'
            f'<button type="button" class="rev-state" data-state="retake">Retake</button>'
            f'<button type="button" class="tag-chip" data-tag="Cut timing">Cut</button>'
            f'<button type="button" class="tag-chip" data-tag="Identity/prop drift">Identity</button>'
            f'<button type="button" class="tag-chip" data-tag="Physics/contact">Physics</button>'
            f'<button type="button" class="tag-chip" data-tag="Audio/lip-sync">Audio</button>'
            f'<button type="button" class="tag-chip" data-tag="Subtitle/safe-zone">Safe Zone</button>'
            f'</div>'
            f'<input type="text" class="rev-note" placeholder="Director note for {html.escape(sid)} (e.g. tighten cut by 0.4s / fix wax seal glare)...">'
            f'</div>'
            + "</article>"
        )

    video_block = (
        f'<video id="player" controls playsinline preload="metadata" src="{html.escape(resolved_video_src)}"></video>'
        if resolved_video_src
        else '<div class="video-placeholder">'
             '<div class="ph-icon">▶</div>'
             '<div class="ph-title">No roughcut.mp4 attached</div>'
             '<div class="ph-sub">Run with <code>--out-dir dist-review/</code> or <code>--output-mp4 roughcut.mp4</code> to play locally inside this phone frame.</div>'
             '</div>'
    )

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" href="data:,">
<title>{html.escape(title)} — Dramake Offline Review Board</title>
<style>
  :root {{
    --bg: #0a0c12; --panel: #121620; --panel-2: #181e2c; --line: rgba(255,255,255,0.09);
    --ink: #eef2f8; --muted: #94a3b8; --accent: #6366f1; --accent-2: #f97316;
    --ok: #22c55e; --warn: #f59e0b; --bad: #ef4444; --sub: #38bdf8;
    --mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    --sans: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Noto Sans SC", sans-serif;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: var(--sans); background: radial-gradient(circle at top right, #171b2d 0%, var(--bg) 52%); color: var(--ink); line-height: 1.45; min-height: 100vh; }}
  header.top {{ position: sticky; top: 0; z-index: 30; padding: 14px 22px; border-bottom: 1px solid var(--line); background: rgba(10,12,18,0.92); backdrop-filter: blur(10px); display: flex; flex-wrap: wrap; gap: 12px; justify-content: space-between; align-items: center; }}
  .brand {{ display: flex; align-items: center; gap: 11px; }}
  .brand-mark {{ width: 32px; height: 32px; border-radius: 9px; background: linear-gradient(135deg, #6366f1, #ec4899); display: grid; place-items: center; font-weight: 900; color: #fff; font-size: 13px; letter-spacing: -.02em; }}
  h1 {{ margin: 0; font-size: 1.05rem; letter-spacing: -.01em; }}
  .subhead {{ color: var(--muted); font-size: 0.78rem; margin-top: 2px; }}
  .stats {{ display: flex; flex-wrap: wrap; gap: 8px; font-size: 0.78rem; align-items: center; }}
  .pill {{ background: var(--panel-2); border: 1px solid var(--line); border-radius: 999px; padding: 4px 10px; }}
  .zone-bar {{ display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }}
  .zone-btn {{ appearance: none; border: 1px solid var(--line); background: var(--panel-2); color: var(--muted); padding: 5px 10px; border-radius: 999px; font-size: 0.75rem; font-weight: 600; cursor: pointer; }}
  .zone-btn:hover {{ color: var(--ink); border-color: rgba(255,255,255,0.24); }}
  .zone-btn.active {{ background: var(--accent); color: #fff; border-color: var(--accent); }}
  main {{ max-width: 1420px; margin: 0 auto; padding: 20px 22px 56px; display: grid; gap: 20px; }}
  .workspace {{ display: grid; grid-template-columns: 360px 1fr; gap: 20px; align-items: start; }}
  .stage-col {{ position: sticky; top: 82px; display: grid; gap: 14px; }}
  .phone-shell {{ background: #05060a; border: 2px solid #283044; border-radius: 34px; padding: 12px; box-shadow: 0 24px 60px rgba(0,0,0,0.55); max-width: 340px; width: 100%; margin: 0 auto; }}
  .phone-notch {{ width: 92px; height: 18px; background: #05060a; border-radius: 999px; margin: 0 auto 8px; border: 1px solid rgba(255,255,255,0.08); }}
  .phone-screen {{ position: relative; width: 100%; aspect-ratio: {aspect_css}; background: #000; border-radius: 22px; overflow: hidden; display: grid; place-items: center; }}
  .phone-screen video {{ width: 100%; height: 100%; object-fit: contain; display: block; background: #000; }}
  .video-placeholder {{ padding: 20px; text-align: center; color: var(--muted); font-size: 0.82rem; display: grid; gap: 8px; place-items: center; }}
  .ph-icon {{ width: 42px; height: 42px; border-radius: 50%; border: 1px solid var(--line); display: grid; place-items: center; color: var(--ink); }}
  .ph-title {{ color: var(--ink); font-weight: 700; }}
  .ph-sub code {{ font-family: var(--mono); color: #c7d2fe; }}
  .safe-overlay {{ position: absolute; inset: 0; pointer-events: none; display: none; }}
  .safe-overlay.on {{ display: block; }}
  .sz-mask {{ position: absolute; background: rgba(239,68,68,0.22); border-color: rgba(248,113,113,0.75); border-style: dashed; border-width: 0; font-size: 10px; font-weight: 700; color: rgba(254,226,226,0.92); display: flex; align-items: center; justify-content: center; letter-spacing: .04em; text-transform: uppercase; }}
  .sz-top {{ top: 0; left: 0; right: 0; border-bottom-width: 1px; }}
  .sz-bottom {{ bottom: 0; left: 0; right: 0; border-top-width: 1px; }}
  .sz-right {{ right: 0; border-left-width: 1px; writing-mode: vertical-rl; }}
  .sz-tag {{ position: absolute; top: 8px; left: 8px; background: rgba(10,12,18,0.82); border: 1px solid rgba(248,113,113,0.65); color: #fecaca; font-size: 10px; font-weight: 700; padding: 2px 7px; border-radius: 999px; }}
  .live-sub {{ position: absolute; left: 10px; right: 10px; bottom: 56px; text-align: center; pointer-events: none; }}
  .live-sub span {{ display: inline-block; background: rgba(5,6,10,0.78); color: #fff; padding: 4px 10px; border-radius: 7px; font-size: 0.8rem; line-height: 1.35; max-width: 96%; }}
  .live-sub:empty {{ display: none; }}
  .player-hud {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-top: 10px; padding: 0 4px; font-family: var(--mono); font-size: 0.75rem; color: var(--muted); }}
  .hud-shot {{ color: #c7d2fe; font-weight: 700; }}
  section.box {{ background: var(--panel); border: 1px solid var(--line); border-radius: 14px; padding: 16px; }}
  h2 {{ margin: 0 0 12px; font-size: 0.82rem; color: var(--muted); text-transform: uppercase; letter-spacing: .06em; display: flex; justify-content: space-between; align-items: center; gap: 8px; }}
  .timeline {{ display: grid; gap: 10px; }}
  .lane {{ display: grid; grid-template-columns: 118px 1fr; gap: 10px; align-items: center; }}
  .lane-label {{ font-size: 0.76rem; color: var(--muted); font-family: var(--mono); }}
  .lane-track {{ position: relative; height: 42px; background: var(--bg); border: 1px solid var(--line); border-radius: 8px; overflow: hidden; }}
  .clip {{ position: absolute; top: 4px; bottom: 4px; border-radius: 6px; border: 1px solid rgba(255,255,255,0.2); background: rgba(99,102,241,0.28); color: var(--ink); padding: 2px 6px; text-align: left; cursor: pointer; overflow: hidden; white-space: nowrap; text-overflow: ellipsis; font-size: 0.74rem; display: flex; flex-direction: column; justify-content: center; }}
  .clip-approved {{ background: rgba(34,197,94,0.22); border-color: rgba(34,197,94,0.58); }}
  .clip-rejected {{ background: rgba(239,68,68,0.24); border-color: rgba(239,68,68,0.62); }}
  .clip-audio {{ background: rgba(249,115,22,0.22); border-color: rgba(249,115,22,0.58); }}
  .clip-sub {{ background: rgba(56,189,248,0.2); border-color: rgba(56,189,248,0.55); }}
  .clip.active {{ outline: 2px solid #fff; z-index: 2; }}
  .clip-id {{ font-weight: 700; }}
  .clip-dur {{ font-size: 0.68rem; color: var(--muted); }}
  .controls {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 14px; }}
  .controls input, .controls select, .controls button {{ background: var(--panel-2); color: var(--ink); border: 1px solid var(--line); border-radius: 8px; padding: 7px 10px; font-size: 0.82rem; }}
  .controls input {{ flex: 1 1 200px; }}
  .controls button {{ cursor: pointer; font-weight: 600; }}
  .btn-primary {{ background: var(--accent) !important; border-color: var(--accent) !important; color: #fff !important; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(310px, 1fr)); gap: 14px; }}
  .card {{ background: var(--panel-2); border: 1px solid var(--line); border-radius: 12px; padding: 14px; display: grid; gap: 9px; transition: border-color .15s; }}
  .card.active {{ border-color: var(--accent); box-shadow: 0 0 0 1px var(--accent); }}
  .card.marked-revise {{ border-color: var(--warn); }}
  .card.marked-retake {{ border-color: var(--bad); }}
  .card.hidden {{ display: none; }}
  .card-head {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; }}
  .card-actions-inline {{ display: flex; align-items: center; gap: 6px; }}
  .mini-btn {{ appearance: none; border: 1px solid var(--line); background: var(--panel); color: var(--ink); border-radius: 999px; padding: 2px 8px; font-size: 0.72rem; font-family: var(--mono); cursor: pointer; }}
  .mini-btn:hover {{ border-color: var(--accent); }}
  .shot-title {{ font-size: 0.86rem; font-weight: 600; color: #f8fafc; }}
  .muted {{ color: var(--muted); font-size: 0.78rem; }}
  .badge {{ font-size: 0.7rem; font-weight: 700; padding: 2px 8px; border-radius: 999px; text-transform: uppercase; background: #334155; }}
  .badge-approved {{ background: rgba(34,197,94,0.2); color: #86efac; }}
  .badge-pending, .badge-planned {{ background: rgba(245,158,11,0.2); color: #fde68a; }}
  .badge-rejected {{ background: rgba(239,68,68,0.2); color: #fca5a5; }}
  dl.meta {{ margin: 0; display: grid; gap: 5px; font-size: 0.78rem; }}
  dl.meta div {{ display: grid; grid-template-columns: 102px 1fr; gap: 8px; }}
  dt {{ color: var(--muted); }}
  dd {{ margin: 0; word-break: break-word; font-family: var(--mono); font-size: 0.74rem; }}
  .prompt, .subs {{ margin: 0; font-size: 0.79rem; border-top: 1px solid var(--line); padding-top: 7px; }}
  .rev-box {{ border-top: 1px solid var(--line); padding-top: 9px; display: grid; gap: 7px; }}
  .rev-row {{ display: flex; flex-wrap: wrap; gap: 5px; }}
  .rev-state, .tag-chip {{ appearance: none; border: 1px solid var(--line); background: var(--panel); color: var(--muted); border-radius: 6px; padding: 3px 7px; font-size: 0.7rem; font-weight: 600; cursor: pointer; }}
  .rev-state.active[data-state="keep"] {{ background: rgba(34,197,94,0.18); border-color: var(--ok); color: #86efac; }}
  .rev-state.active[data-state="revise"] {{ background: rgba(245,158,11,0.2); border-color: var(--warn); color: #fde68a; }}
  .rev-state.active[data-state="retake"] {{ background: rgba(239,68,68,0.22); border-color: var(--bad); color: #fca5a5; }}
  .tag-chip.active {{ background: rgba(99,102,241,0.28); border-color: var(--accent); color: #e0e7ff; }}
  .rev-note {{ width: 100%; background: var(--bg); color: var(--ink); border: 1px solid var(--line); border-radius: 7px; padding: 6px 9px; font-size: 0.76rem; }}
  .agent-panel {{ display: grid; gap: 10px; }}
  .agent-prompt {{ width: 100%; min-height: 128px; resize: vertical; background: var(--bg); color: #dbeafe; border: 1px solid var(--line); border-radius: 10px; padding: 10px 12px; font-family: var(--mono); font-size: 0.75rem; line-height: 1.5; }}
  .agent-bar {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; justify-content: space-between; }}
  .copy-btn {{ appearance: none; border: 0; border-radius: 9px; padding: 9px 14px; font-size: 0.82rem; font-weight: 700; cursor: pointer; background: linear-gradient(135deg, #6366f1, #ec4899); color: #fff; }}
  .copy-btn:hover {{ filter: brightness(1.08); }}
  .copy-status {{ font-size: 0.78rem; color: #86efac; min-height: 1.1em; }}
  @media (max-width: 980px) {{ .workspace {{ grid-template-columns: 1fr; }} .stage-col {{ position: static; }} }}
  @media (max-width: 720px) {{ .lane {{ grid-template-columns: 1fr; }} }}
</style>
</head>
<body>
<header class="top">
  <div class="brand">
    <div class="brand-mark">DM</div>
    <div>
      <h1>{html.escape(title)} — Offline Review Board</h1>
      <div class="subhead">Dramake Timeline Review · {len(shots)} shot(s) · {len(audio_events)} audio event(s) · {qa_summary}</div>
    </div>
  </div>
  <div class="stats">
    <span class="pill">Runtime: <strong>{_format_runtime(float(manifest["duration_s"]))}</strong> ({float(manifest["duration_s"]):.3f}s)</span>
    <span class="pill">FPS: <strong>{fps:g}</strong></span>
    <span class="pill">Aspect: <strong>{html.escape(str(manifest["aspect_ratio"]))}</strong></span>
    <span class="pill">Tracks: <strong>{len(manifest["tracks"])}</strong></span>
  </div>
  <div class="zone-bar" aria-label="9:16 Safe Zone Overlay">
    <span class="muted">Safe Zone:</span>
    <button type="button" class="zone-btn" data-zone="off">Off</button>
    <button type="button" class="zone-btn" data-zone="douyin">Douyin 抖音</button>
    <button type="button" class="zone-btn" data-zone="tiktok">TikTok</button>
    <button type="button" class="zone-btn" data-zone="reels">Reels</button>
    <button type="button" class="zone-btn" data-zone="shorts">Shorts</button>
  </div>
</header>
<main>
  <div class="workspace">
    <aside class="stage-col">
      <div class="phone-shell">
        <div class="phone-notch"></div>
        <div class="phone-screen">
          {video_block}
          <div id="safe-overlay" class="safe-overlay" aria-hidden="true">
            <div class="sz-mask sz-top" id="sz-top">Top UI</div>
            <div class="sz-mask sz-right" id="sz-right">Actions</div>
            <div class="sz-mask sz-bottom" id="sz-bottom">Caption &amp; Bar</div>
            <div class="sz-tag" id="sz-tag">Douyin 9:16</div>
          </div>
          <div class="live-sub" id="live-sub"></div>
        </div>
        <div class="player-hud">
          <span id="hud-time">00:00.00 / {float(manifest["duration_s"]):.2f}s</span>
          <span class="hud-shot" id="hud-shot">{html.escape(str(shots[0]["id"])) if shots else "—"}</span>
        </div>
      </div>

      <section class="box agent-panel">
        <h2><span>Agent Revision Handoff</span><span class="muted" id="rev-count">0 shot(s) flagged</span></h2>
        <textarea id="agent-prompt" class="agent-prompt" readonly aria-label="Generated revision prompt for Agent"></textarea>
        <div class="agent-bar">
          <button id="copy-agent-btn" type="button" class="copy-btn">Copy Revision Prompt for Agent / 一键复制修改指令给 Agent</button>
          <span id="copy-status" class="copy-status" role="status"></span>
        </div>
      </section>
    </aside>

    <div style="display:grid;gap:20px;">
      <section class="box">
        <h2><span>Timeline Tracks</span><span class="muted">Click any clip to seek</span></h2>
        <div class="timeline">{"".join(lanes_html)}</div>
      </section>

      <section class="box">
        <h2><span>Shots &amp; Director QA</span><span class="muted">{len(shots)} visual shot(s)</span></h2>
        <div class="controls">
          <input id="q" type="search" placeholder="Filter by shot ID, block, source, subtitle, or prompt...">
          <select id="qa-filter"><option value="all">All QA statuses</option></select>
          <button id="export-btn" type="button" class="btn-primary">Download shot-manifest.json</button>
        </div>
        <div class="grid" id="cards">{"".join(cards_html)}</div>
      </section>
    </div>
  </div>
</main>
<script id="manifest-data" type="application/json">{safe_json}</script>
<script>
(function() {{
  const data = JSON.parse(document.getElementById("manifest-data").textContent);
  const metaMap = (data.extensions && data.extensions.dramake && data.extensions.dramake.shot_metadata) || {{}};
  const player = document.getElementById("player");
  const hudTime = document.getElementById("hud-time");
  const hudShot = document.getElementById("hud-shot");
  const liveSub = document.getElementById("live-sub");
  const cards = Array.from(document.querySelectorAll(".card"));
  const clips = Array.from(document.querySelectorAll(".clip"));
  const qaSel = document.getElementById("qa-filter");
  const search = document.getElementById("q");
  const promptBox = document.getElementById("agent-prompt");
  const revCount = document.getElementById("rev-count");
  const copyStatus = document.getElementById("copy-status");

  const SAFE_ZONES = {{
    douyin: {{ label: "Douyin 抖音 9:16", top: 13, bottom: 24, right: 16 }},
    tiktok: {{ label: "TikTok 9:16", top: 12, bottom: 22, right: 16 }},
    reels:  {{ label: "Instagram Reels 9:16", top: 14, bottom: 26, right: 15 }},
    shorts: {{ label: "YouTube Shorts 9:16", top: 11, bottom: 21, right: 15 }}
  }};

  const overlay = document.getElementById("safe-overlay");
  const szTop = document.getElementById("sz-top");
  const szBottom = document.getElementById("sz-bottom");
  const szRight = document.getElementById("sz-right");
  const szTag = document.getElementById("sz-tag");
  const zoneBtns = Array.from(document.querySelectorAll(".zone-btn"));

  function setZone(key) {{
    zoneBtns.forEach(b => b.classList.toggle("active", b.dataset.zone === key));
    const cfg = SAFE_ZONES[key];
    if (!cfg) {{
      overlay.classList.remove("on");
      return;
    }}
    overlay.classList.add("on");
    szTop.style.height = cfg.top + "%";
    szBottom.style.height = cfg.bottom + "%";
    szRight.style.top = cfg.top + "%";
    szRight.style.bottom = cfg.bottom + "%";
    szRight.style.width = cfg.right + "%";
    szTag.textContent = cfg.label;
  }}
  zoneBtns.forEach(b => b.addEventListener("click", () => setZone(b.dataset.zone)));
  setZone("{default_zone}");

  const qaSet = new Set(data.shots.map(s => ((metaMap[s.id] && metaMap[s.id].qa_status) || "pending").toLowerCase()));
  qaSet.forEach(v => {{ const o = document.createElement("option"); o.value = v; o.textContent = v; qaSel.appendChild(o); }});

  function applyFilter() {{
    const q = search.value.trim().toLowerCase();
    const qa = qaSel.value;
    cards.forEach(card => {{
      const okQa = qa === "all" || card.dataset.qa === qa;
      const okQ = !q || card.textContent.toLowerCase().includes(q);
      card.classList.toggle("hidden", !(okQa && okQ));
    }});
  }}
  [search, qaSel].forEach(el => el.addEventListener("input", applyFilter));

  function seekTo(sec, shotId) {{
    if (player && Number.isFinite(sec)) {{
      try {{ player.currentTime = Math.max(0, sec); }} catch (e) {{}}
    }}
    if (shotId) selectShot(shotId, false);
  }}

  function selectShot(id, scroll) {{
    clips.forEach(c => c.classList.toggle("active", c.dataset.shotId === id));
    cards.forEach(c => {{
      const match = c.dataset.shotId === id;
      c.classList.toggle("active", match);
      if (match && scroll) c.scrollIntoView({{ behavior: "smooth", block: "nearest" }});
    }});
    if (hudShot) hudShot.textContent = id || "—";
  }}

  clips.forEach(c => c.addEventListener("click", () => {{
    const start = parseFloat(c.dataset.start || "0");
    seekTo(start, c.dataset.shotId || "");
    if (c.dataset.shotId) selectShot(c.dataset.shotId, true);
  }}));
  document.querySelectorAll(".seek-btn").forEach(btn => btn.addEventListener("click", () => {{
    const card = btn.closest(".card");
    seekTo(parseFloat(btn.dataset.seek || "0"), card ? card.dataset.shotId : "");
  }}));

  // Sync live playhead with active shot and subtitle cues
  const allSubs = [];
  (data.tracks || []).forEach(t => {{
    if (t.kind === "subtitle" && Array.isArray(t.events)) {{
      t.events.forEach(e => allSubs.push(e));
    }}
  }});

  if (player) {{
    player.addEventListener("timeupdate", () => {{
      const t = player.currentTime || 0;
      const mm = String(Math.floor(t / 60)).padStart(2, "0");
      const ss = (t % 60).toFixed(2).padStart(5, "0");
      hudTime.textContent = mm + ":" + ss + " / " + Number(data.duration_s || 0).toFixed(2) + "s";
      const active = data.shots.find(s => t >= s.timeline_in_s - 0.02 && t < s.timeline_out_s);
      if (active) selectShot(active.id, false);
      const cue = allSubs.find(c => t >= c.start_s && t <= c.end_s);
      liveSub.innerHTML = cue ? "<span>" + cue.text.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;") + "</span>" : "";
    }});
  }}

  // Interactive revision state -> Agent prompt synthesizer
  const revState = {{}};
  data.shots.forEach(s => {{ revState[s.id] = {{ state: "keep", tags: new Set(), note: "" }}; }});

  function renderAgentPrompt() {{
    const flagged = data.shots.filter(s => {{
      const r = revState[s.id];
      return r.state !== "keep" || r.tags.size > 0 || r.note.trim().length > 0;
    }});
    revCount.textContent = flagged.length + " shot(s) flagged";
    const lines = [
      "Dramake Revision Request — " + (data.title || "Sequence") + " (" + data.aspect_ratio + ", " + data.fps + "fps)",
      "Please apply the minimal targeted repairs below, re-run `python3 scripts/render_roughcut.py --out-dir ...` and `python3 scripts/check_export.py`, and keep approved shots untouched:",
      ""
    ];
    if (flagged.length === 0) {{
      lines.push("- All " + data.shots.length + " shot(s) currently marked Keep. Flag any shot as Revise/Retake or add a note to generate exact repair instructions.");
    }} else {{
      flagged.forEach(s => {{
        const r = revState[s.id];
        const m = metaMap[s.id] || {{}};
        const tags = Array.from(r.tags).join(", ");
        lines.push(
          "- [" + r.state.toUpperCase() + "] Shot " + s.id +
          (m.block_id ? " (block " + m.block_id + ")" : "") +
          " @ " + s.timeline_in_s + "s–" + s.timeline_out_s + "s (source " + s.source_uri + " " + s.source_in_s + "s–" + s.source_out_s + "s)" +
          (tags ? " | Issues: " + tags : "") +
          (r.note.trim() ? " | Note: " + r.note.trim() : "")
        );
      }});
    }}
    promptBox.value = lines.join("\\n");
  }}

  document.querySelectorAll(".rev-box").forEach(box => {{
    const sid = box.dataset.revShot;
    const card = box.closest(".card");
    box.querySelectorAll(".rev-state").forEach(btn => btn.addEventListener("click", () => {{
      box.querySelectorAll(".rev-state").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      revState[sid].state = btn.dataset.state;
      card.classList.remove("marked-revise", "marked-retake");
      if (btn.dataset.state === "revise") card.classList.add("marked-revise");
      if (btn.dataset.state === "retake") card.classList.add("marked-retake");
      renderAgentPrompt();
    }}));
    box.querySelectorAll(".tag-chip").forEach(btn => btn.addEventListener("click", () => {{
      btn.classList.toggle("active");
      const tag = btn.dataset.tag;
      if (btn.classList.contains("active")) revState[sid].tags.add(tag);
      else revState[sid].tags.delete(tag);
      renderAgentPrompt();
    }}));
    const input = box.querySelector(".rev-note");
    input.addEventListener("input", () => {{
      revState[sid].note = input.value;
      renderAgentPrompt();
    }});
  }});
  renderAgentPrompt();

  document.getElementById("copy-agent-btn").addEventListener("click", async () => {{
    const text = promptBox.value;
    try {{
      if (navigator.clipboard && navigator.clipboard.writeText) {{
        await navigator.clipboard.writeText(text);
      }} else {{
        throw new Error("fallback");
      }}
    }} catch (e) {{
      promptBox.select();
      document.execCommand("copy");
    }}
    copyStatus.textContent = "Copied revision prompt for Agent!";
    setTimeout(() => {{ copyStatus.textContent = ""; }}, 2600);
  }});

  document.getElementById("export-btn").addEventListener("click", () => {{
    const blob = new Blob([JSON.stringify(data, null, 2)], {{ type: "application/json" }});
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "shot-manifest.json";
    a.click();
    URL.revokeObjectURL(url);
  }});
}})();
</script>
</body>
</html>
"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(doc, encoding="utf-8")
    return output_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("timeline", nargs="?", type=Path, help="path to edit-timeline.csv")
    parser.add_argument("--timeline", dest="timeline_opt", type=Path, help="alias for edit-timeline.csv path")
    parser.add_argument("--out-dir", type=Path, help="write MP4, storyboard, EDL, Jianying, shot-manifest.json and dialogues.v1.json")
    parser.add_argument("--shot-plan", type=Path, help="optional shot-plan.csv for prompt/notes enrichment")
    parser.add_argument("--srt", type=Path, help="optional UTF-8 .srt subtitle file")
    parser.add_argument("--dialogue-map", type=Path, help="SRT cue_index,dialogue_id,speaker_id,semantic_revision CSV")
    parser.add_argument("--continuity-bible", type=Path, help="use an approved episode script instead of SRT")
    parser.add_argument("--episode-id", help="episode to export from --continuity-bible")
    parser.add_argument("--project-id", help="stable series or project ID for handoff")
    parser.add_argument("--revision", default="r1", help="edit revision label (default: r1)")
    parser.add_argument("--media-root", type=Path, help="base directory for relative source_uri paths")
    parser.add_argument("--fps", type=float, default=24.0, help="frame rate for MP4/EDL/manifest (default: 24)")
    parser.add_argument("--title", help="optional sequence title")
    parser.add_argument("--aspect-ratio", help="optional aspect ratio override (e.g. 9:16, 16:9)")
    parser.add_argument("--output-mp4", type=Path, help="render assembled roughcut MP4 via FFmpeg")
    parser.add_argument("--burn-timecode", action="store_true", help="burn timecode overlay into --output-mp4")
    parser.add_argument("--burn-srt", type=Path, help="burn subtitles from SRT file into --output-mp4")
    parser.add_argument("--output-html", type=Path, help="write self-contained HTML storyboard/shot review board")
    parser.add_argument("--output-edl", type=Path, help="write CMX3600 EDL")
    parser.add_argument("--output-jianying", type=Path, help="write Jianying/CapCut draft directory")
    parser.add_argument("--output-manifest", type=Path, help="write unified cross-repo shot-manifest.json")
    parser.add_argument("--output-dialogues", type=Path, help="write CutBridge dialogues.v1.json (automatic next to manifest)")
    return parser


def _rel_display(target: Path, base_dir: Path) -> str:
    return Path(os.path.relpath(target.resolve(), base_dir.resolve())).as_posix()


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    timeline_path = args.timeline or args.timeline_opt
    if not timeline_path:
        parser.error("provide path to edit-timeline.csv")

    output_mp4 = args.output_mp4
    output_html = args.output_html
    output_edl = args.output_edl
    output_jianying = args.output_jianying
    output_manifest = args.output_manifest

    if args.out_dir:
        out_dir = args.out_dir
        out_dir.mkdir(parents=True, exist_ok=True)
        output_mp4 = output_mp4 or (out_dir / "roughcut.mp4")
        output_html = output_html or (out_dir / "storyboard.html")
        output_edl = output_edl or (out_dir / "edit.edl")
        output_jianying = output_jianying or (out_dir / "jianying")
        output_manifest = output_manifest or (out_dir / "shot-manifest.json")

    output_dialogues = args.output_dialogues
    if output_manifest and not output_dialogues:
        output_dialogues = output_manifest.with_name("dialogues.v1.json")
    if not any((output_mp4, output_html, output_edl, output_jianying, output_manifest, output_dialogues)):
        parser.error(
            "specify --out-dir DIR or at least one output: "
            "--output-mp4, --output-html, --output-edl, --output-jianying, --output-manifest or --output-dialogues"
        )
    if not math.isfinite(args.fps) or args.fps <= 0:
        parser.error("--fps must be a positive number")

    media_root = (args.media_root or timeline_path.parent).resolve()
    title = (args.title or timeline_path.resolve().parent.name or "Dramake Roughcut").strip()
    events = load_timeline(timeline_path)

    # Auto-load optional sibling shot-plan.csv / subtitles.srt when not explicitly passed.
    shot_plan_path = args.shot_plan
    if shot_plan_path is None:
        sibling_plan = timeline_path.parent / "shot-plan.csv"
        if sibling_plan.is_file():
            shot_plan_path = sibling_plan
    srt_path = args.srt
    if bool(args.episode_id) != bool(args.continuity_bible):
        parser.error("--continuity-bible requires --episode-id and vice versa")
    if args.continuity_bible and (args.srt or args.dialogue_map):
        parser.error("choose a timed episode script or an SRT input")
    if srt_path is None and not args.continuity_bible:
        sibling_srt = timeline_path.parent / "subtitles.srt"
        if sibling_srt.is_file():
            srt_path = sibling_srt

    if srt_path and not args.dialogue_map:
        sibling_map = srt_path.with_suffix(".dialogues.csv")
        if sibling_map.is_file():
            args.dialogue_map = sibling_map
    outputs = [p.resolve() for p in (output_mp4, output_html, output_edl, output_manifest, output_dialogues,
               output_jianying / "draft_content.json" if output_jianying else None) if p]
    inputs = [p.resolve() for p in (timeline_path, shot_plan_path, srt_path, args.dialogue_map,
              args.continuity_bible, args.burn_srt) if p]
    if len(set(outputs)) != len(outputs) or set(inputs).intersection(outputs):
        parser.error("use separate paths for inputs and each output")
    shot_plan = load_shot_plan(shot_plan_path)
    project_id = args.project_id or timeline_path.resolve().parent.name or "dramake"
    if args.continuity_bible:
        series_id, subtitles = episode_dialogues(args.continuity_bible, args.episode_id)
        project_id = args.project_id or series_id
    else:
        subtitles = parse_srt(srt_path) if srt_path else timeline_dialogues(events)
    if args.dialogue_map:
        if not srt_path:
            parser.error("--dialogue-map requires SRT cues")
        bind_dialogue_map(subtitles, args.dialogue_map)
    probe_cache: dict[Path, dict[str, object]] = {}

    manifest_base = (output_manifest.parent if output_manifest else (args.out_dir or timeline_path.parent)).resolve()
    deliverables: dict[str, object] = {}
    if output_mp4:
        deliverables["roughcut_mp4"] = _rel_display(output_mp4, manifest_base)
    if output_html:
        deliverables["storyboard_html"] = _rel_display(output_html, manifest_base)
    if output_edl:
        deliverables["edl"] = _rel_display(output_edl, manifest_base)
    if output_jianying:
        deliverables["jianying_draft"] = _rel_display(output_jianying / "draft_content.json", manifest_base)
    if srt_path:
        deliverables["subtitles"] = [srt_path.name]
    if output_dialogues:
        deliverables["dialogues"] = _rel_display(output_dialogues, manifest_base)

    manifest = None
    if output_manifest or output_dialogues or output_html:
        manifest = build_shot_manifest(
            events, media_root, title=title, project_id=project_id, revision=args.revision,
            fps=args.fps, aspect_ratio=args.aspect_ratio, shot_plan=shot_plan,
            subtitles=subtitles, probe_cache=probe_cache, deliverables=deliverables,
        )

    generated: list[str] = []
    if output_mp4:
        render_mp4(
            events,
            media_root,
            output_mp4,
            fps=args.fps,
            burn_timecode=args.burn_timecode,
            burn_srt=args.burn_srt,
            probe_cache=probe_cache,
        )
        generated.append(f"mp4={output_mp4}")
    if output_html:
        video_src = _rel_display(output_mp4, output_html.parent) if output_mp4 else None
        export_html_board(
            events,
            media_root,
            output_html,
            title=title,
            fps=args.fps,
            aspect_ratio=args.aspect_ratio,
            shot_plan=shot_plan,
            subtitles=subtitles,
            probe_cache=probe_cache,
            video_src=video_src,
            deliverables=deliverables,
            manifest=manifest,
        )
        generated.append(f"html={output_html}")
    if output_edl:
        export_cmx3600_edl(events, output_edl, title=title, fps=args.fps)
        generated.append(f"edl={output_edl}")
    if output_jianying:
        export_jianying_draft(
            events,
            media_root,
            output_jianying,
            title=title,
            fps=args.fps,
            subtitles=subtitles,
            probe_cache=probe_cache,
        )
        generated.append(f"jianying={output_jianying}")
    if output_dialogues:
        write_json(output_dialogues, manifest["dialogues"])
        generated.append(f"dialogues={output_dialogues}")
    if output_manifest:
        write_json(output_manifest, manifest)
        generated.append(f"manifest={output_manifest}")

    print("Rendered roughcut artifacts: " + ", ".join(generated))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Roughcut error: {error}", file=sys.stderr)
        sys.exit(1)
