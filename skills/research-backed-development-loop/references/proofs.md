# Formal claims and counterexamples

Choose a checkable proposition. State input types, admissible values, quantifiers, ordering and tie rules, the observer and the permitted actions. A statement of sufficiency, one of necessity and a tight worst-case bound require different arguments.

## Attempt to break it

- Write an independent, obviously correct slow definition. Exhaust tiny domains before sampling larger ones. Try minimal widths, empty inputs, repeated identities, hidden collisions and several individually harmless actions together.
- Keep a failure as the smallest executable witness you can obtain. A counterexample to a conjecture can become a theorem about when it fails. Explain any strengthened premise in domain terms and verify that actual callers enforce it. Test that at least one realistic input satisfies the hypotheses.
- For an upper bound, search for an attaining construction. For a minimum representation, specify whether it must reproduce ordered identities, values, coverage, bits, or runtime. A proof about one of these need not imply the others.

## Check the proof

Use the project's pinned Lean version and build path. In a Lake project, build the affected modules and use `lake env lean` for local checks. For a self-contained file importing Std, use the matching `lean -DwarningAsError=true File.lean`. Record the version and module or target. Compile fresh dependencies when stale artifacts could mask a failure.

Read the elaborated theorem statement. Check quantifier order, vacuous premises, weakened equality and accidental extra hypotheses. Examine `#print axioms MyNamespace.result` for each headline and imported trust assumptions. Treat placeholders, `sorryAx`, circular dependencies or unreviewed axioms as open obligations. Report exceptional reliance on native evaluation, imported code or external solvers. Use the project's stated trust policy. See [Lean's proof validation guidance](https://lean-lang.org/doc/reference/latest/ValidatingProofs/).

## Connect the theorem to the program

Map each formal type, predicate and operation to the implementation. Identify unverified parsing, normalization, numeric width, provenance, evaluation order and concurrency. Compare an executable model or independent reference with the actual code on generated and real inputs. If the formal result uses natural numbers while C wraps, give bounds for **every intermediate**, conversions included, or formalize the machine-width operations directly.

Report the theorem, tool and assumptions separately from the differential test, performance observations and unresolved correspondence to the compiled binary. If formal verification is infeasible, state the specific gap and preserve the executable checks without describing them as a proof.
