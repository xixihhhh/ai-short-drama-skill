"""Compare hard cuts in a Dramake main track with a PySceneDetect scene list."""
import csv
from decimal import Decimal, InvalidOperation

from timeline_delivery import TRANSITION, validate_tracks


def time_ms(value):
    try:
        seconds = Decimal(value)
        if seconds.is_finite() and seconds >= 0:
            return round(seconds * 1000)
    except (InvalidOperation, TypeError):
        pass
    raise ValueError(f"invalid time in seconds: {value!r}")


def detected_cuts(path, duration_ms, tolerance):
    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = csv.reader(source)
        header = next(rows, [])
        if header and header[0] == "Timecode List:":
            header = next(rows, [])
        columns = ("Scene Number", "Start Time (seconds)", "End Time (seconds)")
        if not set(columns).issubset(header):
            raise ValueError("expected a PySceneDetect list-scenes CSV with scene numbers and times")
        number, start_col, end_col = map(header.index, columns)
        starts = []
        previous_end = 0
        for row in rows:
            if not row:
                continue
            if len(row) <= max(number, start_col, end_col) or row[number] != str(len(starts) + 1):
                raise ValueError("missing or out-of-order scene number")
            start, end = time_ms(row[start_col]), time_ms(row[end_col])
            if start != previous_end or end <= start:
                raise ValueError(f"scene {row[number]} does not continue the preceding time range")
            starts.append(start)
            previous_end = end
    if not starts or abs(previous_end - duration_ms) > tolerance:
        raise ValueError("scene list does not cover the exported video")
    return starts[1:]


def planned_cuts(path, duration_ms, tolerance):
    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = csv.DictReader(source)
        required = {"event_id", "track_type", "timeline_in_s", "timeline_out_s", "transition_in", "transition_out"}
        if not required.issubset(rows.fieldnames or []):
            raise ValueError("expected a Dramake edit timeline with event times and transitions")
        events = []
        for row in rows:
            if row["track_type"] != "video" or (row.get("track_id") or "main") != "main":
                continue
            start, end = time_ms(row["timeline_in_s"]), time_ms(row["timeline_out_s"])
            if end <= start or any(row[key] is None for key in required):
                raise ValueError(f"invalid main video event {row['event_id']}")
            events.append((start, end, row))
    if not events:
        raise ValueError("edit timeline has no primary video track")
    events.sort(key=lambda event: event[0])
    # 与交付校验共用主轨间隙、重叠和成对转场规则。
    errors = validate_tracks({("video", "main"): [(a / 1000, b / 1000, row) for a, b, row in events]})
    if errors:
        raise ValueError(errors[0])
    if abs(events[-1][1] - duration_ms) > tolerance:
        raise ValueError("edit timeline does not cover the exported video")
    cuts, blends = [], []
    for index, (start, _, row) in enumerate(events[1:], 1):
        if TRANSITION.fullmatch(row["transition_in"].lower()):
            blends.append((start, events[index - 1][1]))
        else:
            cuts.append(start)
    return cuts, blends


def check_scene_cuts(scenes, timeline, duration_ms, tolerance_ms):
    if tolerance_ms < 0:
        raise ValueError("cut tolerance must be non-negative")
    expected, blends = planned_cuts(timeline, duration_ms, tolerance_ms)
    observed = []
    blend = 0
    for cut in detected_cuts(scenes, duration_ms, tolerance_ms):
        while blend < len(blends) and blends[blend][1] <= cut:
            blend += 1
        # 溶解区间里的跳变不占用相邻硬切的匹配位置。
        if blend == len(blends) or cut < blends[blend][0]:
            observed.append(cut)
    missing, extra = [], []
    i = j = 0
    while i < len(expected) and j < len(observed):
        delta = observed[j] - expected[i]
        if delta < -tolerance_ms:
            extra.append(observed[j])
            j += 1
        elif delta > tolerance_ms:
            missing.append(expected[i])
            i += 1
        else:
            i += 1
            j += 1
    missing.extend(expected[i:])
    extra.extend(observed[j:])
    if missing or extra:
        parts = []
        for label, cuts in (("missing planned cuts", missing), ("unexpected detected cuts", extra)):
            if cuts:
                parts.append(f"{label}: " + ", ".join(f"{cut / 1000:.3f}s" for cut in cuts))
        raise ValueError(" / ".join(parts))
    return f"{len(expected)} planned hard cut(s) matched (±{tolerance_ms} ms)"
