# Project 28 - Exact Motif Finder in Synthetic DNA

| | |
|---|---|
| **Course** | CS-251 Design and Analysis of Algorithms (NUST / SINES) |
| **Instructor** | Dr. Umer Asgher |
| **Project ID** | 28 |
| **Group Members** | Abdul Mashuod + Sameer Ahmad Buttar |
| **Python version** | Python 3.13.14 (any Python 3.10 or newer should work) |
| **GitHub repository** | <https://github.com/abdulmashuod/project-28-exact-motif-finder> |

> **Status: Phases 1-11 complete.** The naive matcher, validation, operation
> counters, tracing, oracle, test suite (109 tests), data generator, experiment
> runner, analysis, stress cases and written report are all implemented.
> Remaining: presentation (Phase 12), the optional interactive UI (Phase 13)
> and final clean-up (Phase 14).

## Contents
1. [Summary](#summary)
2. [Problem statement](#problem-statement)
3. [Bioinformatics context](#bioinformatics-context)
4. [Algorithm](#algorithm)
5. [Input and output](#input-and-output)
6. [Worked example and trace](#worked-example-and-trace)
7. [Complexity analysis](#complexity-analysis)
8. [Correctness](#correctness)
9. [Testing](#testing)
10. [Experimental design](#experimental-design)
11. [Results](#results)
12. [Interpretation](#interpretation)
13. [Limitations](#limitations)
14. [Repository structure](#repository-structure)
15. [Installation](#installation)
16. [Running and reproducing everything](#running-and-reproducing-everything)
17. [Documentation index](#documentation-index)
18. [Future interactive UI](#future-interactive-ui)
19. [Academic integrity and acknowledgement](#academic-integrity-and-acknowledgement)

## Summary
We implemented the **naive exact string-matching algorithm** from scratch to find every
(including overlapping) occurrence of a DNA motif in a DNA sequence, and
measured its cost by **counting character comparisons**.

| Question | Answer |
|---|---|
| Is it correct? | Yes on everything tested: about 460,000 exhaustive small cases, 500 random cases, 30 hand-designed cases and all 180 generated datasets agree with an independent oracle. |
| Worst-case cost | `(n - m + 1) * m` comparisons, i.e. O(nm). Reached **exactly** by the stress inputs. |
| Best-case cost | `n - m + 1` comparisons, i.e. O(n). Reached exactly by the stress inputs. |
| Typical cost on random DNA | about **1.25 to 1.33 comparisons per start position**, matching the derived expectation `(4/3)(1 - 4^-m)`; roughly linear in `n`. |
| Extra space | O(1) auxiliary, plus the O(k) output list. |

## Problem statement
Given an uppercase DNA sequence (A, C, G, T only) and a non-empty motif, report
**every exact occurrence** of the motif, including overlapping ones, as
zero-based start positions. Invalid input is rejected; a motif longer than the
sequence yields no matches.

## Bioinformatics context
DNA is written in the alphabet A (adenine), C (cytosine), G (guanine),
T (thymine). Locating short patterns ("motifs") in a sequence is a basic
sequence-analysis task. This is an **educational algorithms project on
synthetic data**; it makes no biological predictions and uses no real or
personal data.

## Algorithm
Naive exact matching, implemented from scratch in `src/motif_finder/algorithm.py`:
for every start position, compare motif and DNA character by character, count
every comparison, stop at the first mismatch, record the start if all characters
match, then continue at the next start (so overlaps are found). No `str.find`,
regex, slicing-equality or search libraries.

```
validate sequence
validate motif
positions <- empty list
comparisons <- 0
positions_examined <- 0
for each start from 0 through n-m:
    positions_examined <- positions_examined + 1
    matched <- true
    for j from 0 through m-1:
        comparisons <- comparisons + 1
        if sequence[start+j] != motif[j]:
            matched <- false
            break
    if matched:
        append start to positions
return positions and counters
```
**Counting rule:** one comparison is one evaluation of `sequence[start+j] != motif[j]`;
the mismatching comparison is counted.

## Input and output
- **Input:** `sequence: str`, `motif: str`. Uppercase `A`, `C`, `G`, `T` only. The empty sequence is valid; the motif must be non-empty; lowercase is rejected (not converted). Invalid input raises `ValidationError` before any matching.
- **Output:** a `MatchResult` with `positions`, `comparisons`, `positions_examined`, `sequence_length`, `motif_length` (and the property `matches_found`).

```python
from motif_finder import find_motifs
print(find_motifs("ATATA", "ATA"))
# MatchResult(positions=[0, 2], comparisons=7, positions_examined=3, sequence_length=5, motif_length=3)
```

## Worked example and trace
```
n = 5 (text length), m = 3 (motif length)
Key: ✓ = letters equal, ✗ = letters differ

index:    0 1 2 3 4
text:     A T A T A
start 0:  A T A       ✓ ✓ ✓  -> match at 0 (3 comparisons)
start 1:    A T A     ✗      -> text[1]=T vs motif[0]=A differ (1 comparison)
start 2:      A T A   ✓ ✓ ✓  -> match at 2 (3 comparisons)

positions: [0, 2]   comparisons: 3 + 1 + 3 = 7   positions examined: 3
```
The program can print the same story with `format_trace(trace_search("ATATA", "ATA"), "ATA")`:
```
Position 1
DNA substring: TAT
Motif: ATA
Comparisons:
T != A
Result: NO MATCH
```
(Position 0 and Position 2 print `A == A`, `T == T`, `A == A`, `Result: MATCH`.) A test
checks that the trace and the algorithm always agree on comparisons, start positions and matches.

## Complexity analysis
`n` = sequence length, `m` = motif length, `w = n - m + 1` start positions, `k` = matches.
A start position costs `f + 1` comparisons if its first mismatch is at offset `f`, and `m` if it matches, so
`w <= comparisons <= w * m`.

| Case | Input shape | Comparisons | Order |
|---|---|---|---|
| Best | the first motif character never appears in the text | `n - m + 1` | Θ(n) when m <= n/2 |
| Worst | every start compares all `m` characters (text `A^n`, motif `A^(m-1)T` or `A^m`) | `(n - m + 1) * m` | Θ(n·m) |
| Expected | uniform random text and motif | `(n - m + 1) · (4/3)(1 - 4^-m)` | Θ(n) |

**Expected case.** A text character equals a given motif character with probability 1/4, and comparison
number `k + 1` at a start happens only if the first `k` were all equal (probability `4^-k`). So the
expected cost per start is `E(m) = sum_{k=0}^{m-1} 4^-k = (4/3)(1 - 4^-m) < 4/3`:
**E(2) = 1.25, E(4) = 1.332, E(8) = 1.333**.

**Space.** O(1) auxiliary (a few integers and a boolean; the text and motif are never copied) plus the O(k) output list.
Complexity comes from this analysis; experiments only support it. Details: [`docs/report/02_design.md`](docs/report/02_design.md).

## Correctness
Proved with loop invariants ([`docs/report/03_correctness.md`](docs/report/03_correctness.md)):
- **Inner loop:** at the start of iteration `j`, `sequence[s+i] = motif[i]` for all `i < j`. The loop ends either at a mismatch (not an occurrence) or after `m` equal comparisons (an occurrence), so `matched` is true exactly when the motif occurs at `s`.
- **Outer loop:** before start `s`, `positions` holds exactly the occurrences below `s`, in ascending order. The loop visits every start from 0 to `n - m`, so at the end all occurrences, and only those, are reported.
- Because the next start is always `s + 1`, overlapping occurrences are never lost, and input is validated before matching.

## Testing
`python -m pytest -q` runs **109 tests (1 skipped placeholder)**:

| Test group | What it checks |
|---|---|
| validation | accepted and rejected inputs |
| 13 edge cases | empty sequence, one character, empty motif, motif longer than sequence, no/one/many/overlapping matches, repeated characters, invalid characters, motif equals sequence, stress case; expected values derived by hand |
| hand-created data | 23 valid and 7 invalid cases in `data/hand_created/cases.json`, including comparison counts |
| tracing | trace totals equal the algorithm's counters |
| oracle agreement | `find_motifs` equals an independent oracle (`oracle.py`) on **every** text of length 0-6 against every motif of length 1-3 (about 460,000 cases) and on 500 random inputs |
| generator, runner, analysis | reproducible data, never-overwritten results, correct tables and figures |
| stress cases | best and worst case counts equal their formulas exactly |

## Experimental design
| Item | Value |
|---|---|
| Sequence lengths `n` | 50, 100, 200, 400 |
| Motif lengths `m` | 2, 4, 8 |
| Families | `random`, `motif_rich`, `motif_poor` |
| Replicates | 5 per setting |
| Datasets | 4 x 3 x 3 x 5 = **180** (synthetic) |
| Master seed | 28; each dataset seed is derived from it with SHA-256 |
| Primary metric | number of character comparisons |
| Secondary metric | run time (`time.perf_counter`, 1 warm-up, 5 runs, median) |

- **random:** every base drawn independently and uniformly from A, C, G, T.
- **motif_rich:** random background; about 30% of the start positions are overwritten with the motif, half of the copies at self-overlapping shifts, so overlapping occurrences appear.
- **motif_poor:** random background; every occurrence is destroyed, so the motif occurs **0 times**.

Every run is checked: the algorithm's positions must equal both the oracle's and the answers stored when the data was generated.

## Results
All 180 runs were **correct (180 of 180)**.

### Cost per data family
Mean comparisons for `n = 400` (5 replicates each; worst-case bounds are 798, 1588 and 3144 for `m = 2, 4, 8`):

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

The full table for all 36 settings: [`results/tables/comparisons_by_family_n_m.md`](results/tables/comparisons_by_family_n_m.md).

### Comparisons grow linearly with the text length
![Comparisons versus text length n, one panel per motif length](results/figures/comparisons_vs_n.png)

*Figure 1. Mean comparisons against `n` for each family. The dashed black line is the lower bound `n - m + 1`; the dashed red line is the worst-case bound `(n - m + 1) * m`. All measurements lie between the two bounds.*

### Effect of the motif length
![Comparisons versus motif length m, one panel per text length](results/figures/comparisons_vs_m.png)

*Figure 2. Mean comparisons against `m` for each `n`. Random and motif-poor text hardly change with `m`; motif-rich text rises.*

### Comparisons per start position: theory against measurement
![Mean comparisons per alignment by data family](results/figures/comparisons_per_alignment_by_family.png)

*Figure 3. Average comparisons per start position. The black marks on the random bars are the derived expectation `(4/3)(1 - 4^-m)` for uniform random DNA: the measurements agree with it closely.*

| family | m = 2 | m = 4 | m = 8 |
|---|---|---|---|
| random | 1.263 | 1.322 | 1.329 |
| motif_rich | 1.404 | 1.818 | 1.971 |
| motif_poor | 1.214 | 1.307 | 1.337 |
| derived expectation (uniform random DNA) | 1.250 | 1.332 | 1.333 |

### Best and worst case (stress inputs)
![Best case versus worst case on stress inputs](results/figures/stress_cases.png)

*Figure 4. Deterministic inputs hit the extremes exactly: best case `n - m + 1` (text `A^n`, motif `C A^(m-1)`) and worst case `(n - m + 1) * m` (text `A^n`, motif `A^(m-1) T` or `A^m`).*

| case | text | motif | predicted comparisons | measured |
|---|---|---|---|---|
| best | `A^n` | `C A^(m-1)` | `n - m + 1` | exact in all 12 settings |
| worst, no match | `A^n` | `A^(m-1) T` | `(n - m + 1) * m` | exact in all 12 settings |
| worst, all match | `A^n` | `A^m` | `(n - m + 1) * m` | exact in all 12 settings |

For example, `n = 400`, `m = 8`: **393** comparisons in the best case and **3144** in the worst case.
Small by-hand instance: `AAAAAAAA` with motif `AAAT` takes 5 x 4 = **20** comparisons and finds nothing. See [`results/tables/stress_cases.md`](results/tables/stress_cases.md).

### Run time (secondary evidence)
![Run time versus text length](results/figures/time_vs_n.png)

*Figure 5. Mean time per search against `n`. It depends on the machine and includes validation and counter overhead, so it is only used to see the overall trend (roughly linear in `n`). Operation counts are the primary evidence.*

### Theory check
In all 36 settings and all 180 runs the measured comparisons were between `n - m + 1` and `(n - m + 1) * m`; the runs used between about 16% and 73% of the worst-case count ([`results/tables/theory_check.md`](results/tables/theory_check.md)).

## Interpretation
- **Random text is cheap.** A start position fails on its first comparison with probability 3/4, so the cost is about 4/3 comparisons per start, and the total is about `1.3 * n`. With `m = 4` the mean grew from 62 comparisons at `n = 50` to 523 at `n = 400`.
- **Longer motifs do not make random text much slower.** The expectation converges to 4/3; only the *worst case* grows with `m`.
- **Motif-rich text costs more** (1.4 to 1.97 per start) because many starts agree with the motif for several characters, and each match costs the full `m` comparisons.
- **Motif-poor text behaves like random text**, since matches are rare in random DNA anyway.
- **The worst case is real.** The random families stayed far from it, but the stress inputs reach `(n - m + 1) * m` exactly, so O(nm) is a tight bound.
- The graphs support the analysis; they **do not prove** the complexity. Full discussion: [`docs/report/05_interpretation.md`](docs/report/05_interpretation.md).

## Limitations
- Synthetic DNA with equal base probabilities; real DNA has uneven frequencies and repeats, and may cost more per start.
- Exact matching only; the DNA alphabet only (no lowercase, `N` or other ambiguity codes).
- Small sizes as required by the project scope (`n` <= 400, `m` <= 8); large-scale behaviour was not measured.
- Only 5 replicates per setting.
- Timing is secondary and machine-dependent.
- Faster algorithms (for example Knuth-Morris-Pratt, which is O(n + m) in the worst case) were deliberately out of scope; this does not mean the naive algorithm is better in general.

## Repository structure
```
src/motif_finder/   core: algorithm, validation, models, oracle, tracing
experiments/        data generation, experiment runner, analysis, stress cases, config.json
data/               hand_created/, generated/{random,motif_rich,motif_poor}/, expected/, metadata/
tests/              unit + edge-case + experiment tests, fixtures/expected_cases.json
results/            raw/, processed/, tables/, figures/, traces/
docs/               course_specification, report/, presentation/, development/, decisions/
ui/                 future interface boundary (not implemented)
scripts/            thin command-line wrappers
```
Layering: `UI -> core API -> data/results`. The core never imports experiments,
plotting, timing or UI code; the oracle is used only by tests and experiments.

## Installation
```bash
git clone https://github.com/abdulmashuod/project-28-exact-motif-finder
cd project-28-exact-motif-finder
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e .
pip install -r requirements.txt    # must include pytest and matplotlib
```

## Running and reproducing everything
Run from the project root, in this order:
```bash
python -m pytest -q                          # 109 passed, 1 skipped (or: python scripts/run_tests.py)
python scripts/generate_datasets.py          # 180 datasets, master_seed = 28 (add --force to regenerate)
python scripts/run_experiments.py            # operation counts; writes a NEW file in results/raw/
python scripts/run_experiments.py --timing   # same, plus run times
python scripts/run_stress_cases.py           # best / worst case checks
python scripts/generate_results.py           # tables and figures
```
- The seed is in `experiments/config.json` and recorded in `docs/decisions/decision_log.md`. Every dataset seed is derived from it with SHA-256 and all generation uses `random.Random(seed)`, so the same seed gives identical data.
- `run_experiments.py` never overwrites old results; each `results/raw/*_info.json` stores the Python version, platform, git commit and configuration of that run.
- Quick demo without a command-line tool:
  `python -c "from motif_finder import find_motifs; print(find_motifs('ATATA','ATA'))"`

## Documentation index
| File | Content |
|---|---|
| [`docs/report/01_problem_and_contract.md`](docs/report/01_problem_and_contract.md) | objective, input/output contract, assumptions |
| [`docs/report/02_design.md`](docs/report/02_design.md) | algorithm, complexity, design decisions, rejected alternative (KMP) |
| [`docs/report/03_correctness.md`](docs/report/03_correctness.md) | invariants, induction argument, hand-worked trace |
| [`docs/report/04_tests_and_results.md`](docs/report/04_tests_and_results.md) | named tests, operation counts, timing, trace |
| [`docs/report/05_interpretation.md`](docs/report/05_interpretation.md) | why the results occurred, stress case, families, limitations |
| [`docs/report/06_reproduction_and_acknowledgement.md`](docs/report/06_reproduction_and_acknowledgement.md) | environment, run instructions, data generation, assistance used, individual contribution |
| [`docs/decisions/decision_log.md`](docs/decisions/decision_log.md) | decisions and reasons |

## Future interactive UI
## Interactive UI
Run `python ui/app.py` to open a small web page where you can enter a sequence and a motif,
see every match highlighted, the comparison counts, and a step-by-step trace.
Details: `ui/README.md`. It uses only the core public API.

## Academic integrity and acknowledgement
We used the AI tool Claude (and GitHub Copilot for commit messages) as permitted assistance: for discussing the
project, roadmap and structure; reviewing and debugging validation and the matcher; supplying the skeleton of
the tracing code; and helping to write the oracle, edge-case tests, data generator, experiment runner,
analysis scripts, stress cases and drafts of the report. We ran the code and tests ourselves and reviewed the
results. The exact assistance for each phase is listed in
[`docs/report/06_reproduction_and_acknowledgement.md`](docs/report/06_reproduction_and_acknowledgement.md).
The naive matching algorithm is a standard textbook algorithm. All data is synthetic; no real or personal data is used.
