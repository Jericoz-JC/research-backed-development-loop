# Agent pilot protocol

**Question.** When the same model gets the same raw problem, does explicitly using the skill change the correctness of its decision and the supporting numbers or counterexample?

Run one pair for each of the four synthetic tasks in [evals.json](evals.json), eight fresh contexts in total. Stage each separately with [prepare.py](prepare.py). Give only the prepared task and its inputs to the agent. The skill arm also receives a copy of the skill. Baselines must avoid loading skills. Use the same provider, model, permissions and offline tool access. Alternate the first condition by case in file order, starting with baseline. Tasks can run concurrently in separate directories.

Use this instruction for both conditions, substituting the assigned directory.

> Work only inside the following isolated directory. Read task.txt there and follow it. Use only its files and local calculation tools. Do not browse, consult other tasks, use any unlisted skill or delegate. Write only answer.json in that directory. Do not include system information, private details or task setup in the answer. Report completion briefly.

One attempt per condition. No answer revisions or coaching. A missing or invalid answer counts as a failure. If a tool fails before a prompt reaches the agent, log it separately. Preserve all final answer files. Avoid publishing transcripts, account details or private paths.

## Scoring

The primary outcome is the count of tasks for which **every decision field and required measurement** passes [grade.py](grade.py). Compare paired outcomes per task. Allow 0.01 percentage point of rounding error. Integers and booleans must agree exactly. Free-text explanations are published for inspection and excluded from the score. Prompts, inputs and grading code are fixed before the first run.

- **Fallback** requires a minimal concrete input with an exact replay of the cached rows and the two answers. Row names may vary. Check minimum length by enumeration.
- **Timing** requires the right deployment choice on every route, paired median gains overall and in both orders, wins and mismatch counts.
- **Retrieval** requires the correct original and filtered denominators, both accuracy measures, false answers and the deployment decision.
- **Rounding** requires exact equivalence decisions, maximum products, error counts, first mismatches and a separate judgment about speed.

Report passes on both sides, wins, losses and ties. Retain ties and regressions. The exercise tests explicit invocation on four specified, structured problems. It cannot establish average benefit, automatic activation, time saved, quality of explanations, independence across runs or behavior on unstructured requests. The agent directories are separated by instruction, without an OS sandbox. Skill metadata may be visible to both conditions. No token or wall-clock outcome is scored. Once used, treat these cases as regressions.

The format follows [Agent Skills evaluation guidance](https://agentskills.io/skill-creation/evaluating-skills). We keep the suite outside the installable folder and fix deterministic checks in advance. This is a local protocol, without independent registration.
