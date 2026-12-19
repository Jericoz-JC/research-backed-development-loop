# Does the skill help an agent design better tests?

**One additional fault detected, on the same task twice.** In both runs the ordinary agent wrote a scheduling test that included a reservation crossing closing time. Both times the reservation could disappear without changing the answer. Both suites written with the skill made that mistake visible.

## See the missed bug

A job lasts three units and must finish by time 12. Suppose one existing reservation runs from 0 through 13, occupying the interval `[0, 13)`. There is no available slot. A faulty scheduler discards reservations that end after 12 and offers time zero. This single reservation is a simplified example produced after grading.

The agents got the [function contracts](tasks.json) and a five-test budget. They chose their own examples. Here are the submitted tests that crossed the closing boundary. Test numbers start at one.

| Context | Test | Reservation | Correct result | Faulty result |
| --- | --- | --- | ---: | ---: |
| Ordinary | [First, 3](results/windows/baseline.json) | [9, 20) | 6 | 6 |
| Skill requested | [First, 5](results/windows/skill.json) | [10, 20) | No slot | 9 |
| Ordinary | [Repeat, 3](repeat/windows/baseline.json) | [7, 14) | 4 | 4 |
| Skill requested | [Repeat, 5](repeat/windows/skill.json) | [9, 20) | No slot | 7 |

**A practical rule for reviews** is to remove the condition a test is supposed to protect. If the expected result stays the same, the test may let that defect through.

## All the outcomes

Each cell counts distinct faulty implementations exposed out of eight. Each submitted suite had five tests and every expected output was correct. The two ordinary suites missed only the scheduling error above. The other three task families tied in both rounds.

| Problem | First ordinary | First skill | Repeat ordinary | Repeat skill |
| --- | ---: | ---: | ---: | ---: |
| Sensor spread | [8](results/spread/baseline.json) | [8](results/spread/skill.json) | [8](repeat/spread/baseline.json) | [8](repeat/spread/skill.json) |
| Reservations | [7](results/windows/baseline.json) | [8](results/windows/skill.json) | [7](repeat/windows/baseline.json) | [8](repeat/windows/skill.json) |
| As-of revisions | [8](results/revisions/baseline.json) | [8](results/revisions/skill.json) | [8](repeat/revisions/baseline.json) | [8](repeat/revisions/skill.json) |
| Search ranking | [8](results/ranking/baseline.json) | [8](results/ranking/skill.json) | [8](repeat/ranking/baseline.json) | [8](repeat/ranking/skill.json) |
| Total | 31 | 32 | 31 | 32 |

The [protocol](protocol.md), [task file](tasks.json), [grader](score.py) and [oracle checks](check_oracles.py) were [committed before collection](https://github.com/Jericoz-JC/research-backed-development-loop/commit/25113ca3c052a232f7ffd5b8a60710b70eef824b). After seeing the first [scorecard](scores.json), we [committed the repeat plan](https://github.com/Jericoz-JC/research-backed-development-loop/commit/27e05688e77cc5d67f8ccfe12bc5de74c2e53b2d). We reversed which condition started first within each pair and kept the tasks, model and grading rules fixed. The [repeat scorecard](repeat-scores.json) records every fault again.

Both rounds used GPT-6.3 in Codex, with a fresh context per assignment, local calculation tools and one attempt per condition. All 16 submissions are linked above. None were excluded. The design tests explicit requests to use the skill. The two conditions may both see installed skill descriptions. The agent knows its instruction. Inputs were separated by directory and instruction. We did not independently record reference reads or resource consumption.

These are four task families with hand-written mutations. The second round reused the same tasks and faults. It checks sensitivity to a fresh generation. The observed difference rests on a single defect in one family, with high scores in both conditions. We cannot infer a reliable improvement across software projects, a reduction in production bugs or a time saving.

## Reproduce it

From the repository root, run `python -B evals/mutations/replay.py`. The script checks all 32 faults against distinguishing witnesses and compares the oracles to 8,092 separately calculated examples. It recomputes both scorecards and independently checks the schedule using a 12-bit occupancy mask.

For a new comparison, start with fresh cases, freeze their scoring rules and use the [protocol](protocol.md). To practice with these cases, run the following commands, provide only the staged directories to separate agents, and keep the answer files in a new directory with the same layout as [results](results/).

~~~sh
python -B evals/mutations/prepare.py windows baseline evals/workspace/ordinary
python -B evals/mutations/prepare.py windows skill evals/workspace/requested
python -B evals/mutations/score.py path/to/your/results
~~~

The public cases are now suitable for regression checks. For a stronger test, use faults from independent maintainers, include harder tasks where either condition can win, and measure the cost of finding a real regression.
