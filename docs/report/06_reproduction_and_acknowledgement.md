# 6. Reproduction and Acknowledgement

## Environment
Python version: TODO; OS/machine: TODO

## Run instructions
TODO

## Data generation (seed, rules)
TODO

## Sources
TODO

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

## Individual contribution
TODO
