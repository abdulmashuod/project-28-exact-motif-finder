"""UI service layer: one plain function the web page calls.

Only the core PUBLIC API is used (find_motifs, trace_search, validators).
No matching logic lives here.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from motif_finder import (ValidationError, find_motifs, trace_search,   # noqa: E402
                          validate_motif, validate_sequence)

MAX_WORST_COMPARISONS = 5_000_000   # keep every search fast in the browser
MAX_TRACE_WORST = 100_000           # only build a trace for small searches
MAX_TRACE_STEPS = 200               # alignments sent to the page


def clean_text(text: str) -> str:
    """Optional convenience: drop spaces/line breaks and uppercase."""
    return "".join(text.split()).upper()


def run_search(sequence: str, motif: str, clean: bool = True,
               trace: bool = True) -> dict:
    """Run one search and return a JSON-ready dictionary."""
    if clean:
        sequence, motif = clean_text(sequence), clean_text(motif)

    try:
        validate_sequence(sequence)
    except ValidationError as err:
        return {"ok": False, "field": "sequence",
                "error": f"Sequence: {err}. Only A, C, G and T are allowed."}
    try:
        validate_motif(motif)
    except ValidationError as err:
        return {"ok": False, "field": "motif",
                "error": f"Motif: {err}. Only A, C, G and T are allowed."}

    n, m = len(sequence), len(motif)
    windows = max(0, n - m + 1)
    worst = windows * m
    if worst > MAX_WORST_COMPARISONS:
        return {"ok": False, "field": "sequence",
                "error": "This input is too large for the demo "
                         f"(worst case {worst:,} comparisons). "
                         "Try a shorter sequence or motif."}

    result = find_motifs(sequence, motif)
    out = {"ok": True, "sequence": sequence, "motif": motif, "n": n, "m": m,
           "positions": result.positions, "matches": result.matches_found,
           "comparisons": result.comparisons,
           "windows": result.positions_examined,
           "best_case": windows, "worst_case": worst,
           "trace": None, "trace_truncated": False, "trace_note": ""}

    if trace:
        if worst > MAX_TRACE_WORST:
            out["trace_note"] = ("The step-by-step trace is only available "
                                 "for smaller inputs.")
        else:
            steps = trace_search(sequence, motif)
            out["trace_truncated"] = len(steps) > MAX_TRACE_STEPS
            out["trace"] = [{"position": s.position, "window": s.dna_window,
                             "equal": [c.equal for c in s.comparisons],
                             "matched": s.matched}
                            for s in steps[:MAX_TRACE_STEPS]]
    return out
