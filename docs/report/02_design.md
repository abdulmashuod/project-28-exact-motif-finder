# 2. Design

## Algorithm

The naive matcher examines every valid start position in the DNA sequence.
At each start, it compares motif characters with the corresponding sequence
characters one at a time and records the start only if every character matches.
The search continues after a match so that overlapping occurrences are retained.

## Pseudocode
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

## Complexity
n = sequence length, m = motif length. Worst case O(nm).

**Counting comparisons.** A start position costs `f + 1` comparisons if the first
mismatch is at offset `f` (`f < m`), and exactly `m` if the window matches.
So with `w = n - m + 1` start positions: `w <= comparisons <= w*m`, and
`comparisons >= k*m` for `k` matches.

| Case | Input shape | Comparisons | Order |
|---|---|---|---|
| Best | the first motif character never appears in the text | `n - m + 1` | Θ(n) when m <= n/2 |
| Worst | every start compares all `m` characters | `(n - m + 1) * m` | Θ(n·m) |
| Expected | uniform random text and motif | `(n - m + 1)(4/3)(1 - 4^-m)` | Θ(n) |

**Best case.** Text `A^n`, motif `C A^(m-1)`: every start fails on its first comparison.

**Why the worst case occurs.** The early exit saves nothing when the text keeps
agreeing with the motif for `m - 1` characters before the last one fails
(text `A^n`, motif `A^(m-1) T`), or when every start matches (text `A^n`, motif
`A^m`). Each start then costs `m` comparisons: exactly `(n - m + 1) * m`, which is
O(n·m) (largest, about n²/4, when `m` is near `n/2`).

**Expected case.** For uniform random text independent of the motif, a text
character equals a given motif character with probability 1/4. Comparison
number `k + 1` at a start happens only if the first `k` were equal (probability
`4^-k`), so the expected cost per start is

    E(m) = sum for k = 0 .. m-1 of 4^-k = (4/3)(1 - 4^-m) < 4/3

(E(2) = 1.25, E(4) = 1.332, E(8) = 1.333), and the expected total is
`(n - m + 1) * E(m)`: linear in `n`.

**Validation** reads every character once (O(n + m)) but is not counted as comparisons;
since `m >= 1` the total time is still O(n·m).

**Auxiliary space: O(1)** (a few integers and one boolean; the text and motif are never copied).
The output list is O(k), and k can reach `n - m + 1` (text `A^n`, motif `A^m`).

## Design decision
The full reasoning is in `docs/decisions/decision_log.md`. In short:
- **Naive matcher with early exit:** required by the project and the simplest algorithm to prove correct.
- **Move the start by one:** guarantees that overlapping matches are never skipped.
- **Counting rule:** one comparison = one evaluation of `sequence[start+j] != motif[j]`, including the mismatching one, so the count equals the work done.
- **Validate first, in a separate module:** the matching loops stay simple and can assume clean input.
- **Contract choices:** empty sequence valid, empty motif and lowercase rejected.
- **Keep the algorithm pure:** no timing, plotting, data generation or oracle code inside `algorithm.py`; timing lives in the experiment runner and the independent oracle only in tests/experiments.
- **Fixed master seed (28)** so all generated data is reproducible.

## Rejected alternative
**Knuth-Morris-Pratt (KMP)** (and similar algorithms such as Boyer-Moore) were not used.
- *Scope:* the project asks for the naive algorithm, and the assessed code must be written from scratch with plain loops.
- *Theory:* KMP preprocesses the motif in O(m) and then matches in O(n + m) in the worst case, so it avoids the naive worst case O(n·m) by never re-comparing text characters.
- *Observation:* on our random and motif-poor data the naive matcher needed only about 1.2 to 1.35 comparisons per start position, close to the minimum of 1, so a smarter algorithm has little room to gain at `n` <= 400 and `m` <= 8.
- *Caution:* this does **not** mean the naive algorithm is better in general. Our stress cases reach the worst case exactly, and for long, repetitive text KMP would be clearly faster. Its preprocessing and more complex code are the price.
