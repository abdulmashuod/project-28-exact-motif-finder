"""Phase 7: the generator is reproducible, valid, and family rules hold."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from experiments import generate_data as gd          # noqa: E402
from motif_finder import find_motifs, validate_motif, validate_sequence  # noqa: E402
from motif_finder.oracle import oracle_find_all      # noqa: E402

SMALL = {
    "master_seed": 7,
    "sequence_lengths": [50, 100],
    "motif_lengths": [2, 4, 8],
    "families": ["random", "motif_rich", "motif_poor"],
    "family_parameters": {},
    "replicates_per_setting": 2,
    "paths": {"generated": "data/generated", "metadata": "data/metadata",
              "expected": "data/expected"},
}


def run(tmp_path, **changes):
    cfg = dict(SMALL, **changes)
    cfg_file = tmp_path / "config.json"
    cfg_file.write_text(json.dumps(cfg))
    return gd.main(["--config", str(cfg_file), "--root", str(tmp_path)])


def load_all(tmp_path):
    out = []
    for f in sorted((tmp_path / "data/generated").glob("*/*.json")):
        d = json.loads(f.read_text())
        d["expected"] = json.loads(
            (tmp_path / "data/expected" / f"{d['id']}.json").read_text())
        d["meta"] = json.loads(
            (tmp_path / "data/metadata" / f"{d['id']}.json").read_text())
        out.append(d)
    return out


def test_dataset_count_and_files(tmp_path):
    assert run(tmp_path) == 0
    assert len(load_all(tmp_path)) == 3 * 2 * 3 * 2          # 36
    assert (tmp_path / "data/generated/index.json").exists()


def test_all_data_valid_and_correct_size(tmp_path):
    run(tmp_path)
    for d in load_all(tmp_path):
        validate_sequence(d["sequence"])
        validate_motif(d["motif"])
        assert len(d["sequence"]) == d["n"] and len(d["motif"]) == d["m"]


def test_motif_poor_has_no_occurrences(tmp_path):
    run(tmp_path)
    poor = [d for d in load_all(tmp_path) if d["family"] == "motif_poor"]
    assert poor
    for d in poor:
        assert oracle_find_all(d["sequence"], d["motif"]) == []
        assert d["expected"]["positions"] == []


def test_motif_rich_has_many_occurrences(tmp_path):
    run(tmp_path)
    rich = [d for d in load_all(tmp_path) if d["family"] == "motif_rich"]
    assert rich
    for d in rich:
        assert d["expected"]["matches"] >= 1


def test_motif_rich_produces_overlapping_occurrences(tmp_path):
    run(tmp_path, sequence_lengths=[200], replicates_per_setting=5)
    overlaps = 0
    for d in load_all(tmp_path):
        if d["family"] != "motif_rich":
            continue
        pos = d["expected"]["positions"]
        overlaps += sum(1 for a, b in zip(pos, pos[1:]) if b - a < d["m"])
    assert overlaps > 0


def test_expected_matches_oracle_and_algorithm(tmp_path):
    run(tmp_path)
    for d in load_all(tmp_path):
        assert d["expected"]["positions"] == oracle_find_all(d["sequence"], d["motif"])
        assert find_motifs(d["sequence"], d["motif"]).positions == \
            d["expected"]["positions"], d["id"]


def test_metadata_records_seed_and_rule(tmp_path):
    run(tmp_path)
    for d in load_all(tmp_path):
        assert d["meta"]["master_seed"] == 7
        assert d["meta"]["synthetic"] is True
        assert "sequence_seed" in d["meta"] and "parameters" in d["meta"]


def test_reproducible_same_seed(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    a.mkdir(); b.mkdir()
    run(a); run(b)
    files_a = {p.relative_to(a): p.read_text() for p in a.rglob("*.json")
               if p.name != "config.json"}
    files_b = {p.relative_to(b): p.read_text() for p in b.rglob("*.json")
               if p.name != "config.json"}
    assert files_a == files_b and files_a


def test_different_seed_changes_data(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    a.mkdir(); b.mkdir()
    run(a, master_seed=1); run(b, master_seed=2)
    seq = lambda r: [d["sequence"] for d in load_all(r)]
    assert seq(a) != seq(b)


def test_refuses_overwrite_without_force(tmp_path):
    assert run(tmp_path) == 0
    before = (tmp_path / "data/generated/index.json").read_text()
    assert run(tmp_path) == 1
    assert (tmp_path / "data/generated/index.json").read_text() == before


def test_force_overwrites(tmp_path):
    assert run(tmp_path) == 0
    cfg_file = tmp_path / "config.json"
    assert gd.main(["--config", str(cfg_file), "--root", str(tmp_path),
                    "--force"]) == 0


def test_null_master_seed_is_rejected(tmp_path):
    assert run(tmp_path, master_seed=None) == 1
    assert not (tmp_path / "data").exists()


def test_unit_generators_are_deterministic():
    assert gd.generate_random_sequence(40, 5) == gd.generate_random_sequence(40, 5)
    assert gd.generate_random_sequence(40, 5) != gd.generate_random_sequence(40, 6)
    assert gd.generate_motif_poor_sequence(60, "ACG", 3) == \
        gd.generate_motif_poor_sequence(60, "ACG", 3)


def test_random_family_roughly_uniform():
    s = gd.generate_random_sequence(8000, 11)
    for base in "ACGT":
        assert 1700 < s.count(base) < 2300        # 25% +- slack
