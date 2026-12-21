# 1. Problem and Contract

## Objective
Find every exact occurrence of a short DNA motif inside a longer DNA sequence,
using the **naive exact string-matching algorithm** written from scratch
(Project 28, "Exact Motif Finder"). Besides the positions, the program counts
the work it does (character comparisons and start positions examined) so that
the cost can be compared with the theoretical bounds and with experiments.

Notation: `n` = sequence length, `m` = motif length, `w = max(0, n - m + 1)` =
number of start positions, `k` = number of matches.

## Input
| Item | Rule |
|---|---|
| Alphabet | uppercase `A`, `C`, `G`, `T` only |
| Sequence | any length, **including 0**: the empty sequence is valid and simply has no occurrences |
| Motif | **non-empty** (length >= 1) |
| Case | lowercase is **rejected**, never silently converted |
| Anything else | `N`, `U`, digits, spaces and so on are rejected |

Invalid input raises `ValidationError` (a subclass of `ValueError`) **before**
any matching starts, so the matching loops never see bad input.

## Output
`find_motifs(sequence, motif)` returns a `MatchResult`:

| Field | Meaning |
|---|---|
| `positions` | zero-based start index of every exact occurrence, ascending, **overlapping occurrences included** |
| `comparisons` | number of single-character comparisons performed; the mismatching comparison is counted |
| `positions_examined` | number of start positions tried (`= w`) |
| `matches_found` | `len(positions)` (a property) |
| `sequence_length`, `motif_length` | `n`, `m` |

Example: `find_motifs("ATATA", "ATA")` gives positions `[0, 2]`, 7 comparisons
and 3 start positions examined. If `m > n` there is no start position, so the
result is `[]` with 0 comparisons.

## Assumptions
- All data is **synthetic** DNA; no real biological data is used.
- Text and motif are uppercase `A`, `C`, `G`, `T`.
- The input rules above are the team's contract; where `docs/course_specification.md` words a point differently, the specification wins.
- Sizes follow the official project scope: `n` in {50, 100, 200, 400} and `m` in {2, 4, 8} for experiments.
- `algorithm.py` uses no `find`, `index`, `count`, `in` on strings, regular expressions, slicing equality or matching libraries.

## Limitations
- Only exact matching: no mismatches, gaps or wildcards.
- No lowercase, `N` or other ambiguity codes.
- Experiments are small (`n` <= 400, `m` <= 8) and synthetic with equal base probabilities, so they do not represent real genomes.
- The naive algorithm can need up to `(n - m + 1) * m` comparisons; faster algorithms are outside the project scope.
