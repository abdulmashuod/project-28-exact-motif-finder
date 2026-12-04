# 3. Correctness

## Claim
The algorithm reports every and only the exact occurrences of the motif.

## Loop invariant / base case
TODO

## Induction hypothesis
TODO

## Induction step
TODO

## Termination
TODO

## Supporting arguments
every valid start checked; match only if all m chars equal; overlaps not lost; invalid input rejected before matching.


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
