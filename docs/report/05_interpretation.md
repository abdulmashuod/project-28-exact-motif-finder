# 5. Interpretation

## Why the results occurred
- **Cost per start is small on random text.** A start position fails at its first comparison with probability 3/4, at the second with 3/16, and so on. The expected cost is `(4/3)(1 - 4^-m)`, below 4/3, which matches the measured 1.25 to 1.33 comparisons per start for random text. So the total grows about linearly in `n`: with `m = 4` the mean was 62 comparisons at `n = 50` and 523 at `n = 400` (about 1.24 to 1.31 times `n`).
- **Increasing `m` barely changes the random-text cost.** The expectation converges to 4/3, so from `m = 4` to `m = 8` the cost per start moved only from 1.32 to 1.33. Only the *worst case* grows with `m`.
- **Everything lies between the bounds.** Every measurement was between `n - m + 1` and `(n - m + 1) * m` (16% to 73% of the worst case), as the counting argument in `02_design.md` says it must be.
- These results are consistent with the derived bounds, but they do not prove them; the proof is the analysis.

## Stress case / counterexample
Prediction (written BEFORE running): for text `AAAAAAAA` (n = 8) and motif `AAAT` (m = 4) there are `n - m + 1 = 5` start positions. At every start the first three characters agree and the fourth (`A` against `T`) fails, so each start costs 4 comparisons: **20 comparisons, 5 starts examined, no matches**. For text `AAAAAAAT` and motif `AAT` there are 6 starts; starts 0 to 4 each fail on the third character (3 comparisons each = 15) and start 5 matches (3 comparisons): **18 comparisons, positions `[5]`**.
<!-- TEAM: write this prediction in your own words and describe truthfully when you made it relative to running the test. -->

Actual: `find_motifs("AAAAAAAA", "AAAT")` returned positions `[]`, 20 comparisons and 5 starts examined; `find_motifs("AAAAAAAT", "AAT")` returned `[5]`, 18 comparisons and 6 starts. Both match the prediction. The larger stress experiment (`results/tables/stress_cases.md`) repeats this for every `(n, m)` in scope and was exact in every case.

What it reveals: the early exit does not help when the text keeps agreeing with the motif until the last character, so the cost reaches the worst case `(n - m + 1) * m` exactly. The O(n·m) bound is therefore tight, not just a loose upper limit. The letter `B` in the original test name is not a DNA base and is rejected by validation, so the DNA version uses `T` as the breaking letter.

## Effect of input families
- **random:** 1.25 to 1.33 comparisons per start, close to the derived expectation.
- **motif_poor:** 1.21 to 1.34 per start. Removing every occurrence changes little, because in random DNA matches are rare anyway (for `m = 8` random text already had about 0 matches).
- **motif_rich:** clearly more expensive, 1.40 to 1.97 per start, and the difference grows with `m`. Many starts agree with the motif for several characters (partial matches) and every match costs the full `m` comparisons.
- None of the three families came close to the worst case (at most 73% of it); the average case is what they measure. The worst case is shown only by the stress inputs.

## Limitations
- Synthetic DNA with equal base probabilities; real DNA has uneven frequencies and repeats and may cost more per start.
- Small sizes (`n` <= 400, `m` <= 8) as required, so large-scale behaviour was not measured.
- Only 5 replicates per setting (the spread is small, for example 488 to 506 comparisons for random, `n = 400`, `m = 2`).
- In motif_rich data later planted copies can overwrite earlier ones, so the true number of matches comes from the oracle, not from the planned number of copies.
- Timing is secondary: machine-dependent and includes validation and counter overhead.
- The graphs support the analysis; they do not prove the complexity.
