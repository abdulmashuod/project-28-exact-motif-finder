# Development Log

Keep newest entries at the bottom. At least 3 snapshots required (tie each to a
git commit hash if you like).

## Template
```
Date:
Question/Defect:
Attempted Change:
Observed Result:
Decision:
Next Step:
```

## Entries

### Entry 1
Date: 2026-10-04
Question/Defect: Need a repository skeleton that separates core, experiments, tests, UI.
Attempted Change: Created folder structure, stubs, docs templates (scaffolding assisted by an AI tool - declare in acknowledgement).
Observed Result: `pytest` runs: 1 passed, remaining tests skipped as TODO; placeholder scripts run.
Decision: Proceed to Phase 2 (validation).
Next Step: Implement and test `validate_sequence` / `validate_motif`.

### Entry 2
Date: 2026-11-09
Question/Defect: How should invalid input be rejected? The first version had
syntax and indentation errors and compared with `is None` instead of checking
the empty string.
Attempted Change: Fixed the syntax and indentation, and used `len(value) == 0`
for empty-string checks.
Observed Result: After saving the corrected file, validation tests passed:
10 passed and 16 skipped.
Decision: Validation was complete.
Next Step: Implement and test the Phase 3 matching loop.

### Entry 3
Date: 2026-11-09
Question/Defect: (1) The loop range excluded the final possible start position.
(2) A leftover line from the old docstring caused an IndentationError, which
stopped pytest importing the package, so every test file failed at collection.
Attempted Change: Changed the loop to `range(n - m + 1)` and removed the stray line.
Observed Result: ATATA/ATA now found the occurrence at start 2 as well;
the suite went to 11 passed, 15 skipped.
Decision: The inclusive window range was correct.
Next Step: Add hand-derived operation-counter tests.

### Entry 4
Date: 2026-11-24
Question/Defect: The operation counters had no independently checked evidence,
and the counter-test placeholder was skipped.
Attempted Change: Derived expected counts by hand for ATATA/ATA, ACGT/TT,
AAAA/AA, and ACG/ACGT; replaced the counter placeholder with explicit tests
and kept only the oracle placeholder skipped. The ATATA/ATA total (7) was
cross-checked against a figure from an AI tool; the other three cases were
derived by hand before running the tests.
Observed Result: `python -m pytest -v` passed with 13 tests passed and 14
tests skipped.
Decision: Counting must include every character evaluation, including the
mismatching comparison.
Next Step: Phase 5: implement trace_search and format_trace

### Entry 5
Date: 2026-12-06
Question/Defect: After implementing `trace_search` and `format_trace`, 4 of the
new tracing tests failed. The trace marked every window as MATCH: ATATA/ATA
gave [0, 1, 2] instead of [0, 2], ACGT/TT gave [0, 1, 2] instead of [], and
AAAAAAAT/AAT gave [0, 1, 2, 3, 4, 5] instead of [5]. The comparison totals and
the number of windows examined already agreed with `find_motifs`, so only the
`matched` flag was wrong.
Attempted Change: Read the mismatch branch. `break` came before the line that
should set `matched`, so that line never ran, and it used `==` (a comparison)
instead of `=` (an assignment). Changed the branch to `matched = False`
followed by `break`.
Observed Result: Before the fix: 4 failed, 16 passed, 14 skipped. After the
fix: [FILL IN the summary line from `python -m pytest -v`, e.g. "21 passed, 14
skipped"].
Decision: In the mismatch branch the result must be stored before the loop is
left. The consistency test (trace compared with `find_motifs`) is worth keeping
because the same loop is written twice and the two copies can drift apart. The
expected values in `test_trace_atata_ata_by_hand` ([True, False, True] and
3, 1, 3 comparisons) come from the hand trace in
`docs/report/03_correctness.md`, not from program output. The AI tool supplied
the skeleton with blanks and, once the code was shared, pointed out both causes
of the bug; the fix was then applied and tested locally.
Next Step: Fill in the two personal test cases, save traces of them to
`results/traces/` for the labelled alignment diagram, then Phase 6 (oracle and
edge-case tests).