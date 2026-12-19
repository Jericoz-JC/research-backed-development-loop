# A correct rewrite missed its speed target

Should a library change how it divides two unsigned 32-bit integers and rounds up? **Keep the widened baseline as the general default.** The replacements compute the same mathematical result. Their timing depends on the inputs and the code the compiler can emit.

## Replay the decision

From the repository root, run `python -B examples/ceiling-division/replay.py` with Python 3.10 or later. The [replay](replay.py) uses the skill's [paired measurement helper](../../skills/research-backed-development-loop/scripts/paired.py) to read [the first run](original.csv) and [the repeat](repeat.csv). All 512 pairs are present. Missing, duplicate or out-of-order assignments fail validation. The raw durations are batch nanoseconds.

## Find a failure before measuring speed

For a nonnegative numerator `n` and a **positive** divisor `d`, the [baseline](trial.c) widens the addition in `(n + d - 1) / d` to 64 bits. Perform that addition in 32 bits instead and `n = 2, d = 4,294,967,295` gives 0. The answer should be 1. The harness keeps this broken control to check that it catches a real arithmetic mistake.

Two alternatives avoid that overflow.

- **B** adds one when the remainder is nonzero, using `n / d + (n % d != 0)`.
- **C** handles zero separately, using `n ? (n - 1) / d + 1 : 0`.

[Lean](Trial.lean) proves both arithmetic identities and a bound by the numerator for natural numbers. From this folder, use Lean 4.19.0 and `lean -DwarningAsError=true Trial.lean` to check the three proofs and display their axioms. All three report `propext` and `Quot.sound`. The statements leave C conversions, compiler behavior and hardware outside the proof.

For the C correspondence, `n + d` fits in 33 bits, the baseline widens before adding, and a positive divisor prevents subtraction underflow. In B and C the quotient plus its increment is at most `n`. C guards the subtraction. Each batch sum is below 2^54. The [harness](bench.py) checks all three working implementations against exact Python arithmetic on 65,280 small pairs, 156 boundary pairs and 131,072 generated pairs. That is 196,508 comparisons per implementation plus the overflow control. Inputs can repeat.

## Where the decision changed

The [plan](plan.txt) requires a median runtime reduction of at least 5%, at least 12 wins in 16 paired observations and positive median gains in both execution orders, on **each** of two seeds. The table shows the median of `100 × (baseline − candidate) / baseline` across matched pairs. Positive means shorter runtime.

| Candidate | Workload | First 303 | First 404 | Repeat 303 | Repeat 404 | Meets rule in both runs |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| B | Full range | 8.04% | 7.88% | 3.10% | 8.11% | No |
| B | Small operands | 0.23% | 0.02% | 0.12% | −0.39% | No |
| B | Half zero | 4.14% | 4.16% | 4.11% | 3.82% | No |
| B | Constant 10 | −105.78% | −106.03% | −106.15% | −102.64% | No |
| C | Full range | 6.76% | 6.98% | 6.58% | 7.24% | Yes |
| C | Small operands | −0.17% | −0.22% | −0.55% | −0.03% | No |
| C | Half zero | 51.28% | 51.23% | 50.56% | 50.52% | Yes |
| C | Constant 10 | −47.06% | −48.85% | −45.36% | −47.04% | No |

On the first repeat seed, B won 15 of 16 full-range pairs but missed the minimum useful improvement. When the compiler knew the divisor was 10, B took roughly twice as long as the baseline. C's largest gain came when about half the numerators were zero. A caller that can identify its workload could test a narrower change.

The original rule applied separately to each two-seed trial. Comparing consistency across runs was an additional check. The repeat used the same generated inputs and a clean rebuild, so it tests repeatability on one machine. A fresh workload is still needed to judge transfer.

## Collect fresh measurements

Run these commands in a scratch copy of this folder on Windows x86-64 with Clang and LLD on PATH. The original target was `x86_64-w64-windows-gnu` with Clang 15.0.1. The code uses Clang's exact-width built-in types and Windows DLL exports. Match Python to the DLL architecture, keep assertions enabled and use a trusted build directory. The harness writes `times.csv`.

~~~powershell
clang -std=c11 -O3 -Wall -Werror -S trial.c -o trial.s
clang -std=c11 -O3 -Wall -Werror -c trial.c -o trial.obj
lld -flavor link /dll /noentry /out:trial.dll trial.obj
python -B bench.py
python -B replay.py times.csv
~~~

Each timed call scans 16,384 input pairs 256 times and returns a checked sum. A compiler barrier separates repetitions. The order alternates AB, BA after warmup. Both runs used the same Ryzen 7 9700X machine under normal load and default affinity. The generated assembly and object files matched across builds. Timing used Python's `perf_counter_ns` around the call through `ctypes`. This measures warm throughput. Application latency, other CPUs and other compilers remain open.

This experiment evaluates the C variants. The [agent pilot](../../evals/) asks whether loading the skill changes an agent's decisions.
