#!/usr/bin/env python3
"""Estimate request count and spend from Dramake's cost-plan CSV."""

import argparse
import csv
import math
import sys
from decimal import Decimal, InvalidOperation


def validation_error(row: dict):
    try:
        blocks = int(row.get("blocks") or "")
        candidates = int(row.get("candidates") or "")
        unit_price = Decimal(row.get("unit_price") or "")
        retry_factor = Decimal(row.get("retry_factor") or "")
        best = int(row["best_requests"]) if row.get("best_requests") else None
        cap = int(row["cap_requests"]) if row.get("cap_requests") else None
    except (InvalidOperation, ValueError):
        return "expected numeric blocks, candidates, unit_price, retry_factor and request counts"
    if blocks <= 0 or candidates <= 0:
        return "blocks and candidates must be positive integers"
    if not unit_price.is_finite() or unit_price < 0:
        return "unit_price must be a finite non-negative number"
    if not retry_factor.is_finite() or retry_factor < 1:
        return "retry_factor must be a finite number of at least 1"
    if best is not None and best < 0:
        return "best_requests cannot be negative"
    if cap is not None and cap < 0:
        return "cap_requests cannot be negative"
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path")
    args = parser.parse_args()
    total = Decimal("0")
    with open(args.csv_path, newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    for index, row in enumerate(rows, 1):
        error = validation_error(row)
        if error:
            route = row.get("route_id") or f"row {index}"
            print(f"Invalid cost plan ({route}): {error}", file=sys.stderr)
            raise SystemExit(1)
    for row in rows:
        blocks = int(row["blocks"])
        candidates = int(row["candidates"])
        retry_factor = Decimal(row["retry_factor"])
        requests = math.ceil(Decimal(blocks * candidates) * retry_factor)
        cost = Decimal(row["unit_price"]) * requests
        row["expected_requests"] = str(requests)
        row["expected_cost"] = f"{cost:.4f}"
        total += cost
        best_requests = int(row.get("best_requests") or blocks * candidates)
        cap_requests = int(row.get("cap_requests") or requests)
        unit_price = Decimal(row["unit_price"])
        print(
            f'{row["route_id"]}: best {best_requests} / expected {requests} / cap {cap_requests} requests; '
            f'expected {cost:.4f}, cap {(unit_price * cap_requests):.4f} {row["currency"]}'
        )
    currencies = {row["currency"] for row in rows}
    if len(currencies) == 1:
        print(f"TOTAL: {total:.4f} {currencies.pop()}")
    else:
        print("TOTAL omitted: multiple currencies")


if __name__ == "__main__":
    main()
