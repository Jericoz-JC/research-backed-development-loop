"""Recreate both scorecards, then explain the scheduling result with a second oracle."""
import json
from pathlib import Path

from check_oracles import check
from score import ARMS, TASKS, report

ROOT = Path(__file__).resolve().parent


def first_free(reservations, discard_late=False):
    # Independent interpretation on 12 unit slots. Test each window as a bit mask.
    occupied = sum(1 << t for t in range(12) if any(
        a <= t < b for a, b in reservations if not discard_late or b <= 12))
    return next((start for start in range(10) if occupied & (7 << start) == 0), -1)


def explain(folder, arm):
    cases = json.loads((folder / "windows" / (arm + ".json")).read_text(encoding="utf-8-sig"))
    for index, case in enumerate(cases):
        rows = case["input"]
        correct, faulty = first_free(rows), first_free(rows, True)
        if correct != case["expected"]:
            raise ValueError(f"Independent scheduling check failed at {folder.name}/{arm}/{index}")
        if any(start < 12 < end for start, end in rows):
            print(f"  {arm} test {index + 1}: correct {correct}, discarded reservation {faulty}")


def replay():
    check()
    for directory, scorecard in (("results", "scores.json"), ("repeat", "repeat-scores.json")):
        folder = ROOT / directory
        actual = report(folder)
        if actual != json.loads((ROOT / scorecard).read_text(encoding="utf-8")):
            raise ValueError(f"Scorecard differs for {directory}")
        print(f"\n{directory:12} baseline  skill")
        for name in TASKS:
            print(f"{name:12} {actual[name]['baseline']['score']:8} {actual[name]['skill']['score']:6}")
        totals = [sum(item[arm]["score"] for item in actual.values()) for arm in ARMS]
        print(f"{'Total':12} {totals[0]:8} {totals[1]:6}")
        for arm in ARMS:
            explain(folder, arm)


if __name__ == "__main__":
    replay()
