---
name: research-backed-development-loop
license: MIT
description: Investigate a falsifiable engineering claim through primary research, controlled experiments, counterexamples, and formal verification where applicable. Use for evidence-backed optimization, compiler or C changes, algorithm design, quantitative evaluation, and research audits when a decision depends on measurable results. Skip routine edits and generic literature summaries.
---

# Research-backed development loop

Resolve a decision. State the strongest claim that survives testing, preserve what would reproduce or disprove it, and make the authorized change if warranted. A negative result can settle the decision.

## Frame the test

- Separate **behavior** that must stay correct, **measured improvement** worth the cost, and **generalization** to new inputs. Name the unit, denominator, failure model and deployment boundary. A surviving link, a supporting passage and an independent source answer different questions.
- Freeze the baseline and evaluator before searching. Record the input or generator revision, toolchain, commands, seeds, cutoff or resource budget, acceptance rule and stopping condition. Reproduce the baseline first. Include both a simple reference implementation for correctness and a credible incumbent for performance. If a baseline or evaluator was wrong, retain the correction and rerun *both* sides.
- Trace the closest published method and strongest objection to primary sources when the decision relies on research. For each relevant result, identify its assumptions, the mechanism to transfer, and the local observation that would falsify it. Credit the existing result separately from a local adaptation. Keep private inputs out of external searches.

## Run the shortest informative loop

1. Predict the failure or improvement. Try the cheapest decisive check first. Construct a small failing example for the shortcut and a positive control for the reference. Check that the evaluator catches a deliberately broken variant.
2. Change one mechanism or isolate its contribution with an ablation. Compare against a separately implemented oracle when possible. Exercise downstream behavior, ties, empty cases, reversals and combined failures. If an optimization skips work, compare complete outputs and any later operations that depend on the omitted state.
3. Minimize each discrepancy while preserving it. Save the input, expected and actual outputs and replay command as a regression. Reject, repair or narrow the claim, then rerun from the same starting state. Preserve unrelated user work.
4. For a universal invariant, seek a counterexample before proving it. For an empirical win, measure variance and regressions at a matched budget. Use the applicable notes below. A proof, a finite check, a benchmark and an independent evaluation support different assertions.
5. Stop tuning when the decision is settled or the agreed budget is exhausted. Run a clean confirmation on untouched groups if available. Any example inspected during development now belongs to the development set. Account for all trials, including failed hypotheses and inconclusive measurements.

Read only the relevant references.

- [Lean and counterexamples](references/proofs.md) for quantified guarantees, model boundaries and proof audits.
- [Performance and compilation](references/performance.md) for C, generated code and paired benchmarks. The optional [paired summary](scripts/paired.py) reads numeric measurements offline.
- [Evaluation and transfer](references/evaluation.md) for retrieval, data-dependent behavior, held-out groups and chronological tests.

## Share work without sharing the answer

When the user authorizes agents, separate candidate design, reference construction and attempted falsification where useful. Give the independent check the contract and inputs before the proposed answer. Use distinct files or scratch directories. A second model reading the same labels is a correlated check. Resolve disagreements with a minimal replay and rerun the decisive test yourself. Apply the same separation of methods when working alone.

## Hand back the decision

Report what changed, what failed, and what evidence justifies **keep**, **reject**, or **inconclusive**. Give the absolute baseline, candidate, paired difference and denominator for quantitative claims. Identify the hardest surviving counterexample and the important untested case. Include the exact replay command and paths to evidence. Retain a compact trial record for longer runs.

| Candidate and version | Prediction and acceptance rule | Inputs and budget | Observation or witness | Decision and remaining assumption |
| --- | --- | --- | --- | --- |

A successful experiment alone does not authorize release, external data sharing, further spending, or changing production settings.
