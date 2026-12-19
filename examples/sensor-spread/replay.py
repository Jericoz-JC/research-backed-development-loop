"""Replay paired sensor timings from CSV. Python 3.10+, no dependencies."""
import csv
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "skills" / "research-backed-development-loop" / "scripts"))
from paired import compare

CALLS = {"small": 128, "wide": 4, "narrow": 4, "ordered": 4}
SEEDS = (731, 1907)


def summarize(path):
    schedule = [(f"{seed}/{name}", str(pair), ("AB", "BA")[pair % 2])
                for seed in SEEDS for name in CALLS for pair in range(16)]
    with path.open(encoding="utf-8-sig", newline="") as stream:
        result = compare(stream)["strata"]
        stream.seek(0)
        rows = list(csv.DictReader(stream, strict=True))
    if [(r["stratum"], r["pair"], r["order"]) for r in rows] != schedule:
        raise ValueError("The recorded pairs differ from the planned schedule")
    if not all(r[k].isascii() and r[k].isdecimal() and int(r[k]) > 0
               for r in rows for k in ("baseline", "candidate")):
        raise ValueError("Expected positive whole nanoseconds")
    return result


def qualifies(row):
    return (row["pairs"] == 16 and row["median_gain_pct"] >= 10 and row["wins"] >= 12
            and all(o["pairs"] == 8 and o["median_gain_pct"] > 0 for o in row["by_order"].values()))


def adopted(trials):
    if not trials:
        raise ValueError("Need at least one set of paired measurements")
    return [name for name in CALLS
            if all(qualifies(trial[f"{seed}/{name}"]) for trial in trials for seed in SEEDS)]


def show(paths):
    trials = [summarize(path) for path in paths]
    for path, trial in zip(paths, trials):
        print(f"\n{path.name}    Median times per block in microseconds. Positive gain is faster.")
        print("seed  workload     sort     bins     paired gain    wins      AB       BA")
        for seed in SEEDS:
            for name, calls in CALLS.items():
                row = trial[f"{seed}/{name}"]
                a, b = [row[k + "_median"] / (1000 * calls) for k in ("baseline", "candidate")]
                ab, ba = [row["by_order"][k]["median_gain_pct"] for k in ("AB", "BA")]
                print(f"{seed:4}  {name:7}  {a:8.3f} {b:8.3f} {row['median_gain_pct']:11.2f}%"
                      f"    {row['wins']:2}/16 {ab:8.2f}% {ba:8.2f}%")
        print("Met the rule for both seeds:", ", ".join(adopted([trial])) or "none")
    print("\nMet the rule throughout:", ", ".join(adopted(trials)) or "none")


if __name__ == "__main__":
    files = [Path(p) for p in sys.argv[1:]] or [HERE / f for f in ("observations.csv", "diagnostic.csv")]
    show(files)
