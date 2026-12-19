# Performance and compilation

Define the metric that matters for the workload. A reduction in scored records, written rows or instructions is a mechanism. Measure the end-to-end effect separately. Include setup, rebuild, storage, memory, cache state and amortization over the expected number of operations when relevant.

## Before timing C or compiler changes

- Fix the target, ABI, toolchain, flags, link settings, inputs, output contract and permitted numeric error. Compare like optimization levels and check what the compiler already does. Inspect emitted IR or assembly when the argument depends on a branch, vectorization, inlining or an eliminated operation.
- Check integer promotions and wrap, signed overflow, division and shift bounds, pointer lifetime, alignment, aliasing, overlapping regions, memory order and floating-point assumptions as applicable. A looser arithmetic contract requires explicit justification. Define what happens at the boundary.
- Run differential checks on the optimized build. Add instrumented or sanitized runs when supported. Keep their timings separate. For an LLVM-to-LLVM transformation, [Alive2](https://github.com/AliveToolkit/alive2) can provide bounded translation checks within its supported semantics. State its limits.

## Collect evidence

Use identical workloads, seed and measurement region. Consume outputs, check a checksum against the reference and keep setup outside the timed region unless it belongs to the decision. Size batches above timer resolution. Warm up both builds when measuring steady state. Alternate or randomize execution order within paired blocks. Preserve raw durations and disclose system load, CPU, affinity, caches, sample size and exclusions that matter. Avoid changing machine-wide settings without authorization.

Use [LLVM's benchmarking notes](https://llvm.org/docs/Benchmarking.html) and [Google Benchmark's guide](https://github.com/google/benchmark/blob/main/docs/user_guide.md) for applicable techniques. Keep throughput and latency separate. Split constant and variable inputs, small and large workloads or hot and cold cases where results may reverse. Inspect dispersion and order effects, not just the fastest run.

## Optional paired summary

Use `python path/to/scripts/paired.py samples.csv` with positive measurements in one unit. Add `--higher` for throughput. Each row is one matched pair. Each stratum identifies a homogeneous workload, and the order records which implementation ran first. Example data below are illustrative only.

```csv
stratum,pair,order,baseline,candidate
warm,1,AB,42.5,40.3
warm,2,BA,41.7,40.8
```

The script reports absolute medians and paired percent changes, their interquartile range, wins, ties and order splits. A is baseline and B is candidate. Positive change means improvement in the chosen direction. An empty order arm or a tiny sample is a limitation. This descriptive report cannot establish independence, statistical significance, correctness or production impact. Define the useful effect size and uncertainty procedure appropriate for the workload before tuning.
