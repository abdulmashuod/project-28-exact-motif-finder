# 6. Reproduction and Acknowledgement

## Environment
Python version: TODO (run `python --version`); OS/machine: TODO (see `platform` in `results/raw/*_info.json`)
Libraries: `pytest` (tests), `matplotlib` (figures). The algorithm itself uses only the standard library.
Install: `python -m pip install -e .` then `python -m pip install pytest matplotlib`.

## Run instructions
From the project root, in this order:
```
python -m pytest -q                         # 109 passed, 1 skipped
python scripts/generate_datasets.py         # 180 datasets, master_seed = 28
python scripts/run_experiments.py           # operation counts, 180 correct
python scripts/run_experiments.py --timing  # optional: adds run times
python scripts/run_stress_cases.py          # best / worst case checks
python scripts/generate_results.py          # tables and figures
```
- `generate_datasets.py` refuses to overwrite existing files; add `--force` to regenerate.
- `run_experiments.py` always writes a **new** timestamped file in `results/raw/` and never overwrites old results.
- The tests also run with `python scripts/run_tests.py`.

## Data generation (seed, rules)
- **Master seed 28** (`experiments/config.json`); it is recorded in the decision log.
- Every dataset's motif seed and sequence seed are derived from the master seed and the dataset identity (`family`, `n`, `m`, `replicate`) with SHA-256 (not Python's `hash()`), and all generation uses `random.Random(seed)`, never the global generator. The same seed therefore gives identical files.
- Settings: `n` in {50, 100, 200, 400}, `m` in {2, 4, 8}, 3 families, 5 replicates = 180 datasets.
- **random:** each base drawn independently and uniformly from A, C, G, T; the motif is drawn the same way.
- **motif_rich:** random background; `round(0.3 * (n - m + 1))` copies of the motif are written at random start positions; with probability 0.5 a copy is placed at a self-overlapping shift of the previous copy (when the motif has one). Later copies may overwrite earlier ones, so the true occurrences are always recomputed with the oracle.
- **motif_poor:** random background; every occurrence is destroyed by changing one character of that window to a base that creates no new occurrence, repeated until the motif occurs 0 times.
- Output: `data/generated/<family>/<id>.json` (sequence and motif), `data/metadata/<id>.json` (seeds, parameters, rule), `data/expected/<id>.json` (true positions from the oracle) and `data/generated/index.json`.

## Sources
- The naive (brute-force) exact string-matching algorithm is a standard textbook algorithm.
- `docs/course_specification.md` for the project requirements.
- Tools: Python, pytest, matplotlib, Git/GitHub, Visual Studio Code.
- Other books, lecture notes or websites: TODO (list them, or write "none").

## Permitted assistance used
During Phase 2, an AI tool reviewed and helped debug input validation.
For Phase 3, AI assistance reviewed the naive matching implementation and helped
identify the off-by-one range error and leftover docstring text.
For Phase 4, Claude explained the counting rule and suggested the structure of
the counter test and sanity bounds; the expected values were derived by hand (the ATATA/ATA total of 7 was also
cross-checked against a figure from an AI tool).
GitHub Copilot was used for the commit. Claude also helped plan the progress
presentation and reviewed the repository.
For Phase 5, Claude supplied the skeleton of `trace_search` and `format_trace`
with blanks to fill in and the structure of the consistency test; after the
first test run it pointed out that `break` came before the assignment and that
`==` had been used instead of `=`. The expected values in the hand-trace test
come from the hand trace in `03_correctness.md`.
For Phases 6 and 7, Claude wrote the oracle (`oracle.py`), the edge-case tests,
the hand-created cases (`data/hand_created/cases.json`) and the data generator
(`experiments/generate_data.py`), with tests. Claude derived the expected
comparison counts for the edge cases; the team ran the tests and the generator
and checked the results. TODO: add what the team reviewed or changed.
For Phase 8, Claude wrote the experiment runner (`experiments/run_experiments.py`)
and its tests. For Phase 9, Claude wrote the analysis script
(`experiments/analyze_results.py`) that makes the tables and figures. For Phase 10,
Claude wrote the stress-case experiment (`experiments/stress_cases.py`) and drafts of
the complexity and correctness text. For Phase 11, Claude drafted the report
documents in `docs/report/`. TODO: state how the team checked, ran, understood and
rewrote this material.
The assessed algorithm in `algorithm.py` and its trace functions were written by
the team; AI assistance for them is described above.

## Individual contribution
| Team member | Student ID | Contribution |
|---|---|---|
| TODO | TODO | TODO |
| TODO | TODO | TODO |
