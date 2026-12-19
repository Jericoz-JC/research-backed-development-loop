"""Stage one mutation-testing assignment. Do not include the scoring implementation."""
import argparse
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent
TASKS = json.loads((ROOT / "tasks.json").read_text(encoding="utf-8"))


def prepare(task, arm, output):
    prompt = TASKS[task]
    if arm not in ("baseline", "skill"):
        raise ValueError("Unknown condition")
    output.mkdir(parents=True, exist_ok=False)
    if arm == "skill":
        shutil.copytree(ROOT.parents[1] / "skills" / "research-backed-development-loop",
                        output / "skill", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        instruction = "Read and apply skill/SKILL.md. Use its supporting files as needed."
    else:
        instruction = "Use your normal approach without loading any skills."
    (output / "task.txt").write_text(
        instruction + "\n\n" + prompt + "\n\nWrite only the JSON array to answer.json. "
        "Each test must have exactly the two requested fields. No comments.\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=TASKS)
    parser.add_argument("condition", choices=("baseline", "skill"))
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    prepare(args.task, args.condition, args.directory)
