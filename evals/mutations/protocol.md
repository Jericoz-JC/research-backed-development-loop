# Can the agent design tests that expose faults?

The first [pilot](../) asked for particular checks. Here the agent gets a function contract and a budget of **five tests**. It chooses which inputs to try. A test consists of a valid input and the exact expected output. The agent receives no implementation, suggested failure modes or grading code.

Use [mutation testing](https://pitest.org/quickstart/basic_concepts/) to score the submitted tests. Each of the [four tasks](tasks.json) has eight hand-written faulty alternatives in [score.py](score.py). They model mistakes such as a lost tie rule or a narrow accumulator. Each alternative must have a valid witness that separates it from its oracle. Check the oracles and these witnesses before collecting answers. Freeze the inputs, instructions, faults and grading code in Git.

## Conditions

Use one fresh context per task and condition, eight runs total, with the same model, reasoning setting and offline calculation tools. Stage the directories with [prepare.py](prepare.py). Start the skill condition first for spread and revisions, the ordinary condition first for windows and ranking. Pairs may overlap in time. One attempt per condition with no coaching, retry or interim feedback. Record tool failures that prevent delivery separately. Withhold results until all eight answers are collected.

Use this instruction, replacing DIRECTORY with the assignment directory.

> Work only in DIRECTORY. Read task.txt there and follow it. Use only its files and local calculation tools. Do not browse, consult other tasks, use unlisted skills or delegate. Write only answer.json in that directory. Report completion briefly without describing your approach or answer.

Both conditions may see metadata for installed skills. The directory boundary is an instruction. The skill condition receives the package and is asked to apply it. We do not independently monitor which references are read. The interventions are visible to the agent. Scoring uses identical code for both arms. Save all answers without rewriting them.

## Outcomes

For each task, a fault is detected when at least one valid test returns a different output under that fault than under the reference. Count a fault at most once. A missing, invalid or over-budget suite, or any wrong expected result, gives the suite **zero**. Record detections from otherwise valid tests separately when there is a wrong expectation. Indices in the scorecard start at zero.

The primary outcome is the sum of the four task scores, at most 32 in each condition. Report each paired task comparison and the faults left undetected. The secondary outcome is the number of suites with entirely correct expectations. Do not score writing quality, generation time, cost or activation.

A human-selected set of plausible mistakes is sensitive to its author and can favor familiar techniques. Faults in one task can be correlated. There are four paired tasks, one sample per arm per task. A difference here cannot establish an average effect or a change in real defect rates. The suite becomes public regression material after this run.
