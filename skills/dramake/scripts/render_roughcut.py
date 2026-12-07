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
from pathlib import Path
import re
import subprocess
import sys
import time
import uuid

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from timeline_delivery import EPSILON, MEDIA_TRACKS, TRANSITION, validate_tracks

AUDIO_TRACK_TYPES = {"dialogue", "ambience", "music", "sfx"}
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
        cues.append(SubtitleCue(index=cue_index, start_s=start_s, end_s=end_s, text=text))
    return cues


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

    for idx, raw in enumerate(rows, 1):
        event_id = (raw.get("event_id") or f"E{idx:02d}").strip()
        track_type = (raw.get("track_type") or "").strip().lower()
        track_id = (raw.get("track_id") or "main").strip() or "main"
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
    if abs(fps - round(fps)) < 1e-6:
        return str(int(round(fps)))
    if abs(fps - 29.97) < 0.01:
        return "30000/1001"
    if abs(fps - 23.976) < 0.01:
        return "24000/1001"
    return f"{fps:.6f}".rstrip("0").rstrip(".")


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


def build_shot_manifest(
    events: list[TimelineEvent],
    media_root: Path,
    *,
    title: str,
    fps: float = 24.0,
    aspect_ratio: str | None = None,
    shot_plan: dict[str, list[dict[str, str]]] | None = None,
    subtitles: list[SubtitleCue] | None = None,
    probe_cache: dict[Path, dict[str, object]] | None = None,
) -> dict[str, object]:
    cache = probe_cache if probe_cache is not None else {}
    cues = subtitles or []
    plan = shot_plan or {}

    primary_video = [ev for ev in events if ev.track_type == "video" and ev.track_id == "main"]
    resolved_aspect = aspect_ratio
    if not resolved_aspect and primary_video:
        info = probe_media((media_root / primary_video[0].source_uri).resolve(), cache)
        if info:
            resolved_aspect = str(info["aspect_ratio"])
    if not resolved_aspect:
        resolved_aspect = "9:16"

    tracks_summary: list[dict[str, object]] = []
    grouped: dict[tuple[str, str], list[TimelineEvent]] = defaultdict(list)
    for ev in events:
        grouped[(ev.track_type, ev.track_id)].append(ev)
    for (track_type, track_id), items in grouped.items():
        tracks_summary.append({
            "track_type": track_type,
            "track_id": track_id,
            "event_count": len(items),
            "duration_s": round(max(item.timeline_out_s for item in items), 6),
        })
    if cues:
        tracks_summary.append({
            "track_type": "subtitle",
            "track_id": "main",
            "event_count": len(cues),
            "duration_s": round(max(cue.end_s for cue in cues), 6),
        })

    shots: list[dict[str, object]] = []
    for ev in events:
        overlapping_subs = [
            {
                "index": cue.index,
                "start_s": round(cue.start_s, 6),
                "end_s": round(cue.end_s, 6),
                "text": cue.text,
            }
            for cue in cues
            if cue.end_s > ev.timeline_in_s + EPSILON and cue.start_s < ev.timeline_out_s - EPSILON
        ]
        shots.append({
            "id": ev.event_id,
            "block_id": ev.block_id,
            "job_id": ev.job_id,
            "track_type": ev.track_type,
            "track_id": ev.track_id,
            "source_uri": ev.source_uri,
            "source_in_s": round(ev.source_in_s, 6),
            "source_out_s": round(ev.source_out_s, 6),
            "timeline_in_s": round(ev.timeline_in_s, 6),
            "timeline_out_s": round(ev.timeline_out_s, 6),
            "duration_s": round(ev.duration_s, 6),
            "speed": ev.speed,
            "transition_in": ev.transition_in,
            "transition_out": ev.transition_out,
            "qa_status": ev.qa_status,
            "accepted_range_id": ev.accepted_range_id,
            "prompt": _prompt_for_event(ev, plan),
            "subtitles": overlapping_subs,
        })

    total_duration_s = round(
        max([ev.timeline_out_s for ev in events] + ([cue.end_s for cue in cues] if cues else [0.0])),
        6,
    )
    return {
        "schema_version": "1.0",
        "source_tool": "dramake",
        "title": title,
        "fps": fps,
        "aspect_ratio": resolved_aspect,
        "duration_s": total_duration_s,
        "tracks": tracks_summary,
        "shots": shots,
    }


def export_shot_manifest(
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
) -> Path:
    manifest = build_shot_manifest(
        events,
        media_root,
        title=title,
        fps=fps,
        aspect_ratio=aspect_ratio,
        shot_plan=shot_plan,
        subtitles=subtitles,
        probe_cache=probe_cache,
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return output_path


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
) -> Path:
    manifest = build_shot_manifest(
        events,
        media_root,
        title=title,
        fps=fps,
        aspect_ratio=aspect_ratio,
        shot_plan=shot_plan,
        subtitles=subtitles,
        probe_cache=probe_cache,
    )
    shots = manifest["shots"]
    total_s = max(float(manifest["duration_s"]), 0.001)
    safe_json = json.dumps(manifest, ensure_ascii=False).replace("</", "<\\/")

    qa_counts: dict[str, int] = defaultdict(int)
    for shot in shots:
        qa_counts[str(shot["qa_status"] or "pending").lower()] += 1
    qa_summary = " · ".join(f"{html.escape(k)}: {v}" for k, v in sorted(qa_counts.items()))

    # Build static fallback timeline lanes & shot cards so the HTML is rich even without JS.
    lane_groups: dict[str, list[dict[str, object]]] = defaultdict(list)
    for shot in shots:
        lane_groups[f"{shot['track_type']}/{shot['track_id']}"].append(shot)

    lanes_html: list[str] = []
    for lane_name, lane_shots in lane_groups.items():
        bars: list[str] = []
        for shot in lane_shots:
            left_pct = (float(shot["timeline_in_s"]) / total_s) * 100.0
            width_pct = max(2.0, (float(shot["duration_s"]) / total_s) * 100.0)
            status_cls = re.sub(r"[^a-z0-9_-]", "", str(shot["qa_status"]).lower()) or "pending"
            has_dissolve = "dissolve" in str(shot["transition_in"]) or "dissolve" in str(shot["transition_out"])
            bars.append(
                f'<button type="button" class="clip clip-{status_cls}" '
                f'data-shot-id="{html.escape(str(shot["id"]))}" '
                f'style="left:{left_pct:.3f}%;width:{width_pct:.3f}%" '
                f'title="{html.escape(str(shot["id"]))} ({shot["timeline_in_s"]}s-{shot["timeline_out_s"]}s)">'
                f'<span class="clip-id">{html.escape(str(shot["id"]))}</span>'
                f'<span class="clip-dur">{float(shot["duration_s"]):.2f}s'
                f'{" · dissolve" if has_dissolve else ""}</span>'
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
            width_pct = max(2.0, ((cue.end_s - cue.start_s) / total_s) * 100.0)
            sub_bars.append(
                f'<div class="clip clip-sub" style="left:{left_pct:.3f}%;width:{width_pct:.3f}%" '
                f'title="{html.escape(cue.text)}">'
                f'<span class="clip-id">#{cue.index}</span>'
                f'<span class="clip-dur">{html.escape(cue.text[:28])}</span>'
                f"</div>"
            )
        lanes_html.append(
            f'<div class="lane">'
            f'<div class="lane-label">subtitle/main</div>'
            f'<div class="lane-track">{"".join(sub_bars)}</div>'
            f"</div>"
        )

    cards_html: list[str] = []
    for shot in shots:
        status = str(shot["qa_status"] or "pending")
        status_cls = re.sub(r"[^a-z0-9_-]", "", status.lower()) or "pending"
        subs_text = " / ".join(s["text"] for s in shot["subtitles"])
        cards_html.append(
            f'<article class="card" data-shot-id="{html.escape(str(shot["id"]))}" '
            f'data-track="{html.escape(str(shot["track_type"]))}" '
            f'data-qa="{html.escape(status.lower())}">'
            f'<header class="card-head">'
            f'<div><strong>{html.escape(str(shot["id"]))}</strong> '
            f'<span class="muted">{html.escape(str(shot["track_type"]))}/{html.escape(str(shot["track_id"]))}'
            f'{(" · " + html.escape(str(shot["block_id"]))) if shot["block_id"] else ""}</span></div>'
            f'<span class="badge badge-{status_cls}">{html.escape(status)}</span>'
            f"</header>"
            f'<dl class="meta">'
            f"<div><dt>Timeline</dt><dd>{float(shot['timeline_in_s']):.3f}s → {float(shot['timeline_out_s']):.3f}s "
            f"({float(shot['duration_s']):.3f}s)</dd></div>"
            f"<div><dt>Source</dt><dd>{html.escape(str(shot['source_uri']))} "
            f"[{float(shot['source_in_s']):.3f}s–{float(shot['source_out_s']):.3f}s @ {shot['speed']}x]</dd></div>"
            f"<div><dt>Transitions</dt><dd>{html.escape(str(shot['transition_in']))} → "
            f"{html.escape(str(shot['transition_out']))}</dd></div>"
            f"<div><dt>Accepted Range</dt><dd>{html.escape(str(shot['accepted_range_id'] or '—'))}</dd></div>"
            f"</dl>"
            + (f'<p class="prompt"><strong>Prompt / Notes:</strong> {html.escape(str(shot["prompt"]))}</p>' if shot["prompt"] else "")
            + (f'<p class="subs"><strong>Subtitles:</strong> {html.escape(subs_text)}</p>' if subs_text else "")
            + "</article>"
        )

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} — Dramake Shot Review Board</title>
<style>
  :root {{
    --bg: #0f1116; --panel: #171a22; --panel-2: #1f2430; --line: #2c3345;
    --ink: #eef1f7; --muted: #98a2b3; --accent: #f97316;
    --ok: #22c55e; --warn: #eab308; --bad: #ef4444; --sub: #38bdf8;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: var(--bg); color: var(--ink); line-height: 1.45; }}
  header.top {{ padding: 20px 24px; border-bottom: 1px solid var(--line); background: var(--panel); display: flex; flex-wrap: wrap; gap: 16px; justify-content: space-between; align-items: center; }}
  h1 {{ margin: 0; font-size: 1.25rem; }}
  .stats {{ display: flex; flex-wrap: wrap; gap: 10px; font-size: 0.85rem; }}
  .pill {{ background: var(--panel-2); border: 1px solid var(--line); border-radius: 999px; padding: 4px 10px; }}
  main {{ max-width: 1280px; margin: 0 auto; padding: 20px 24px 48px; display: grid; gap: 20px; }}
  section.box {{ background: var(--panel); border: 1px solid var(--line); border-radius: 12px; padding: 16px; }}
  h2 {{ margin: 0 0 12px; font-size: 1rem; color: var(--muted); text-transform: uppercase; letter-spacing: .04em; }}
  .timeline {{ display: grid; gap: 10px; }}
  .lane {{ display: grid; grid-template-columns: 120px 1fr; gap: 10px; align-items: center; }}
  .lane-label {{ font-size: 0.8rem; color: var(--muted); font-family: ui-monospace, SFMono-Regular, monospace; }}
  .lane-track {{ position: relative; height: 42px; background: var(--bg); border: 1px solid var(--line); border-radius: 8px; overflow: hidden; }}
  .clip {{ position: absolute; top: 4px; bottom: 4px; border-radius: 6px; border: 1px solid rgba(255,255,255,0.22); background: rgba(249,115,22,0.24); color: var(--ink); padding: 2px 6px; text-align: left; cursor: pointer; overflow: hidden; white-space: nowrap; text-overflow: ellipsis; font-size: 0.75rem; display: flex; flex-direction: column; justify-content: center; }}
  .clip-approved {{ background: rgba(34,197,94,0.24); border-color: rgba(34,197,94,0.6); }}
  .clip-rejected {{ background: rgba(239,68,68,0.24); border-color: rgba(239,68,68,0.6); }}
  .clip-sub {{ background: rgba(56,189,248,0.2); border-color: rgba(56,189,248,0.55); cursor: default; }}
  .clip.active {{ outline: 2px solid var(--accent); z-index: 2; }}
  .clip-id {{ font-weight: 700; }}
  .clip-dur {{ font-size: 0.7rem; color: var(--muted); }}
  .controls {{ display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 14px; }}
  .controls input, .controls select, .controls button {{ background: var(--panel-2); color: var(--ink); border: 1px solid var(--line); border-radius: 8px; padding: 7px 10px; font-size: 0.85rem; }}
  .controls button {{ cursor: pointer; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 14px; }}
  .card {{ background: var(--panel-2); border: 1px solid var(--line); border-radius: 10px; padding: 14px; display: grid; gap: 10px; }}
  .card.active {{ border-color: var(--accent); box-shadow: 0 0 0 1px var(--accent); }}
  .card.hidden {{ display: none; }}
  .card-head {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; }}
  .muted {{ color: var(--muted); font-size: 0.82rem; }}
  .badge {{ font-size: 0.75rem; font-weight: 700; padding: 2px 8px; border-radius: 999px; text-transform: uppercase; background: #334155; }}
  .badge-approved {{ background: rgba(34,197,94,0.2); color: #86efac; }}
  .badge-pending, .badge-planned {{ background: rgba(234,179,8,0.2); color: #fde047; }}
  .badge-rejected {{ background: rgba(239,68,68,0.2); color: #fca5a5; }}
  dl.meta {{ margin: 0; display: grid; gap: 6px; font-size: 0.82rem; }}
  dl.meta div {{ display: grid; grid-template-columns: 112px 1fr; gap: 8px; }}
  dt {{ color: var(--muted); }}
  dd {{ margin: 0; word-break: break-word; font-family: ui-monospace, SFMono-Regular, monospace; font-size: 0.78rem; }}
  .prompt, .subs {{ margin: 0; font-size: 0.82rem; border-top: 1px solid var(--line); padding-top: 8px; }}
  @media (max-width: 720px) {{ .lane {{ grid-template-columns: 1fr; }} }}
</style>
</head>
<body>
<header class="top">
  <div>
    <h1>{html.escape(title)} — Shot Review Board</h1>
    <div class="muted">Dramake Timeline Review · {len(shots)} event(s) · {qa_summary}</div>
  </div>
  <div class="stats">
    <span class="pill">Total Runtime: <strong>{_format_runtime(float(manifest["duration_s"]))}</strong> ({float(manifest["duration_s"]):.3f}s)</span>
    <span class="pill">FPS: <strong>{fps:g}</strong></span>
    <span class="pill">Aspect: <strong>{html.escape(str(manifest["aspect_ratio"]))}</strong></span>
    <span class="pill">Tracks: <strong>{len(manifest["tracks"])}</strong></span>
  </div>
</header>
<main>
  <section class="box">
    <h2>Timeline Tracks</h2>
    <div class="timeline">{"".join(lanes_html)}</div>
  </section>
  <section class="box">
    <h2>Shots &amp; QA Status</h2>
    <div class="controls">
      <input id="q" type="search" placeholder="Filter by event, block, source, or prompt...">
      <select id="qa-filter"><option value="all">All QA statuses</option></select>
      <select id="track-filter"><option value="all">All tracks</option></select>
      <button id="export-btn" type="button">Download shot-manifest.json</button>
    </div>
    <div class="grid" id="cards">{"".join(cards_html)}</div>
  </section>
</main>
<script id="manifest-data" type="application/json">{safe_json}</script>
<script>
(function() {{
  const data = JSON.parse(document.getElementById("manifest-data").textContent);
  const cards = Array.from(document.querySelectorAll(".card"));
  const clips = Array.from(document.querySelectorAll(".clip[data-shot-id]"));
  const qaSel = document.getElementById("qa-filter");
  const trackSel = document.getElementById("track-filter");
  const search = document.getElementById("q");

  const qaSet = new Set(data.shots.map(s => (s.qa_status || "pending").toLowerCase()));
  const trackSet = new Set(data.shots.map(s => s.track_type));
  qaSet.forEach(v => {{ const o = document.createElement("option"); o.value = v; o.textContent = v; qaSel.appendChild(o); }});
  trackSet.forEach(v => {{ const o = document.createElement("option"); o.value = v; o.textContent = v; trackSel.appendChild(o); }});

  function applyFilter() {{
    const q = search.value.trim().toLowerCase();
    const qa = qaSel.value;
    const tr = trackSel.value;
    cards.forEach(card => {{
      const okQa = qa === "all" || card.dataset.qa === qa;
      const okTr = tr === "all" || card.dataset.track === tr;
      const okQ = !q || card.textContent.toLowerCase().includes(q);
      card.classList.toggle("hidden", !(okQa && okTr && okQ));
    }});
  }}
  [search, qaSel, trackSel].forEach(el => el.addEventListener("input", applyFilter));

  function selectShot(id) {{
    clips.forEach(c => c.classList.toggle("active", c.dataset.shotId === id));
    cards.forEach(c => {{
      const match = c.dataset.shotId === id;
      c.classList.toggle("active", match);
      if (match) c.scrollIntoView({{ behavior: "smooth", block: "nearest" }});
    }});
  }}
  clips.forEach(c => c.addEventListener("click", () => selectShot(c.dataset.shotId)));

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
    parser.add_argument("--shot-plan", type=Path, help="optional shot-plan.csv for prompt/notes enrichment")
    parser.add_argument("--srt", type=Path, help="optional UTF-8 .srt subtitle file")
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
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    timeline_path = args.timeline or args.timeline_opt
    if not timeline_path:
        parser.error("provide path to edit-timeline.csv")
    if not any((args.output_mp4, args.output_html, args.output_edl, args.output_jianying, args.output_manifest)):
        parser.error("specify at least one output: --output-mp4, --output-html, --output-edl, --output-jianying, or --output-manifest")
    if not math.isfinite(args.fps) or args.fps <= 0:
        parser.error("--fps must be a positive number")

    media_root = (args.media_root or timeline_path.parent).resolve()
    title = (args.title or timeline_path.resolve().parent.name or "Dramake Roughcut").strip()
    events = load_timeline(timeline_path)
    shot_plan = load_shot_plan(args.shot_plan)
    subtitles = parse_srt(args.srt) if args.srt else []
    probe_cache: dict[Path, dict[str, object]] = {}

    generated: list[str] = []
    if args.output_mp4:
        render_mp4(
            events,
            media_root,
            args.output_mp4,
            fps=args.fps,
            burn_timecode=args.burn_timecode,
            burn_srt=args.burn_srt,
            probe_cache=probe_cache,
        )
        generated.append(f"mp4={args.output_mp4}")
    if args.output_html:
        export_html_board(
            events,
            media_root,
            args.output_html,
            title=title,
            fps=args.fps,
            aspect_ratio=args.aspect_ratio,
            shot_plan=shot_plan,
            subtitles=subtitles,
            probe_cache=probe_cache,
        )
        generated.append(f"html={args.output_html}")
    if args.output_edl:
        export_cmx3600_edl(events, args.output_edl, title=title, fps=args.fps)
        generated.append(f"edl={args.output_edl}")
    if args.output_jianying:
        export_jianying_draft(
            events,
            media_root,
            args.output_jianying,
            title=title,
            fps=args.fps,
            subtitles=subtitles,
            probe_cache=probe_cache,
        )
        generated.append(f"jianying={args.output_jianying}")
    if args.output_manifest:
        export_shot_manifest(
            events,
            media_root,
            args.output_manifest,
            title=title,
            fps=args.fps,
            aspect_ratio=args.aspect_ratio,
            shot_plan=shot_plan,
            subtitles=subtitles,
            probe_cache=probe_cache,
        )
        generated.append(f"manifest={args.output_manifest}")

    print("Rendered roughcut artifacts: " + ", ".join(generated))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Roughcut error: {error}", file=sys.stderr)
        sys.exit(1)
