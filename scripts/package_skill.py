#!/usr/bin/env python3
"""Deterministically package skills/dramake/ into dist/dramake.skill and verify it."""
from __future__ import annotations

import argparse
from pathlib import Path
import stat
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = ROOT / "skills" / "dramake"
DEFAULT_OUTPUT = ROOT / "dist" / "dramake.skill"
ROOT_PREFIX = "dramake"
FIXED_ZIP_TIME = (2026, 1, 1, 0, 0, 0)
DEFAULT_MAX_KB = 300

EXCLUDED_NAMES = {".DS_Store", "__pycache__"}
EXCLUDED_SUFFIXES = {".pyc", ".pyo"}


def _is_excluded(rel_path: Path) -> bool:
    for part in rel_path.parts:
        if part in EXCLUDED_NAMES:
            return True
    return rel_path.suffix.lower() in EXCLUDED_SUFFIXES


def collect_entries(source_dir: Path) -> list[tuple[str, Path]]:
    if not source_dir.is_dir():
        raise FileNotFoundError(f"missing skill source directory: {source_dir}")
    entries: list[tuple[str, Path]] = []
    for path in source_dir.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(source_dir)
        if _is_excluded(rel):
            continue
        arcname = f"{ROOT_PREFIX}/{rel.as_posix()}"
        entries.append((arcname, path))
    entries.sort(key=lambda item: item[0])
    return entries


def _posix_mode(path: Path) -> int:
    mode = path.stat().st_mode
    is_exec = bool(mode & stat.S_IXUSR) or path.suffix in {".sh"}
    return 0o755 if is_exec else 0o644


def build_package(source_dir: Path = DEFAULT_SOURCE, output_path: Path = DEFAULT_OUTPUT) -> tuple[int, int]:
    entries = collect_entries(source_dir)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for arcname, file_path in entries:
            info = zipfile.ZipInfo(filename=arcname, date_time=FIXED_ZIP_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3  # Unix
            info.external_attr = (_posix_mode(file_path) & 0xFFFF) << 16
            archive.writestr(info, file_path.read_bytes())
    return len(entries), output_path.stat().st_size


def verify_package(
    source_dir: Path = DEFAULT_SOURCE,
    output_path: Path = DEFAULT_OUTPUT,
    max_kb: int = DEFAULT_MAX_KB,
) -> tuple[int, int]:
    if not output_path.is_file():
        raise ValueError(f"missing packaged skill archive: {output_path}")

    size_bytes = output_path.stat().st_size
    max_bytes = max_kb * 1024
    if size_bytes >= max_bytes:
        raise ValueError(
            f"{output_path} size is {size_bytes} bytes ({size_bytes / 1024:.1f} KB), "
            f"which exceeds the {max_kb} KB limit"
        )

    expected = collect_entries(source_dir)
    expected_map = dict(expected)
    expected_names = [name for name, _ in expected]

    with zipfile.ZipFile(output_path, "r") as archive:
        infos = archive.infolist()
        actual_names = [info.filename for info in infos]

        for name in actual_names:
            if not name.startswith(f"{ROOT_PREFIX}/"):
                raise ValueError(f"archive entry missing '{ROOT_PREFIX}/' prefix: {name}")
            rel = Path(name[len(ROOT_PREFIX) + 1 :])
            if _is_excluded(rel):
                raise ValueError(f"excluded file present in archive: {name}")

        missing = sorted(set(expected_names) - set(actual_names))
        extra = sorted(set(actual_names) - set(expected_names))
        if missing:
            raise ValueError(f"archive missing {len(missing)} file(s): {', '.join(missing[:5])}")
        if extra:
            raise ValueError(f"archive has {len(extra)} unexpected file(s): {', '.join(extra[:5])}")
        if actual_names != expected_names:
            raise ValueError("archive entries are not in deterministic sorted order")

        for info in infos:
            if info.date_time != FIXED_ZIP_TIME:
                raise ValueError(f"non-deterministic timestamp on {info.filename}: {info.date_time}")
            if archive.read(info.filename) != expected_map[info.filename].read_bytes():
                raise ValueError(f"archive content mismatch: {info.filename}")

    return len(expected), size_bytes


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE, help="source skill directory")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="output .skill zip path")
    parser.add_argument("--verify", action="store_true", help="verify existing archive matches source and size budget")
    parser.add_argument("--max-kb", type=int, default=DEFAULT_MAX_KB, help="maximum archive size in KB (default: 300)")
    args = parser.parse_args(argv)

    try:
        if args.verify:
            count, size = verify_package(args.source, args.output, max_kb=args.max_kb)
            print(f"OK: {args.output} verified ({count} files, {size / 1024:.1f} KB < {args.max_kb} KB)")
            return 0
        count, size = build_package(args.source, args.output)
        verify_package(args.source, args.output, max_kb=args.max_kb)
        print(f"Built {args.output} ({count} files, {size / 1024:.1f} KB)")
        return 0
    except (OSError, ValueError, zipfile.BadZipFile) as error:
        print(f"Package error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
