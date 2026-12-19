"""Stage only a task's prompt, fixture and optional skill in a fresh directory."""
import argparse
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SUITE = json.loads((ROOT / "evals.json").read_text(encoding="utf-8"))
TASKS = {task["slug"]: task for task in SUITE["evals"]}
ARMS = ("baseline", "skill")


def prepare(slug, arm, output):
    task = TASKS[slug]
    if arm not in ARMS:
        raise ValueError("Unknown condition")
    output.mkdir(parents=True, exist_ok=False)
    for name in task["files"]:
        shutil.copyfile(ROOT / "files" / name, output / name)
    if arm == "skill":
        src = ROOT.parent / "skills" / SUITE["skill_name"]
        shutil.copytree(src, output / "skill", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    condition = ("Read and apply skill/SKILL.md. Use supporting files in skill/ as needed."
                 if arm == "skill" else "Use your normal approach without loading any skills.")
    prompt = (condition + "\n\n" + task["prompt"]
              + "\n\nPut your answer in answer.json as a JSON object. "
                "The schema below describes types. Use actual JSON values. "
                "Use at least two decimal places of accuracy for percentages. "
                "Keep the explanation under 100 words. Do not include paths, agent details or private information.\n\n"
              + json.dumps(task["schema"], indent=2) + "\n")
    (output / "task.txt").write_text(prompt, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=TASKS)
    parser.add_argument("condition", choices=ARMS)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    prepare(args.task, args.condition, args.directory)
