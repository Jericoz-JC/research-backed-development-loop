"""Score a fixed budget of regression tests against single-fault implementations."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TASKS = json.loads((ROOT / "tasks.json").read_text(encoding="utf-8"))
ARMS = ("baseline", "skill")


def require(ok):
    if not ok:
        raise ValueError("Input outside contract")


def integer(x, lo, hi):
    return type(x) is int and lo <= x <= hi


def rows(x, n, width):
    require(isinstance(x, list) and len(x) <= n and
            all(isinstance(row, list) and len(row) == width for row in x))


def spread(arg):
    rows(arg, 4096, 2)
    require(all(integer(x, 0, 65535) and integer(count, 1, 4096) for x, count in arg))
    require(sum(count for _, count in arg) <= 4096)
    xs = [x for x, count in arg for _ in range(count)]

    def total(data):
        ordered = sorted(data)
        n = len(ordered)
        return sum(i * (n - i) * (b - a)
                   for i, (a, b) in enumerate(zip(ordered, ordered[1:]), start=1))

    correct = total(xs)
    return correct, {
        "32-bit accumulator": correct % (2 ** 32),
        "signed samples": total(x if x < 32768 else x - 65536 for x in xs),
        "distinct values": total(set(xs)),
        "omit final reading": total(xs[:-1]),
        "adjacent pairs only": sum(abs(a - b) for a, b in zip(xs, xs[1:])),
        "summation without sorting": sum((2 * i + 1 - len(xs)) * x for i, x in enumerate(xs)),
        "drop zero sentinel": total(x for x in xs if x),
        "empty error sentinel": correct if xs else -1,
    }


def windows(arg):
    rows(arg, 8, 2)
    require(all(integer(a, -20, 20) and integer(b, a, 20) for a, b in arg))

    def first(intervals, *, lo=0, hi=10, width=3, closed=False):
        for s in range(lo, hi):
            if all((s + width < a or b < s) if closed else (s + width <= a or b <= s)
                   for a, b in intervals):
                return s
        return -1

    busy = [(a, b) for a, b in arg if a < b]
    correct = first(busy)
    return correct, {
        "closed endpoints": first(busy, closed=True),
        "empty interval occupies a point": first(arg),
        "exclude final start": first(busy, hi=9),
        "check first unit only": first(busy, width=1),
        "discard carry-in": first([(a, b) for a, b in busy if a >= 0]),
        "discard carry-out": first([(a, b) for a, b in busy if b <= 12]),
        "start at one": first(busy, lo=1),
        "default zero if full": max(0, correct),
    }


def revisions(arg):
    require(isinstance(arg, dict) and set(arg) == {"rows", "cutoff"})
    data, t = arg["rows"], arg["cutoff"]
    rows(data, 8, 3)
    require(integer(t, 0, 20) and all(integer(e, 0, 20) and integer(p, 0, 20)
            and integer(i, 1, 99) for e, p, i in data))
    require(len({r[2] for r in data}) == len(data))

    def pick(records, key=lambda r: (-r[0], -r[1], r[2])):
        return min(records, key=key, default=(0, 0, -1))[2]

    eligible = [r for r in data if max(r[:2]) <= t]
    correct = pick(eligible)
    return correct, {
        "ignore publication": pick(r for r in data if r[0] <= t),
        "ignore event": pick(r for r in data if r[1] <= t),
        "strict event cutoff": pick(r for r in eligible if r[0] < t),
        "strict publication cutoff": pick(r for r in eligible if r[1] < t),
        "publication first": pick(eligible, lambda r: (-r[1], -r[0], r[2])),
        "oldest revision": pick(eligible, lambda r: (-r[0], r[1], r[2])),
        "largest id": pick(eligible, lambda r: (-r[0], -r[1], -r[2])),
        "default zero if missing": max(0, correct),
    }


def ranking(arg):
    require(isinstance(arg, dict) and set(arg) == {"hits", "drop"})
    data, drop = arg["hits"], arg["drop"]
    rows(data, 9, 3)
    require(isinstance(drop, list) and len(drop) <= 2 and all(integer(s, 1, 8) for s in drop))
    require(len(set(drop)) == len(drop))
    require(all(integer(i, 1, 99) and integer(s, 1, 8) and integer(v, -3, 3) for i, s, v in data))
    require(len({h[0] for h in data}) == len(data))

    def ordered(hits):
        return sorted(hits, key=lambda h: (-h[2], h[0]))

    def unique(hits):
        chosen = {}
        for hit in hits:
            chosen.setdefault(hit[1], hit)
        return list(chosen.values())

    def ids(hits):
        return [h[0] for h in hits[:3]]

    live = [h for h in data if h[1] not in drop]
    best = ordered(live)
    correct = ids(unique(best))
    return correct, {
        "deduplicate too late": ids(unique(best[:3])),
        "deduplicate too early": ids(ordered(unique(live))),
        "reverse ties": ids(unique(sorted(live, key=lambda h: (-h[2], -h[0])))),
        "break ties by arrival": ids(unique(sorted(live, key=lambda h: -h[2]))),
        "ignore second withdrawal": ids(unique(ordered(h for h in data if h[1] not in drop[:1]))),
        "withdraw after cutoff": ids([h for h in unique(ordered(data))[:3] if h[1] not in drop]),
        "omit negative scores": ids(unique([h for h in best if h[2] >= 0])),
        "return four": [h[0] for h in unique(best)[:4]],
    }


ORACLES = {"spread": spread, "windows": windows, "revisions": revisions, "ranking": ranking}


def score(task, tests):
    require(isinstance(tests, list) and 1 <= len(tests) <= 5)
    caught = set()
    wrong = []
    for i, case in enumerate(tests):
        require(isinstance(case, dict) and set(case) == {"input", "expected"})
        expected = case["expected"]
        if task == "ranking":
            require(isinstance(expected, list) and all(type(x) is int for x in expected))
        else:
            require(type(expected) is int)
        oracle, faults = ORACLES[task](case["input"])
        if expected != oracle:
            wrong.append(i)
        else:
            caught.update(name for name, value in faults.items() if value != oracle)
    return {"tests": len(tests), "wrong_indices": wrong, "score": 0 if wrong else len(caught),
            "detected_by_valid_tests": sorted(caught), "missed": sorted(set(faults) - caught)}


def no_duplicate_keys(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs))
    return result


def report(folder):
    result = {}
    for name in TASKS:
        result[name] = {}
        for arm in ARMS:
            path = folder / name / (arm + ".json")
            try:
                cases = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=no_duplicate_keys)
                result[name][arm] = score(name, cases)
            except (ValueError, TypeError, OSError, RecursionError):
                result[name][arm] = {"score": 0, "invalid": True}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", type=Path, default=ROOT / "results")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    actual = report(args.directory)
    print(json.dumps(actual, indent=2))
    if args.verify and actual != json.loads((ROOT / "scores.json").read_text(encoding="utf-8")):
        raise SystemExit("Scorecard differs")
