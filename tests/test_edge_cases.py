"""Required edge cases (spec section 8). Names map 1:1 to the course list.

Every expected value below was derived BY HAND (n = len(sequence),
m = len(motif); one comparison = one character compare, mismatch included;
positions_examined = max(0, n - m + 1)), not by running the code.
"""
import pytest

from motif_finder import ValidationError, find_motifs


def check(sequence, motif, positions, comparisons, examined):
    r = find_motifs(sequence, motif)
    assert r.positions == positions
    assert r.comparisons == comparisons
    assert r.positions_examined == examined
    assert r.matches_found == len(positions)
    assert r.sequence_length == len(sequence)
    assert r.motif_length == len(motif)


def test_empty_sequence():
    # n = 0 < m: no alignments at all
    check("", "A", [], 0, 0)


def test_one_character_sequence():
    check("A", "A", [0], 1, 1)      # one window, one equal comparison
    check("A", "C", [], 1, 1)       # one window, one mismatching comparison


def test_empty_motif_rejected():
    with pytest.raises(ValidationError):
        find_motifs("ACGT", "")


def test_motif_longer_than_sequence():
    check("ACG", "ACGT", [], 0, 0)  # n - m + 1 = 0 windows


def test_no_match():
    # windows 0..5 start with A,C,G,T,A,C. Only start 2 (G) passes the first
    # compare (then T != G): 5 windows x 1 + 1 window x 2 = 7
    check("ACGTACGT", "GGG", [], 7, 6)


def test_single_exact_match():
    # ATC at index 3 (3 compares); the other 6 windows fail at once: 6 + 3 = 9
    check("GGGATCCGG", "ATC", [3], 9, 7)


def test_multiple_matches():
    # matches at 0, 3, 6 (3 compares each); windows 1,2,4,5 fail at once
    check("ACGACGACG", "ACG", [0, 3, 6], 13, 7)


def test_overlapping_matches():
    check("ATATA", "ATA", [0, 2], 7, 3)    # 3 + 1 + 3
    check("AAAA", "AA", [0, 1, 2], 6, 3)    # 3 windows x 2


def test_repeated_single_character_sequence():
    check("AAAAAA", "AAA", [0, 1, 2, 3], 12, 4)   # 4 windows x 3


def test_invalid_sequence_characters():
    for bad in ["ACXT", "acgt", "AC GT", "ACG1", "ACGN", "ACGB"]:
        with pytest.raises(ValidationError):
            find_motifs(bad, "AC")


def test_invalid_motif_characters():
    for bad in ["AN", "a", "A C", "AU", "A1"]:
        with pytest.raises(ValidationError):
            find_motifs("ACGT", bad)


def test_motif_equals_whole_sequence():
    check("ACGT", "ACGT", [0], 4, 1)


def test_stress_case_AAAAAAAB():
    # 'B' is not a DNA base, so the literal text is rejected by validation...
    with pytest.raises(ValidationError):
        find_motifs("AAAAAAAB", "AAAB")
    # ...so the DNA version of the stress case uses T as the "breaker":
    # all-A text, motif AAAT: every one of the 5 windows does 3 equal
    # compares then 1 mismatch = 4 compares -> 20 total, no matches.
    check("AAAAAAAA", "AAAT", [], 20, 5)
    # Breaker only at the END of the text: windows 0..4 fail on the 3rd
    # compare (3 each = 15), window 5 matches (3) -> 18 compares.
    check("AAAAAAAT", "AAT", [5], 18, 6)
