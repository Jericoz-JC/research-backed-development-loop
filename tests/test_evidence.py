"""Offline regression tests. All fixtures are public, local and deterministic."""
import csv
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "research-backed-development-loop"
C = ROOT / "examples" / "ceiling-division"
RUST = ROOT / "examples" / "sensor-spread"
EVAL = ROOT / "evals"
MUT = EVAL / "mutations"


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(path, *args):
    return subprocess.run([sys.executable, "-B", str(path), *args], cwd=ROOT, text=True,
                          encoding="utf-8", capture_output=True, check=True).stdout


paired = load(SKILL / "scripts" / "paired.py")
c_replay = load(C / "replay.py")
rust_replay = load(RUST / "replay.py")
grade = load(EVAL / "grade.py")
score = load(MUT / "score.py")


class MeasurementTests(unittest.TestCase):
    def compare(self, rows, **kwargs):
        header = "stratum,pair,order,baseline,candidate\n"
        return paired.compare(io.StringIO(header + rows), **kwargs)["strata"]

    def test_pair_first_and_order_effect(self):
        data = self.compare("x,1,AB,10,9\nx,2,AB,20,18\nx,3,BA,1,8\n")["x"]
        self.assertEqual(data["median_gain_pct"], 10)
        self.assertEqual(data["by_order"]["BA"]["median_gain_pct"], -700)
        self.assertEqual((data["wins"], data["ties"], data["losses"]), (2, 0, 1))
        self.assertEqual((data["baseline_median"], data["candidate_median"]), (10, 9))

    def test_ratio_of_medians_can_disagree(self):
        data = self.compare("x,1,AB,100,130\nx,2,BA,1,2\nx,3,AB,200,3\n")["x"]
        self.assertEqual((data["baseline_median"], data["candidate_median"]), (100, 3))
        self.assertEqual(data["median_gain_pct"], -30)

    def test_direction_and_missing_order(self):
        groups = self.compare("x,1,AB,5,6\ny,1,BA,7,7\n", higher=True)
        self.assertEqual(groups["x"]["median_gain_pct"], 20)
        self.assertIsNone(groups["x"]["by_order"]["BA"]["median_gain_pct"])
        self.assertIsNone(groups["x"]["gain_pct_q1_q3"])
        self.assertEqual(groups["y"]["ties"], 1)

    def test_reject_bad_inputs(self):
        for bad in ("", "x,1,AA,3,4", "x,1,AB,3", "x,1,AB,3,4,5", "x,1,AB,3,4\nx,1,BA,5,6",
                    "x,,AB,3,4", "x,1,AB,0,4", "x,1,BA,3,-1", "x,1,BA,nan,4",
                    "x,1,AB,3,Inf", "x,1,AB,1e-305,1e300"):
            with self.subTest(bad=bad), self.assertRaises((ValueError, csv.Error)):
                self.compare(bad)
        with self.assertRaises(ValueError):
            paired.compare(io.StringIO("b,a\n3,2\n"))

    def test_cli_higher(self):
        with tempfile.TemporaryDirectory() as folder:
            csv_path = Path(folder) / "sample.csv"
            csv_path.write_text("stratum,pair,order,baseline,candidate\nx,1,AB,50,60\n", encoding="utf-8-sig")
            result = json.loads(run(SKILL / "scripts" / "paired.py", "--higher", str(csv_path)))
            self.assertEqual(result["strata"]["x"]["wins"], 1)


class Replays(unittest.TestCase):
    def test_c_adoption(self):
        trials = [c_replay.summarize(C / name) for name in ("original.csv", "repeat.csv")]
        self.assertEqual(sum(row["pairs"] for trial in trials for row in trial.values()), 512)
        target = "303/full/b"
        self.assertTrue(c_replay.qualifies(trials[0][target]))
        self.assertFalse(c_replay.qualifies(trials[1][target]))
        self.assertEqual(trials[1][target]["wins"], 15)
        self.assertIn("B none\nC full, zeros", run(C / "replay.py"))

    def test_rust_adoption(self):
        main = rust_replay.summarize(RUST / "observations.csv")
        follow = rust_replay.summarize(RUST / "diagnostic.csv")
        self.assertEqual(rust_replay.adopted([main]), ["wide", "narrow", "ordered"])
        self.assertEqual(rust_replay.adopted([main, follow]), ["wide", "narrow"])
        self.assertEqual(follow["1907/ordered"]["wins"], 13)
        self.assertAlmostEqual(follow["1907/ordered"]["median_gain_pct"], 9.32, places=2)
        self.assertIn("Met the rule throughout: wide, narrow", run(RUST / "replay.py"))

    def test_no_cherry_picking(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "trial.csv"
            for loader, source in ((c_replay, C / "repeat.csv"), (rust_replay, RUST / "observations.csv")):
                lines = source.read_text(encoding="utf-8").splitlines()
                for broken in (lines[:-1], lines + [lines[-1]],
                               [lines[0], lines[1].replace(",AB,", ",BA,"), *lines[2:]]):
                    path.write_text("\n".join(broken), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        loader.summarize(path)

    def test_figure_tracks_measurements(self):
        script = "from figure import FIGURE, render\nif FIGURE.read_text(encoding='utf-8') != render(): raise SystemExit(1)"
        subprocess.run([sys.executable, "-B", "-c", script], cwd=RUST, check=True)

    def test_layout_control(self):
        output = run(ROOT / "examples" / "gcm-interop" / "check.py", "--layout-only")
        self.assertIn("failed the 76-byte wire contract", output)


class Graders(unittest.TestCase):
    def test_frozen_scorecards(self):
        run(EVAL / "grade.py", "--verify")
        run(MUT / "replay.py")
        for folder in (MUT / "results", MUT / "repeat"):
            outcomes = score.report(folder)
            for arm, want in (("baseline", 31), ("skill", 32)):
                self.assertEqual(sum(v[arm]["score"] for v in outcomes.values()), want)
            self.assertEqual(outcomes["windows"]["baseline"]["missed"], ["discard carry-out"])

    def test_changed_decisions_fail(self):
        for task, path in (("timing", ["routes", "feed", "ship"]), ("retrieval", ["switch"]),
                           ("rounding", ["speed_demonstrated"]), ("fallback", ["sufficient"])):
            answer = json.loads((EVAL / "results" / task / "skill.json").read_text(encoding="utf-8-sig"))
            self.assertTrue(grade.grade(task, answer))
            obj = answer
            for key in path[:-1]:
                obj = obj[key]
            obj[path[-1]] = not obj[path[-1]]
            self.assertFalse(grade.grade(task, answer))

    def test_malformed_answers(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "windows"
            path.mkdir()
            for sample in ("[", "[]", "null", '[{"input":[],"expected":0,"expected":1}]',
                           '[{"input":[],"expected":true}]', '[{"input":[[4,1]],"expected":0}]'):
                (path / "baseline.json").write_text(sample, encoding="utf-8")
                result = score.report(Path(folder))["windows"]
                self.assertTrue(result["baseline"]["invalid"])
                self.assertTrue(result["skill"]["invalid"])

    def test_validity_and_budget(self):
        self.assertEqual(score.score("windows", [{"input": [[0, 13]], "expected": 0}])["score"], 0)
        self.assertIn("discard carry-out", score.score(
            "windows", [{"input": [[0, 13]], "expected": -1}])["detected_by_valid_tests"])
        with self.assertRaises(ValueError):
            score.score("windows", [{"input": [], "expected": 0}] * 6)

    def test_prepare_isolates_and_preserves(self):
        with tempfile.TemporaryDirectory() as folder:
            for root, name, files in ((EVAL, "timing", {"task.txt", "timing.csv"}), (MUT, "windows", {"task.txt"})):
                prepare = load(root / "prepare.py").prepare
                for arm in ("baseline", "skill"):
                    path = Path(folder) / name / arm
                    prepare(name, arm, path)
                    self.assertEqual({p.name for p in path.iterdir()}, files | ({"skill"} if arm == "skill" else set()))
                    if arm == "skill":
                        self.assertEqual((path / "skill" / "SKILL.md").read_bytes(), (SKILL / "SKILL.md").read_bytes())
                    with self.assertRaises(FileExistsError):
                        prepare(name, arm, path)


if __name__ == "__main__":
    unittest.main()
