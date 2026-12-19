# A planned repeat after the first eight answers

The first [scorecard](scores.json) had one differing task. The ordinary scheduling tests missed the implementation that drops all reservations ending after closing time. The tests from the skill condition caught that error. All other task scores tied.

A single run may be sensitive to sampling. Before collecting more answers, keep all four tasks, their test budgets, grading rules, model and tools unchanged. Run exactly **one more complete set** of eight fresh contexts. Use the [same instructions](protocol.md), reverse which arm starts first within each pair, and prepare separate directories. No answer feedback, coaching, tuning, extra retries, selective repetition or further rounds. This follow-up was chosen after seeing the first scorecard.

Store the second set in `repeat/` and report both sets separately, including wrong answers. Check whether the direction of the total difference and the missed scheduling error recur. Report any different surviving faults. Repeating these same four tasks probes sensitivity to sampling. It does not add four new task families or give an independent evaluation.
