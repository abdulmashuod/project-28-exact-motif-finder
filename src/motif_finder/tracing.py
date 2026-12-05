"""Step-by-step trace of the naive algorithm.

Produces TraceStep objects (data) and a text formatter. No printing happens in
trace_search itself, so terminal output, saved files and the future UI can all
reuse it. The trace must follow exactly the same alignment/comparison logic as
algorithm.find_motifs (a test will check that trace comparison totals equal
MatchResult.comparisons).
"""
from .models import Comparison, TraceStep
from .validation import validate_motif, validate_sequence


def trace_search(sequence: str, motif: str) -> list[TraceStep]:
    validate_sequence(sequence)
    validate_motif(motif)

    n = len(sequence)
    m = len(motif)
    steps: list[TraceStep] = []

    for start in range(n - m + 1):                 # same range as find_motifs
        # Slicing is allowed HERE only to display the window; it never decides a match.
        step = TraceStep(position=start, dna_window=sequence[start:start + m])
        matched = True
        for j in range(m):
            dna_char = sequence[start + j]
            motif_char = motif[j]
            equal = dna_char == motif_char                    # compare the two letters
            step.comparisons.append(Comparison(dna_char, motif_char, equal))
            if not equal:
                matched = False     # record: this window is not a match
                break               # stop comparing this window (same as find_motifs)
        step.matched = matched
        steps.append(step)

    return steps


def format_trace(steps: list[TraceStep], motif: str) -> str:
    blocks = []
    for step in steps:
        lines = [
            f"Position {step.position}",
            f"DNA substring: {step.dna_window}",#Retrieves the DNA substring stored in the TraceStep object.
            f"Motif: {motif}",
            "Comparisons:",
        ]
        for c in step.comparisons:
            symbol = "==" if c.equal else "!="  #Checks whether the two characters are equal
            lines.append(f"{c.dna_char} {symbol} {c.motif_char}")
        lines.append("Result: MATCH" if step.matched else "Result: NO MATCH")
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks)    #"\n\n".join(blocks) puts one blank line between alignment blocks.
