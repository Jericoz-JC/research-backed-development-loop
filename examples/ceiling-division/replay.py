"""Replay the two recorded trials using the bundled skill. Python 3.10+, no dependencies."""
import csv
import io
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "skills" / "research-backed-development-loop" / "scripts"))
from paired import compare

SEEDS = ("303", "404")
GROUPS = ("full", "small", "zeros", "ten")
VARIANTS = ("b", "c")
ROWS = {(seed, group, candidate, i) for seed in SEEDS for group in GROUPS
        for candidate in VARIANTS for i in range(16)}


def summarize(source):
    text = io.StringIO(newline="")
    table = csv.writer(text)
    table.writerow(("stratum", "pair", "order", "baseline", "candidate"))
    seen = set()
    with source.open("r", newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, strict=True)
        if reader.fieldnames != "seed stratum variant pair order baseline_ns candidate_ns".split():
            raise ValueError("Unexpected trial columns")
        for r in reader:
            tag = (r["seed"], r["stratum"], r["variant"], int(r["pair"]))
            if None in r or tag not in ROWS or tag in seen:
                raise ValueError(f"Unexpected or duplicate observation {tag}")
            seen.add(tag)
            if not all(r[field] and r[field].isascii() and r[field].isdecimal() and int(r[field]) > 0
                       for field in ("baseline_ns", "candidate_ns")):
                raise ValueError(f"Invalid duration at {tag}")
            if r["order"] != ("AB", "BA")[tag[-1] % 2]:
                raise ValueError(f"Wrong order at {tag}")
            table.writerow(("/".join(tag[:3]), tag[3], r["order"], r["baseline_ns"], r["candidate_ns"]))
    if seen != ROWS:
        raise ValueError(f"Missing {len(ROWS - seen)} observations")
    text.seek(0)
    return compare(text)["strata"]


def qualifies(row):
    return (row["pairs"] == 16 and row["wins"] >= 12 and row["median_gain_pct"] >= 5
            and all(part["pairs"] == 8 and part["median_gain_pct"] > 0
                    for part in row["by_order"].values()))


def show(sources):
    trials = [summarize(source) for source in sources]
    for source, trial in zip(sources, trials):
        print(f"\n{source.name}    Positive percent means shorter runtime.")
        print("candidate  workload  seed  base ns/item   new ns/item   paired gain   wins   decision")
        for candidate in VARIANTS:
            for group in GROUPS:
                for seed in SEEDS:
                    row = trial[f"{seed}/{group}/{candidate}"]
                    base = row["baseline_median"] / (16384 * 256)
                    new = row["candidate_median"] / (16384 * 256)
                    print(f"{candidate.upper():9} {group:9} {seed:4}  {base:12.3f}  {new:12.3f}"
                          f"  {row['median_gain_pct']:11.2f}%   {row['wins']:2d}/16  "
                          f"{'pass' if qualifies(row) else 'hold'}")
    print("\nMet the original rule on both seeds in every supplied run")
    for candidate in VARIANTS:
        passed = [group for group in GROUPS if all(qualifies(trial[f"{seed}/{group}/{candidate}"])
                  for trial in trials for seed in SEEDS)]
        print(candidate.upper(), ", ".join(passed) or "none")


if __name__ == "__main__":
    files = [Path(p) for p in sys.argv[1:]] or [HERE / name for name in ("original.csv", "repeat.csv")]
    show(files)
