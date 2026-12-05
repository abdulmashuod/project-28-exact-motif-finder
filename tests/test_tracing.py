"""Phase 5 tests: the trace must tell the same story as find_motifs."""
import pytest

from motif_finder import find_motifs
from motif_finder.tracing import format_trace, trace_search

CASES = [
    ("ATATA", "ATA"),
    ("ACGT", "TT"),
    ("AAAA", "AA"),
    ("AAAAAAAT", "AAT"),
    ("ACG", "ACGT"),   # motif longer than sequence -> no steps
    ("", "A"),         # empty sequence
]


@pytest.mark.parametrize("sequence, motif", CASES)
def test_trace_agrees_with_find_motifs(sequence, motif):
    result = find_motifs(sequence, motif)
    steps = trace_search(sequence, motif)
    assert sum(len(s.comparisons) for s in steps) == result.comparisons
    assert len(steps) == result.positions_examined
    assert [s.position for s in steps if s.matched] == result.positions


def test_trace_atata_ata_by_hand():
    steps = trace_search("ATATA", "ATA")
    assert [s.matched for s in steps] == [True,False,True]
    assert [len(s.comparisons) for s in steps] == [3,1,3]
    assert [s.dna_window for s in steps] == ["ATA", "TAT", "ATA"]

def test_format_trace_first_block():
    text = format_trace(trace_search("ATATA", "ATA"), "ATA")
    assert text.startswith(
        "Position 0\nDNA substring: ATA\nMotif: ATA\nComparisons:\n"
        "A == A\nT == T\nA == A\nResult: MATCH"
    )
    assert "T != A\nResult: NO MATCH" in text