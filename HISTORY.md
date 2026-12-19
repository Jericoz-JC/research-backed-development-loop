# How the loop developed

The practical question behind this skill was simple. **What would convince us to throw away a promising optimization?** The following history describes how the method took shape. The [Git history](https://github.com/Jericoz-JC/research-backed-development-loop/commits/main/) begins at the standalone extraction. The earlier work is described through public examples.

## 1. Search exposed a problem with the question

In [Edessa Research](https://www.edessa.app/papers.html), a connection between two historical figures could survive the removal of a source even when the remaining passages no longer supported a particular detail. A later quotation could preserve a text without adding a second independent witness.

Try the [Nicene Creed example](https://www.edessa.app/engine.html?case=19&omit=main#experiment). A note preserving the precise wording ranked 87th out of 105 after withdrawal. Removing that quotation changes the answer again. The [example about Dionysius](https://www.edessa.app/engine.html?case=9&omit=none#experiment) shows a different trap. A passage can mention the right people and still describe the teaching relationship in the opposite direction.

Those examples led to a habit that travels beyond search. Define what must survive before compressing a result, and test the later operation that depends on the discarded information. A cache that preserves the first result may fail when asked to preserve the first *supporting* result. In the [public Engine experiment](https://www.edessa.app/engine.html), retaining three more ranked positions changed what the cache could reproduce. The comparisons reuse 24 rankings and depend on supplied labels.

## 2. Quantitative work added a stopping rule

Repeated experiments in other software raised a second problem. A result could improve because the changed algorithm was better, because related examples appeared on both sides of a split, or because a benchmark kept running until a favorable result appeared.

The [evaluation notes](skills/research-backed-development-loop/references/evaluation.md) ask which units can share information, when data became available and which inputs remain untouched. The [performance notes](skills/research-backed-development-loop/references/performance.md) ask for matched inputs, competing implementations, the smallest worthwhile effect and a stopping rule. A negative result belongs in the record.

## 3. A C example changed the recommendation

In the [ceiling-division trial](examples/ceiling-division/), a quotient-and-remainder rewrite passed the full-range speed rule on two seeds. On a clean rebuild, one median improvement fell to 3.10%, below the agreed 5%. With a constant divisor the same rewrite took roughly twice as long as the incumbent. Lean still verified the arithmetic identities.

That separation became central to the skill. Keep a mathematical statement, the implementation checks, the benchmark and the transfer claim distinct. The original measurements and repeat were preserved together.

## 4. The public package separated the method from the evaluation

On 19 December 2026 the [standalone package](https://github.com/Jericoz-JC/research-backed-development-loop/commit/dba3a5fdd6641a0d4f8952fab1b833b02b32321a) started with a short instruction file, optional references and a paired-measurement script. Only that directory is needed for installation. Public exercises use synthetic data, published reference values and locally generated measurements.

The first [four-task evaluation](evals/) put the calculations and scoring rules in Git before collection. Both conditions got every decision right. We had tested whether the agents could follow a detailed brief. We learned very little about which checks they would choose for themselves.

## 5. Make the test design observable

The [second evaluation](evals/mutations/) gave the agent a function contract and five test cases to spend. We could now measure whether its tests exposed a known defect. All but one of 32 planted faults were caught in both conditions. The difference concerned a reservation crossing closing time. A [complete repeat](evals/mutations/repeat.md) reproduced that same small difference.

This result suggested a concrete review question. If the disputed behavior were silently removed, would a test actually fail? A test can include the relevant input and still miss the defect. Fresh problems from other maintainers are the next useful check on this finding.

## 6. Test transfer in new domains

A [Rust experiment](examples/sensor-spread/) connects a mathematical identity to a real implementation choice. The proof identifies the exact first overflow size. The measurements show why switching the implementation everywhere would be costly. A [Go and Web Crypto exercise](examples/gcm-interop/) uses a published example to catch a serialization mistake invisible to a local round trip.

These examples demonstrate how to apply the method. The separate agent evaluations are the evidence about using the skill.

## Related work and credit

The components have precedents. The [Agent Skills format](https://agentskills.io/specification) describes how to distribute the instructions and optional supporting files. Its [evaluation guide](https://agentskills.io/skill-creation/evaluating-skills) describes matched runs. [LLVM's benchmarking guidance](https://llvm.org/docs/Benchmarking.html), [Lean's proof validation notes](https://lean-lang.org/doc/reference/latest/ValidatingProofs/) and [PIT's mutation-testing introduction](https://pitest.org/quickstart/basic_concepts/) cover methods used here.

Nearby projects include the [ECC benchmark optimization loop](https://github.com/affaan-m/ECC/blob/main/skills/benchmark-optimization-loop/SKILL.md), [Opum's proof skills](https://github.com/opum-ai/proof-skills) and [autoresearch](https://github.com/karpathy/autoresearch). The contribution here is a compact way to connect those kinds of checks to one engineering decision, with runnable examples, counterexamples and public pilot results. No priority claim is made for the underlying techniques.
