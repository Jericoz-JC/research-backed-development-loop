# The 513th reading

A sensor produces blocks of unsigned 16-bit readings. We need the sum of the absolute differences between all unordered pairs of positions. This is the numerator of the [sample Gini mean difference](https://www.itl.nist.gov/div898/software/dataplot/refman2/auxillar/gmd.htm) when divided by the number of pairs. The two engineering decisions are how wide the accumulator must be and whether to replace sorting.

**Use a wide accumulator.** A 32-bit total can overflow at just 513 readings. **Keep sorting for small blocks.** The histogram was substantially faster on both large unsorted workloads in this experiment. Ordered data missed the adoption rule in one follow-up measurement.

## Replay in under a minute

From the repository root, run `python -B examples/sensor-spread/replay.py`. This uses Python 3.10+ and the [packaged measurement helper](../../skills/research-backed-development-loop/scripts/paired.py). It validates both schedules and recomputes the decisions from [the original timings](observations.csv) and [the compiler follow-up](diagnostic.csv). No compiler is needed to replay them.

## A counterexample with a proof of minimality

Consider the readings `[0, 2, 2, 5]`. The six pair distances sum to 15. Draw a cut after each integer from 0 through 4. For each cut, count the readings on one side and multiply by the count on the other. The products are 3, 3, 3, 3 and 3. Each pair contributes once per integer threshold separating its readings. Equal readings never cross a cut.

With at most 512 readings, the largest possible product per threshold is 256 × 256. There are only 65,535 thresholds. The total is at most **4,294,901,760**, just below 2³². A block with 256 zeros and 257 readings of 65,535 has total **4,311,678,720**. A deliberately narrow accumulator returns **16,711,424**. This is the first block size where a 32-bit unsigned total can fail.

The [Lean model](Spread.lean) proves the threshold identity for any bounded list of natural numbers, a general size bound, safety through 512 and the 513-reading witness. From this directory, run `lean -DwarningAsError=true Spread.lean` with Lean 4.19.0 and its standard library. The file prints the axioms for all four statements. The first three report `propext` and `Quot.sound`. The existential witness also reports `Classical.choice`.

The [Rust implementations](spread.rs) accept blocks up to 65,536 readings each. A bin can contain 65,536 entries, so counts use `u32`. Products and the total use `u64`. Each product is bounded by 32,768², and summing over all thresholds stays below 2⁴⁶. Even 128 such totals would fit in `u64`. The sorted version groups consecutive equal cuts into one gap. Its subtraction follows sorting and each gap product is bounded by the same overall limit.

Lean checks the mathematical model. The Rust executable separately exhausts the 1,365 blocks of length zero through five over four boundary values, checks four larger boundary blocks and compares timed outputs against an independent prefix formula using `u128`. The prefix check shares the standard sort with the incumbent. Direct pair enumeration provides an additional independent check on small blocks.

## Should a histogram replace sorting?

The [plan](plan.md) was [committed before timing](https://github.com/Jericoz-JC/research-backed-development-loop/commit/71460de). The incumbent copies the immutable input, sorts it and weights each gap. The candidate creates a fresh 256 KiB histogram and visits all 65,535 thresholds. Both pay for memory allocation. A histogram has a fixed scan cost, even for a block with two readings.

The rule requires at least 10% median paired runtime reduction, at least 12 wins in 16 pairs and a positive median in each order, **on each seed**. Each cell below reports the two seeds, 731 and 1907. Times are median microseconds per block. The reduction is the median of the per-pair percentages, so it can differ from the ratio of the displayed medians.

| Workload | Sorting, µs | Histogram, µs | Paired reduction | Original decision |
| --- | ---: | ---: | ---: | --- |
| 256 full-width | 0.992 / 0.932 | 18.550 / 18.271 | −1772.50% / −1857.25% | Keep sorting |
| 65,536 full-width | 482.425 / 516.212 | 40.150 / 47.888 | 91.69% / 90.90% | Use histogram |
| 65,536 narrow | 218.438 / 232.625 | 36.337 / 49.700 | 83.39% / 79.58% | Use histogram |
| 65,536 ordered | 60.888 / 71.888 | 41.237 / 53.962 | 31.98% / 26.84% | Use histogram |

Sorting was expected to win on ordered input. After that prediction failed, a [separately planned follow-up](diagnostic.md) disabled compiler overflow checks while retaining explicit correctness assertions. On ordered input, the paired reductions were **38.56% and 9.32%**. The second seed won 13 of 16 pairs and missed the minimum useful change. Both large unsorted groups cleared the rule again. The small case again favored sorting. Separate launches also change load and CPU conditions, so these results cannot attribute the difference solely to one compiler flag.

## Run a fresh build

The recorded measurements used Rust 1.100.1 with LLVM 23.1.5 targeting `x86_64-pc-windows-gnu` on a Ryzen 7 9700X, Windows 11, normal load and default affinity. We used `Instant` and [black_box](https://doc.rust-lang.org/std/hint/fn.black_box.html), one warmup per path and alternating execution order. Each row records nanoseconds for 128 calls on small input or four calls on large input. The same block was reused within a group. One small and three large blocks per seed provide limited coverage. A production decision needs real input distributions, frequency of calls and memory pressure.

In this folder use these commands in a shell with UTF-8 redirection. For Windows PowerShell 5 use `./spread.exe | Set-Content -Encoding ascii fresh.csv` in place of the redirection line.

~~~sh
rustc --edition=2021 -D warnings -C opt-level=3 -C overflow-checks=yes spread.rs -o spread
./spread --check
./spread > fresh.csv
python -B replay.py fresh.csv
~~~

On Windows use `-o spread.exe` and invoke `./spread.exe`. The executable emits progress on standard error and CSV on standard output. To repeat the diagnostic, change `overflow-checks=yes` to `overflow-checks=no` and choose a new output file. The small block is a useful negative control for any claim of a universal speedup.
