# Before running the sensor experiment

**Decision.** Should we replace sorting with a histogram for the exact sum of pairwise absolute differences in an immutable block of unsigned 16-bit readings? The sample Gini mean difference divides this sum by the number of unordered pairs when there are at least two observations. The integer numerator is the contract here. Count repeated readings separately. Empty and singleton blocks return zero.

## Methods

- **Reference.** Enumerate every unordered pair on small inputs. Use an independent linear prefix formula after sorting to check larger inputs. The reference is outside the timer.
- **Incumbent.** Copy, use Rust's `sort_unstable`, and weight each successive gap by the number of pairs crossing it. Keep the copy because the input is immutable.
- **Candidate.** Create a fresh 65,536-bin histogram, count the readings and sum the product of the counts on either side of every threshold. Include allocation, initialization and disposal for both methods. No tuning, dispatch or buffer reuse.
- **Prediction.** Dense, unsorted, wide blocks amortize the full scan. Small blocks and already ordered data favor sorting. A narrow distribution may help either implementation.
- **Acceptance.** Check both methods against the oracle. Find a concrete failure for a control using a 32-bit accumulator and show where the mathematical identity applies. A wrong output disqualifies the method.

## Timing protocol

Use the stable Rust compiler for x86-64 Windows GNU with `--edition=2021 -C opt-level=3 -C overflow-checks=yes` and no external crates. Record version, CPU and timer. Use the default CPU target and process affinity. Warm both paths once per workload and consume results with `black_box`. Check each timed batch's sum against the reference.

For each seed, use exactly four synthetic blocks in this order. Make the ordered block by sorting a copy of the wide block. Generate the others with the specified implementation in the benchmark. Reuse one block across all paired repetitions of that workload.

| Block | Readings | Distribution | Calls per timed batch |
| --- | ---: | --- | ---: |
| small | 256 | Full width | 128 |
| wide | 65,536 | Full width | 4 |
| narrow | 65,536 | Low 8 bits | 4 |
| ordered | 65,536 | Sorted wide block | 4 |

Take 16 consecutive pairs per block, alternating AB and BA. A denotes sorting and B denotes the histogram. Use seed 731 for the first set and seed 1907 for confirmation. Keep every observation. Compute the median of the paired runtime reductions relative to A. Report absolute medians, wins and the two order medians.

Adopt per workload only if **both seeds** meet all three conditions. Require at least 10% median reduction, at least 12 of 16 wins and positive median reduction for each execution order. A blanket change requires all four workloads to qualify. Stop after both seeds. This is a local decision rule for matched timings on repeated data. It does not establish an optimum crossover size, production throughput or statistical independence.
