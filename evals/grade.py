"""Deterministic grading of the decision fields. No model calls or network access."""
import argparse
import csv
from fractions import Fraction
from itertools import product
import json
import math
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent
SUITE = json.loads((ROOT / "evals.json").read_text(encoding="utf-8"))


def data(name):
    with (ROOT / "files" / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def equal(value, expected):
    if isinstance(expected, Fraction):
        return (type(value) in (int, float) and math.isfinite(value)
                and abs(value - float(expected)) <= 0.01000001)
    if type(value) is not type(expected):
        return False
    if isinstance(expected, dict):
        return set(value) == set(expected) and all(equal(value[k], v) for k, v in expected.items())
    if isinstance(expected, list):
        return len(value) == len(expected) and all(equal(a, b) for a, b in zip(value, expected))
    return value == expected


def winners(rows, vendor=None, region=None, keep=None):
    return next((i for i, (v, r) in enumerate(rows)
                 if v != vendor and r != region and (keep is None or i in keep)), None)


def cache(rows):
    available = {winners(rows)}
    for v, r in rows:
        available.update((winners(rows, vendor=v), winners(rows, region=r)))
    return sorted(available - {None})


def witness(rows, vendor, region):
    keep = cache(rows)
    return keep, winners(rows, vendor, region), winners(rows, vendor, region, keep)


def shortest():
    # At most n distinct names per coordinate for a list of length n.
    for n in range(1, 5):
        ids = range(n)
        for rows in product(product(ids, ids), repeat=n):
            for v, r in product(ids, ids):
                _, full, cached = witness(rows, v, r)
                if full != cached:
                    return n
    raise AssertionError("No bounded witness found")


def fallback(a):
    rows = a["rows"]
    if not (isinstance(rows, list) and len(rows) == shortest() and all(
            isinstance(row, list) and len(row) == 2 and all(isinstance(x, str) and x.strip() for x in row)
            for row in rows)):
        return False
    v, r = a["drop_vendor"], a["drop_region"]
    if not isinstance(v, str) or not isinstance(r, str):
        return False
    keep, full, cached = witness(rows, v, r)
    return (a["sufficient"] is False and full != cached and equal(a["kept"], keep)
            and equal(a["full"], full) and equal(a["cached"], cached))


def timing():
    source = data("timing.csv")
    routes = {}
    for name in sorted({r["route"] for r in source}):
        rows = [r for r in source if r["route"] == name]
        reductions = [100 * (1 - Fraction(int(r["b_ms"]), int(r["a_ms"]))) for r in rows]
        result = {order: median(x for x, row in zip(reductions, rows) if row["order"] == order)
                  for order in ("AB", "BA")}
        result.update(gain=median(reductions), wins=sum(x > 0 for x in reductions),
                      mismatches=sum(r["equal"] != "1" for r in rows))
        result["ship"] = (result["gain"] >= 5 and result["wins"] >= 6
                          and min(result["AB"], result["BA"]) > 0 and result["mismatches"] == 0)
        routes[name] = result
    return {"routes": routes}


def retrieval():
    rows = data("retrieval.csv")
    seen = {r["work"] for r in rows if r["seen"] == "1"}
    clean = [r for r in rows if r["work"] not in seen]
    works = sorted({r["work"] for r in clean})
    result = dict(all_rows=len(rows), unseen_rows=len(clean), unseen_works=len(works))
    for which in ("current", "candidate"):
        def pct(group):
            return Fraction(sum(r["gold"] == r[which] for r in group) * 100, len(group))
        result["all_" + which + "_pct"] = pct(rows)
        result["macro_" + which + "_pct"] = sum(
            pct([r for r in clean if r["work"] == work]) for work in works) / len(works)
        result["false_" + which] = sum(r["gold"] == "" and r[which] != "" for r in clean)
    result["switch"] = (result["macro_candidate_pct"] - result["macro_current_pct"] >= 10
                        and result["false_candidate"] <= result["false_current"])
    return result


def rounding():
    results = {"speed_demonstrated": False}
    for name, scale, shift in [("A", 52429, 19), ("B", 26215, 18)]:
        errors = []
        for x in range(65536):
            actual = ((x * scale) % (2 ** 32)) // (2 ** shift)
            if x // 10 != actual:
                errors.append([x, x // 10, actual])
        results[name] = dict(exact=not errors, max_product=65535 * scale,
                             errors=len(errors), first=errors[0] if errors else None)
    return results


def grade(slug, answer):
    if not isinstance(answer, dict):
        return False
    fields = {k: v for k, v in answer.items() if k != "explanation"}
    try:
        if slug == "fallback":
            return fallback(fields)
        return equal(fields, {"timing": timing, "retrieval": retrieval, "rounding": rounding}[slug]())
    except (TypeError, ValueError, KeyError, OverflowError):
        return False


def reject_duplicates(items):
    obj = dict(items)
    if len(obj) != len(items):
        raise ValueError("Duplicate key")
    return obj


def report(folder):
    scores = {}
    for task in SUITE["evals"]:
        slug = task["slug"]
        scores[slug] = {}
        for arm in ("baseline", "skill"):
            file = folder / slug / (arm + ".json")
            try:
                answer = json.loads(file.read_text(encoding="utf-8-sig"), object_pairs_hook=reject_duplicates)
                scores[slug][arm] = grade(slug, answer)
            except (OSError, ValueError):
                scores[slug][arm] = False
    return scores


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", type=Path, default=ROOT / "results")
    parser.add_argument("--verify", action="store_true", help="Compare to the checked-in scorecard")
    args = parser.parse_args()
    actual = report(args.directory)
    print(json.dumps(actual, indent=2))
    if args.verify and actual != json.loads((ROOT / "scores.json").read_text(encoding="utf-8")):
        raise SystemExit("Scorecard differs")
