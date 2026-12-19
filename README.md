# Research-Backed Development Loop

A coding-agent skill for deciding whether to keep an engineering change. It asks the agent to find a counterexample, compare against a credible baseline and leave you a test you can rerun. When a claim is mathematical, the skill explains how to check it in Lean and trace the gap between the theorem and the running program.

[Read the skill](skills/research-backed-development-loop/SKILL.md) · [Install](#install) · [Run the experiments](#replay-the-evidence) · [Agent evaluations](#does-the-skill-help) · [How it developed](HISTORY.md)

## Try one question

> Use $research-backed-development-loop to decide whether we should replace sorting with a histogram for our 16-bit sensor data. Preserve exact results. Tell me when the change pays for itself.

The [Rust experiment](examples/sensor-spread/) found two reasons to narrow the change. A 32-bit total can overflow with just **513 readings**, and the histogram takes about **19 times as long** as sorting on a 256-reading block. On 65,536 unsorted full-width readings, it reduced median paired runtime by about **91%**. These are measurements from one machine with compiler overflow checks enabled.

[![Sorting took about one microsecond on 256 readings and roughly 500 on 65,536 readings. The histogram took about 18 and 44 microseconds respectively. Each panel has its own scale.](assets/sensor-runtime.svg)](examples/sensor-spread/)

[Lean proves](examples/sensor-spread/Spread.lean) why 513 is the first failing size. [The raw timings](examples/sensor-spread/observations.csv) show the performance trade-off. A [follow-up build](examples/sensor-spread/diagnostic.md) changed the decision on sorted input.

## Install

The installable directory follows the [Agent Skills specification](https://agentskills.io/specification). The experiments and evaluations stay outside it.

**With the [Skills CLI](https://github.com/vercel-labs/skills)**, run this in your project.

~~~sh
npx skills add Jericoz-JC/research-backed-development-loop --skill research-backed-development-loop
~~~

**In Codex**, ask the built-in installer for the skill directory.

~~~text
$skill-installer install https://github.com/Jericoz-JC/research-backed-development-loop/tree/main/skills/research-backed-development-loop
~~~

**For a pinned copy**, download the [skill-only ZIP from v0.1.0](https://github.com/Jericoz-JC/research-backed-development-loop/releases/tag/v0.1.0) and extract the enclosed folder into your agent's skills directory. Keep the references, helper and license together. Review the instructions and code before use.

## When to use it

Use it when a concrete observation could change a decision. Skip it for routine edits and general summaries.

| Question | What to ask the agent to leave behind |
| --- | --- |
| Can this compiler rewrite replace the existing code? | A failing boundary case, compiled output, matched measurements and a rule for accepting the change. [C example](examples/ceiling-division/) |
| Do the service and client agree on a message format? | A published fixture that can expose a shared mistake in the writer and reader. [Go and Web Crypto example](examples/gcm-interop/) |
| Does the new ranker work on unseen documents? | A split by underlying work, both denominators and an accounting of incorrect answers and abstentions. [Retrieval exercise](evals/evals.json) |
| Does a shortcut preserve every answer? | A tiny counterexample or a proof with explicit assumptions, plus a check of the implementation. [Proof guide](skills/research-backed-development-loop/references/proofs.md) |

For a benchmark, the optional [Python helper](skills/research-backed-development-loop/scripts/paired.py) reports paired changes, wins, ties, quartiles and order effects. It uses only the standard library. See [the CSV format](skills/research-backed-development-loop/references/performance.md#optional-paired-summary).

## Does the skill help?

We ran **24 fresh agent sessions** using the same model across conditions. Each problem had an ordinary run and one explicitly requesting the skill. The prompts, scoring code, original answers and limitations are public.

- [Structured pilot](evals/) — both conditions passed all four tasks.
- [Test design](evals/mutations/) — each agent could write five tests per function. The ordinary suites detected 31 of 32 planted faults. The skill suites detected 32. Reversing which condition started first produced the same scores on the same tasks.

The entire difference came from **one scheduling bug**. Both agents tested reservations that continued past closing time. Only the skill-requested suites made a wrong implementation give a different answer. That is a useful review technique. These small, high-scoring pilots do not establish a general improvement in agent performance.

## Replay the evidence

Clone the full repository for the experiments. The skill-only ZIP contains just the installable package.

~~~sh
git clone https://github.com/Jericoz-JC/research-backed-development-loop.git
cd research-backed-development-loop
python -B -m unittest discover -s tests -v
~~~

Python 3.10+ can run the offline suite with no model, network access or third-party package. For individual reports, run any of the following from the repository root.

~~~sh
python -B evals/grade.py --verify
python -B evals/mutations/replay.py
python -B examples/sensor-spread/replay.py
python -B examples/ceiling-division/replay.py
~~~

The [Rust](examples/sensor-spread/), [C](examples/ceiling-division/) and [interoperability](examples/gcm-interop/) notes describe fresh builds, proof checking and library checks. Fresh timings will vary.

## Origin and license

Developed by [Jericoz-JC](https://github.com/Jericoz-JC) with coding agents. The [development history](HISTORY.md) traces the work from evidence-aware search to the standalone skill and records where the first predictions failed. [Citation metadata](CITATION.cff) is available for research use.

[MIT](LICENSE) © 2026 Jericoz-JC. Keep the copyright and permission notice with copies or substantial portions. The license applies to this repository. Linked projects and external documents retain their own terms.
