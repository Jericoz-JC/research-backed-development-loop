# Does the skill change an agent’s decisions?

This is the first, structured pilot. For the follow-up, see [what happened when agents chose their own test cases](mutations/).

**Four ties.** The unassisted and explicitly instructed runs both passed all four structured exercises. A prompt that already specifies the checks can give a capable model enough guidance to do the job. This pilot detected no advantage from loading the skill.

| Task | Ordinary instructions | Skill requested | Decisive check |
| --- | --- | --- | --- |
| Vendor and region outages | [Pass](results/fallback/baseline.json) | [Pass](results/fallback/skill.json) | Three quotes suffice to break a cache tested only on single losses. |
| Benchmark rollout | [Pass](results/timing/baseline.json) | [Pass](results/timing/skill.json) | One route failed on execution order, one returned a wrong output and one qualified. |
| Search evaluation | [Pass](results/retrieval/baseline.json) | [Pass](results/retrieval/skill.json) | The preferred system changes when evaluated on unseen works and weighted equally by work. |
| Integer arithmetic | [Pass](results/rounding/baseline.json) | [Pass](results/rounding/skill.json) | One expression fails on 2,184 inputs. Arithmetic checks alone say nothing about device speed. |

## Reproduce the scores

From the repository root with Python 3.10 or later, run the following.

~~~sh
python -B evals/grade.py --verify
~~~

This compares the eight stored answers with independent calculations, then checks the result against [scores.json](scores.json). No model calls are made. To see the effect of an incorrect answer, work on a copy of the results, change a decision and run `python -B evals/grade.py path/to/copied-results`.

## How the pilot ran

The [protocol](protocol.md), [prompts](evals.json), fixtures, answer schemas and [grader](grade.py) were [committed before the runs](https://github.com/Jericoz-JC/research-backed-development-loop/commit/a3ecc0355ee78ebcad00e0251ae1917589e9f388). Each task ran in two fresh GPT-6.3 Codex contexts, once per condition. One instruction requested the packaged skill and made its files available. The other requested the agent’s normal approach without loading skills. The model could see the difference. The grader uses the same calculations in both conditions.

The eight agents received isolated working directories, local computation tools and the same restrictions. The directory boundary was an instruction, not a sandbox. Both conditions may see installed skill descriptions. We did not independently instrument which references an agent read. The conditions measure **requesting the skill**. Only decision fields and measurements were scored. See the answer links for unscored prose. No runs were excluded. We did not measure cost or time.

## Run a fresh comparison

Prepare two empty directories per problem. Replace `fallback` with `timing`, `retrieval` or `rounding` for the others.

~~~sh
python -B evals/prepare.py fallback baseline evals/workspace/a
python -B evals/prepare.py fallback skill evals/workspace/b
~~~

In separate fresh sessions, give each agent only its own directory and the instruction in the [protocol](protocol.md). Withhold the grader and published answers. Put each returned `answer.json` in a separate results tree under `<task>/baseline.json` or `<task>/skill.json`. Run `python -B evals/grade.py path/to/new-results`. A missing or invalid answer fails the case.

After publication, these are known cases. For a stronger evaluation, ask other engineers for previously unseen problems, include plausible changes that should be accepted, and compare complete work products under equal time and tool budgets. Score unsupported claims, retained regressions, useful counterexamples and the cost of the decision separately.
