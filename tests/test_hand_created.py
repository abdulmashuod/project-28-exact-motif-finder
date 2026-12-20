"""Phase 6: hand-designed cases in data/hand_created/cases.json."""
import json
from pathlib import Path

import pytest

from motif_finder import ValidationError, find_motifs
from motif_finder.oracle import oracle_find_all

DATA = json.loads((Path(__file__).resolve().parents[1]
                   / "data" / "hand_created" / "cases.json").read_text())


@pytest.mark.parametrize("case", DATA["cases"], ids=lambda c: c["id"])
def test_valid_case(case):
    r = find_motifs(case["sequence"], case["motif"])
    assert r.positions == case["expected_positions"]
    assert r.comparisons == case["expected_comparisons"]
    assert r.positions_examined == case["expected_positions_examined"]
    assert oracle_find_all(case["sequence"], case["motif"]) == r.positions


@pytest.mark.parametrize("case", DATA["invalid"], ids=lambda c: c["id"])
def test_invalid_case(case):
    with pytest.raises(ValidationError):
        find_motifs(case["sequence"], case["motif"])
