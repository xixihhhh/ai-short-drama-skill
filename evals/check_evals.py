#!/usr/bin/env python3
"""Validate Dramake's structured evals/evals.json schema, expectations, and referenced paths."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_EVALS = ROOT / "evals" / "evals.json"

ALLOWED_CATEGORIES = {
    "story-and-pacing",
    "character-prop-voice-canon",
    "directing-and-spatial",
    "model-routing-and-budget",
    "physics-and-anti-slop-qa",
    "comedy-and-performance",
    "series-memory-and-recovery",
    "delivery-and-mcp-handoff",
}
ALLOWED_CHECK_KINDS = {"script", "validator_gate", "unit_test", "reference", "mcp_tool"}
MIN_EVALS = 30
MIN_EXPECTATIONS = 3
MAX_EXPECTATIONS = 5


def validate_evals_data(data: Any, root: Path = ROOT) -> tuple[list[str], dict[str, Any]]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["evals.json root must be a JSON object"], {}

    if data.get("skill_name") != "dramake":
        errors.append(f"expected skill_name='dramake', got {data.get('skill_name')!r}")

    if not isinstance(data.get("schema_version"), str) or not data["schema_version"].strip():
        errors.append("missing non-empty top-level schema_version")

    evals = data.get("evals")
    if not isinstance(evals, list):
        return errors + ["'evals' must be a list"], {}

    if len(evals) < MIN_EVALS:
        errors.append(f"expected at least {MIN_EVALS} evals, found {len(evals)}")

    seen_ids: set[int] = set()
    category_counts: Counter[str] = Counter()
    check_kind_counts: Counter[str] = Counter()
    total_expectations = 0
    total_checks = 0
    total_files = 0

    for idx, item in enumerate(evals, start=1):
        prefix = f"eval[{idx}]"
        if not isinstance(item, dict):
            errors.append(f"{prefix}: entry must be a JSON object")
            continue

        eval_id = item.get("id")
        if not isinstance(eval_id, int) or isinstance(eval_id, bool) or eval_id <= 0:
            errors.append(f"{prefix}: id must be a positive integer")
        elif eval_id in seen_ids:
            errors.append(f"{prefix}: duplicate id {eval_id}")
        else:
            seen_ids.add(eval_id)
            prefix = f"eval#{eval_id}"

        for req_str in ("prompt", "expected_output"):
            val = item.get(req_str)
            if not isinstance(val, str) or len(val.strip()) < 20:
                errors.append(f"{prefix}: {req_str} must be a non-empty string (>=20 chars)")

        category = item.get("category")
        if category not in ALLOWED_CATEGORIES:
            errors.append(f"{prefix}: invalid category {category!r}; allowed: {sorted(ALLOWED_CATEGORIES)}")
        else:
            category_counts[category] += 1

        expectations = item.get("expectations")
        if not isinstance(expectations, list) or not (MIN_EXPECTATIONS <= len(expectations) <= MAX_EXPECTATIONS):
            errors.append(
                f"{prefix}: expectations must be a list of {MIN_EXPECTATIONS}–{MAX_EXPECTATIONS} objective items"
            )
        else:
            seen_exp: set[str] = set()
            for e_idx, exp in enumerate(expectations, start=1):
                if not isinstance(exp, str) or len(exp.strip()) < 15:
                    errors.append(f"{prefix}: expectations[{e_idx}] must be a concrete string (>=15 chars)")
                    continue
                norm = exp.strip().casefold()
                if norm in seen_exp:
                    errors.append(f"{prefix}: duplicate expectation {exp!r}")
                seen_exp.add(norm)
            total_expectations += len(expectations)

        checks = item.get("deterministic_checks")
        if not isinstance(checks, list) or len(checks) < 1:
            errors.append(f"{prefix}: deterministic_checks must be a non-empty list")
        else:
            for c_idx, chk in enumerate(checks, start=1):
                if not isinstance(chk, dict):
                    errors.append(f"{prefix}: deterministic_checks[{c_idx}] must be an object")
                    continue
                kind = chk.get("kind")
                target = chk.get("target")
                desc = chk.get("check")
                if kind not in ALLOWED_CHECK_KINDS:
                    errors.append(f"{prefix}: deterministic_checks[{c_idx}] invalid kind {kind!r}")
                else:
                    check_kind_counts[kind] += 1
                if not isinstance(target, str) or not target.strip():
                    errors.append(f"{prefix}: deterministic_checks[{c_idx}] missing target")
                elif not (root / target).exists():
                    errors.append(f"{prefix}: deterministic_checks[{c_idx}] target not found: {target}")
                if not isinstance(desc, str) or len(desc.strip()) < 10:
                    errors.append(f"{prefix}: deterministic_checks[{c_idx}] missing check description")
            total_checks += len(checks)

        files = item.get("files")
        if not isinstance(files, list):
            errors.append(f"{prefix}: files must be a list")
        else:
            for rel in files:
                if not isinstance(rel, str) or not rel.strip():
                    errors.append(f"{prefix}: files entries must be non-empty relative path strings")
                    continue
                if Path(rel).is_absolute() or ".." in Path(rel).parts:
                    errors.append(f"{prefix}: invalid non-repo path in files: {rel!r}")
                    continue
                if not (root / rel).exists():
                    errors.append(f"{prefix}: referenced file does not exist: {rel}")
                total_files += 1

    summary = {
        "eval_count": len(evals),
        "total_expectations": total_expectations,
        "total_deterministic_checks": total_checks,
        "referenced_files": total_files,
        "categories": dict(sorted(category_counts.items())),
        "check_kinds": dict(sorted(check_kind_counts.items())),
    }
    return errors, summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evals_path", nargs="?", type=Path, default=DEFAULT_EVALS)
    parser.add_argument("--json", action="store_true", help="Print JSON summary on success")
    args = parser.parse_args(argv)

    if not args.evals_path.is_file():
        print(f"Evals file not found: {args.evals_path}", file=sys.stderr)
        return 1

    try:
        data = json.loads(args.evals_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"Invalid JSON in {args.evals_path}: {exc}", file=sys.stderr)
        return 1

    errors, summary = validate_evals_data(data, root=ROOT)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(
            f"Dramake evals check passed: {summary['eval_count']} evals, "
            f"{summary['total_expectations']} objective expectations, "
            f"{summary['total_deterministic_checks']} deterministic checks, "
            f"{summary['referenced_files']} verified file refs"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
