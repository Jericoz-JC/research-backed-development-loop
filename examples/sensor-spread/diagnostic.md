# Follow-up after the first measurements

In the [original measurements](observations.csv), the histogram unexpectedly met the adoption rule even for a sorted full-width block. The Rust build explicitly enabled overflow checks. Does the conclusion for ordered data survive changing this compiler setting?

Keep the source, machine, CPU target, optimization level, seeds, order, sample counts, input blocks and decision criteria fixed. Change only `-C overflow-checks=yes` to `-C overflow-checks=no`. Re-run all four workloads once and retain every pair. The executable's explicit correctness assertions stay enabled. A different verdict for a workload means the decision is sensitive to the build conditions. Require agreement for a recommendation covering both builds.

These extra measurements reuse the first inputs and follow inspection of the initial results. They are exploratory. Separate program launches also allow load and clock frequency to change. A difference across the two launches cannot by itself isolate a causal effect of the flag.
