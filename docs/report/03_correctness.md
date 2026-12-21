# 3. Correctness

## Claim
The algorithm reports every and only the exact occurrences of the motif.

Precisely: for a valid sequence `S` (length `n`) and valid motif `P` (length `m`),
`positions` equals `{ i : 0 <= i <= n - m  and  S[i + j] = P[j] for all 0 <= j < m }`,
in ascending order and without duplicates. Also `positions_examined = max(0, n - m + 1)`.

## Loop invariant / base case
**Inner loop (one start position `s`, `0 <= s <= n - m`).** At the start of the
inner iteration with index `j`:

> **I_in:** `S[s + i] = P[i]` for every `0 <= i < j`, and `matched` is true.

*Base case (`j = 0`):* the statement about `i < 0` is vacuously true and `matched` starts true.

**Outer loop.** Before the iteration with `start = s`:

> **I_out:** `positions` contains exactly the occurrences `p` with `0 <= p < s`, in ascending order, and `positions_examined = s`.

*Base case (`s = 0`):* no start has been examined and `positions` is empty, which is exactly the set of occurrences with `p < 0`.

## Induction hypothesis
**Inner:** assume I_in holds at the beginning of the iteration with index `j`.
**Outer:** assume I_out holds before the iteration with `start = s`.

## Induction step
**Inner:** the iteration compares `S[s+j]` with `P[j]`.
- If equal, then together with I_in, `S[s+i] = P[i]` for all `i < j + 1`, so I_in holds for `j + 1`.
- If different, `matched` is set to false and the loop exits (see Termination).

**Outer:** by the inner loop result (below), after the inner loop `matched` is true **iff** `P` occurs at `s`.
The algorithm appends `s` exactly in that case, at the end of an ascending list, and adds one to `positions_examined`.
So the occurrences below `s + 1` are exactly the old ones plus `s` if it is an occurrence, and I_out holds for `s + 1`.

**Index safety:** `s <= n - m` and `j <= m - 1` give `s + j <= n - 1`, so every access is inside the text.

## Termination
- The inner loop runs at most `m` times. It ends either with a **mismatch at `j`** (then `S[s+j] != P[j]`, so `P` does not occur at `s`, and `matched` is false) or with **`j` reaching `m`** (then by I_in all `m` characters are equal, so `P` occurs at `s`, and `matched` is true). Hence `matched` is true iff `P` occurs at `s`.
- The outer loop runs over `range(n - m + 1)`, which is finite (empty if `m > n`). When it stops, `s = n - m + 1`, so by I_out `positions` contains every occurrence in `0 .. n - m` and nothing else. This is the claim.

## Supporting arguments
every valid start checked; match only if all m chars equal; overlaps not lost; invalid input rejected before matching.

In more detail:
- **Every valid start checked:** the outer loop visits each `start` from 0 through `n - m` exactly once.
- **Match only if all `m` characters equal:** a start is appended only when the inner loop finished without a mismatch.
- **Overlaps not lost:** after a match the next start is `s + 1`, not `s + m` (`ATATA`, `ATA` gives `[0, 2]`).
- **Invalid input rejected before matching:** `validate_sequence` and `validate_motif` raise `ValidationError`, so the loops only see uppercase A/C/G/T and a non-empty motif.
- **Counters:** `comparisons` is incremented once just before every evaluation of `sequence[start+j] != motif[j]` (the failing one too), and `positions_examined` once per start.
- **Special cases:** `m > n` or empty text gives an empty range, hence `[]` with 0 comparisons; `m = n` gives exactly one start.
- **Independent evidence:** the oracle (`oracle.py`, slice equality) agreed with `find_motifs` on every text of length 0 to 6 against every motif of length 1 to 3 (about 460,000 cases), on 500 random inputs and on all 180 generated datasets. Tests support the proof; they do not replace it.

## Hand-worked trace
### ATATA / ATA

```
n = 5 (text length), m = 3 (motif length)
Key: ✓ = letters equal, ✗ = letters differ

index:    0 1 2 3 4
text:     A T A T A
start 0:  A T A       ✓ ✓ ✓  -> match at 0 (3 comparisons)
start 1:    A T A     ✗      -> text[1]=T vs motif[0]=A differ (1 comparison)
start 2:      A T A   ✓ ✓ ✓  -> match at 2 (3 comparisons)

positions: [0, 2]
comparisons: 3 + 1 + 3 = 7
positions examined: 3
```
