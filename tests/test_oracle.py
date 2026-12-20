"""Phase 6: the oracle itself is correct, independent, and agrees with
find_motifs (positions) and with the counter invariants."""
import ast
import inspect
import itertools
import random

import pytest

import motif_finder.oracle as oracle_module
from motif_finder import find_motifs
from motif_finder.oracle import oracle_find_all


@pytest.mark.parametrize("sequence, motif, expected", [
    ("ATATA", "ATA", [0, 2]),
    ("AAAA", "AA", [0, 1, 2]),
    ("ACGT", "TT", []),
    ("ACG", "ACGT", []),
    ("", "A", []),
    ("ACGT", "ACGT", [0]),
    ("ACGACGACG", "ACG", [0, 3, 6]),
])
def test_oracle_by_hand(sequence, motif, expected):
    assert oracle_find_all(sequence, motif) == expected


def test_oracle_does_not_import_the_algorithm():
    tree = ast.parse(inspect.getsource(oracle_module))
    imports = [node for node in ast.walk(tree)
               if isinstance(node, (ast.Import, ast.ImportFrom))]
    assert imports == []          # oracle is fully self-contained


def test_algorithm_agrees_with_oracle_exhaustive_small():
    """Every sequence of length 0-6 x every motif of length 1-3 (~460k runs)."""
    for n in range(0, 7):
        for seq in map("".join, itertools.product("ACGT", repeat=n)):
            for m in range(1, 4):
                for motif in map("".join, itertools.product("ACGT", repeat=m)):
                    assert find_motifs(seq, motif).positions == \
                        oracle_find_all(seq, motif), (seq, motif)


def test_algorithm_agrees_with_oracle_random_larger():
    rng = random.Random(12345)
    for _ in range(500):
        n = rng.randint(0, 60)
        m = rng.randint(1, 8)
        alphabet = rng.choice(["ACGT", "AC", "A"])     # low entropy -> overlaps
        seq = "".join(rng.choice(alphabet) for _ in range(n))
        motif = "".join(rng.choice(alphabet) for _ in range(m))
        r = find_motifs(seq, motif)
        assert r.positions == oracle_find_all(seq, motif), (seq, motif)
        # counter invariants (spec: operation counts are primary evidence)
        windows = max(0, n - m + 1)
        assert r.positions_examined == windows
        assert windows <= r.comparisons <= windows * m
        assert r.comparisons >= len(r.positions) * m
