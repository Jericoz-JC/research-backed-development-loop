"""Summarize positive paired benchmark measurements. Standard library only."""
import argparse
import csv
import json
import math
from pathlib import Path
from statistics import median, quantiles

COLUMNS = ["stratum", "pair", "order", "baseline", "candidate"]


def compare(stream, higher=False):
    reader = csv.DictReader(stream, strict=True)
    if reader.fieldnames != COLUMNS:
        raise ValueError("Expected header " + ",".join(COLUMNS))
    groups = {}
    seen = set()
    for row in reader:
        if None in row or any(not (x or "").strip() for x in row.values()):
            raise ValueError(f"Missing or extra field at line {reader.line_num}")
        group, pair, order, raw_a, raw_b = (row[key].strip() for key in COLUMNS)
        if (group, pair) in seen:
            raise ValueError(f"Duplicate pair in {group} at line {reader.line_num}")
        seen.add((group, pair))
        if order not in ("AB", "BA"):
            raise ValueError(f"Order must be AB or BA at line {reader.line_num}")
        a, b = float(raw_a), float(raw_b)
        if not (math.isfinite(a) and math.isfinite(b) and a > 0 and b > 0):
            raise ValueError(f"Use positive finite measurements at line {reader.line_num}")
        pct = ((b-a) if higher else (a-b)) / a * 100
        if not math.isfinite(pct):
            raise ValueError(f"Percent change out of range at line {reader.line_num}")
        groups.setdefault(group, []).append((a, b, pct, order))
    if not groups:
        raise ValueError("No paired measurements")
    result = {}
    for group, rows in groups.items():
        changes = [r[2] for r in rows]
        by_order = {}
        for order in ("AB", "BA"):
            subset = [r[2] for r in rows if r[3] == order]
            by_order[order] = {"pairs":len(subset), "median_gain_pct":median(subset) if subset else None}
        result[group] = {
            "pairs":len(rows),
            "baseline_median":median(r[0] for r in rows),
            "candidate_median":median(r[1] for r in rows),
            "median_gain_pct":median(changes),
            "gain_pct_q1_q3":quantiles(changes, n=4, method="inclusive")[::2] if len(rows)>1 else None,
            "wins":sum(x>0 for x in changes), "ties":changes.count(0),
            "losses":sum(x<0 for x in changes), "by_order":by_order,
        }
    return {"direction":"higher" if higher else "lower", "strata":result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--higher", action="store_true", help="Higher values are better, e.g. throughput")
    args = parser.parse_args()
    try:
        with args.csv.open(encoding="utf-8-sig", newline="") as stream:
            print(json.dumps(compare(stream, args.higher), indent=2, allow_nan=False))
    except (ValueError, csv.Error, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
