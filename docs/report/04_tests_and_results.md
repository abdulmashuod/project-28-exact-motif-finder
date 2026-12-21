# 4. Tests and Results

> The numbers below come from the data generated with `master_seed = 28`. Re-run
> the commands in `06_reproduction_and_acknowledgement.md` to regenerate them.

## Named tests (expected vs observed)
Run with `python -m pytest -q`: **109 passed, 1 skipped** (the skipped one is an old placeholder
in `tests/test_algorithm.py`). Expected values were derived by hand; "observed" is the actual output.

| Test (file) | Input (sequence, motif) | Expected | Observed |
|---|---|---|---|
| `test_empty_sequence` (edge cases) | `""`, `A` | positions `[]`, 0 comparisons, 0 starts | same |
| `test_one_character_sequence` | `A`, `A` / `A`, `C` | `[0]`, 1 comparison / `[]`, 1 comparison | same |
| `test_empty_motif_rejected` | `ACGT`, `""` | `ValidationError` | same |
| `test_motif_longer_than_sequence` | `ACG`, `ACGT` | `[]`, 0 comparisons, 0 starts | same |
| `test_no_match` | `ACGTACGT`, `GGG` | `[]`, 7 comparisons, 6 starts | same |
| `test_single_exact_match` | `GGGATCCGG`, `ATC` | `[3]`, 9 comparisons, 7 starts | same |
| `test_multiple_matches` | `ACGACGACG`, `ACG` | `[0, 3, 6]`, 13 comparisons | same |
| `test_overlapping_matches` | `ATATA`, `ATA` / `AAAA`, `AA` | `[0, 2]`, 7 / `[0, 1, 2]`, 6 | same |
| `test_repeated_single_character_sequence` | `AAAAAA`, `AAA` | `[0, 1, 2, 3]`, 12 comparisons | same |
| `test_motif_equals_whole_sequence` | `ACGT`, `ACGT` | `[0]`, 4 comparisons, 1 start | same |
| `test_invalid_sequence_characters` / `test_invalid_motif_characters` | `ACXT`, `acgt`, `AC GT`, `ACG1`, `ACGN`, `ACGB` / `AN`, `a`, `A C`, `AU`, `A1` | `ValidationError` | same |
| `test_stress_case_AAAAAAAB` | `AAAAAAAA`, `AAAT` (and `AAAAAAAT`, `AAT`) | `[]`, 20 comparisons, 5 starts (and `[5]`, 18, 6) | same |
| `test_trace_atata_ata_by_hand` (tracing) | `ATATA`, `ATA` | matched `[T, F, T]`, comparisons `[3, 1, 3]` | same |
| `test_oracle` (exhaustive) | all texts of length 0-6 x all motifs of length 1-3 | algorithm = oracle | same (about 460,000 cases) |
| `test_hand_created` | 23 valid and 7 invalid hand-designed cases | positions, comparisons and starts as listed in `data/hand_created/cases.json` | same |
| data, runner, analysis, stress tests | generated data, results files, stress inputs | valid, reproducible, never overwritten, exact predictions | same |

## Operation counts
**Setup.** 3 families x 4 values of `n` (50, 100, 200, 400) x 3 values of `m` (2, 4, 8) x 5 replicates = **180 datasets**, master seed 28.
- *random:* every base uniform over A, C, G, T.
- *motif_rich:* random background with about 30% of the starts overwritten by the motif (half placed at self-overlapping shifts).
- *motif_poor:* random background with every occurrence destroyed, so the motif occurs 0 times.

**Correctness of the runs:** for all 180 datasets the positions equalled both the oracle's and the stored expected positions (**180 of 180 correct**).

**Mean comparisons for n = 400** (5 replicates each):

| family | m | mean comparisons | per start position | mean matches | fraction of worst case |
|---|---|---|---|---|---|
| random | 2 | 498.8 | 1.250 | 25.2 | 0.625 |
| random | 4 | 523.0 | 1.317 | 1.6 | 0.329 |
| random | 8 | 517.6 | 1.317 | 0.0 | 0.165 |
| motif_rich | 2 | 549.0 | 1.376 | 89.2 | 0.688 |
| motif_rich | 4 | 674.2 | 1.698 | 53.6 | 0.425 |
| motif_rich | 8 | 725.8 | 1.847 | 26.4 | 0.231 |
| motif_poor | 2 | 490.2 | 1.229 | 0.0 | 0.614 |
| motif_poor | 4 | 532.6 | 1.342 | 0.0 | 0.335 |
| motif_poor | 8 | 521.6 | 1.327 | 0.0 | 0.166 |

(Worst-case bound for `n = 400`: 798, 1588, 3144 for `m = 2, 4, 8`.)

**Average comparisons per start position (all n, all replicates):**

| family | m = 2 | m = 4 | m = 8 |
|---|---|---|---|
| random | 1.263 | 1.322 | 1.329 |
| motif_rich | 1.404 | 1.818 | 1.971 |
| motif_poor | 1.214 | 1.307 | 1.337 |
| derived expectation, uniform random DNA | 1.250 | 1.332 | 1.333 |

**Bounds.** In all 36 settings and all 180 runs, the measured comparisons were between
`n - m + 1` and `(n - m + 1) * m` (about 16% to 73% of the worst-case count).

**Stress cases** (`results/tables/stress_cases.md`), for every `(n, m)`:

| case | text | motif | predicted comparisons | measured |
|---|---|---|---|---|
| best_no_match | `A^n` | `C A^(m-1)` | `n - m + 1` | exactly as predicted (36 of 36 runs, all cases together) |
| worst_no_match | `A^n` | `A^(m-1) T` | `(n - m + 1) * m` | exactly as predicted |
| worst_all_match | `A^n` | `A^m` | `(n - m + 1) * m` | exactly as predicted |

Example: `n = 400`, `m = 8` gives 393 comparisons in the best case and 3144 in the worst case.

## Timing (optional, secondary)
Method: `time.perf_counter()`, 1 warm-up run, 5 measured runs, **median**, started with
`python scripts/run_experiments.py --timing`. The timing is taken in the experiment runner, never in the algorithm,
and includes validation and counter overhead. Results: `results/tables/timing_summary.md` and `results/figures/time_vs_n.png`.
Timing is secondary evidence because it depends on the machine; the environment (Python version,
platform, processor, git commit) is stored in each `results/raw/*_info.json`.
Machine used: TODO (copy from the `_info.json` of your timing run).

## Trace
Output of `format_trace(trace_search("ATATA", "ATA"), "ATA")`; it agrees with the hand trace in `03_correctness.md` (3 + 1 + 3 = 7 comparisons):

```
Position 0
DNA substring: ATA
Motif: ATA
Comparisons:
A == A
T == T
A == A
Result: MATCH

Position 1
DNA substring: TAT
Motif: ATA
Comparisons:
T != A
Result: NO MATCH

Position 2
DNA substring: ATA
Motif: ATA
Comparisons:
A == A
T == T
A == A
Result: MATCH
```

## Tables / figures
Tables (`results/tables/`): `comparisons_by_family_n_m.md/.csv` (all 36 settings), `theory_check.md`, `stress_cases.md/.csv`, `timing_summary.md`.
Figures (`results/figures/`): `comparisons_vs_n.png`, `comparisons_vs_m.png`, `comparisons_per_alignment_by_family.png`, `stress_cases.png`, `time_vs_n.png`.
The figures are supporting evidence; they do not prove the complexity.
