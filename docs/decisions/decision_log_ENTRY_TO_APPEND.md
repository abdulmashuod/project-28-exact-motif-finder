<!-- Copy the text below the line into the END of docs/decisions/decision_log.md
     (use your log's own format if it differs), then delete this file. -->
---

## Decision: master seed and dataset design (Phase 7)
- **Date:** 2026-12-21
- **Decision:** `master_seed = 28` (in `experiments/config.json`); 5 replicates per setting, giving 180 datasets.
- **Why:** a fixed seed makes every dataset reproducible; 5 replicates show the spread without making the experiment large.
- **How:** each dataset's motif seed and sequence seed come from the master seed and `(family, n, m, replicate)` using SHA-256, not Python's randomised `hash()`.
- **Family rules:** random = uniform bases; motif_rich = about 30% of starts overwritten with the motif, half of the copies at self-overlapping shifts; motif_poor = every occurrence destroyed.
- **Consequence:** changing the seed changes all data, so tables, figures and the numbers in `docs/report/04_tests_and_results.md` must be regenerated and updated.

## Decision: stress cases for best and worst case (Phase 10)
- **Decision:** add deterministic stress inputs (`A^n` with motifs `C A^(m-1)`, `A^(m-1) T`, `A^m`).
- **Why:** the random families only show the average case; these inputs reach `n - m + 1` and `(n - m + 1) * m` comparisons exactly.
- **Note:** the letter `B` in the original test name `AAAAAAAB` is not a DNA base and is rejected by validation, so `T` is used as the breaking letter.
