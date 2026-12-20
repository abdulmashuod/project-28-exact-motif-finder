"""Phase 8: the experiment runner records correct, never-overwritten results."""
import csv
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from experiments import generate_data as gd          # noqa: E402
from experiments import run_experiments as rx        # noqa: E402
from motif_finder import find_motifs                 # noqa: E402

CONFIG = {
    "master_seed": 3, "sequence_lengths": [50, 100], "motif_lengths": [2, 4],
    "families": ["random", "motif_rich", "motif_poor"], "family_parameters": {},
    "replicates_per_setting": 2,
    "timing": {"enabled": False, "warmup_runs": 1, "measured_runs": 2,
               "statistic": "median"},
    "paths": {"generated": "data/generated", "metadata": "data/metadata",
              "expected": "data/expected", "raw_results": "results/raw"},
}


@pytest.fixture
def project(tmp_path):
    (tmp_path / "config.json").write_text(json.dumps(CONFIG))
    assert gd.main(["--config", str(tmp_path / "config.json"),
                    "--root", str(tmp_path)]) == 0
    return tmp_path


def run(project, *extra):
    return rx.main(["--config", str(project / "config.json"),
                    "--root", str(project), *extra])


def read_rows(project):
    files = sorted((project / "results/raw").glob("run_*.csv"))
    with files[-1].open(newline="") as f:
        return list(csv.DictReader(f))


def test_runs_every_dataset_and_all_correct(project):
    assert run(project) == 0
    rows = read_rows(project)
    assert len(rows) == 3 * 2 * 2 * 2                    # 24
    assert all(r["correct"] == "True" for r in rows)


def test_counts_respect_theory(project):
    run(project)
    for r in read_rows(project):
        windows, comps = int(r["windows"]), int(r["comparisons"])
        assert int(r["positions_examined"]) == windows == int(r["n"]) - int(r["m"]) + 1
        assert windows <= comps <= int(r["max_comparisons"])


def test_rows_match_a_direct_call(project):
    run(project)
    for r in read_rows(project)[:6]:
        ds = json.loads(next((project / "data/generated").glob(
            f"*/{r['dataset_id']}.json")).read_text())
        res = find_motifs(ds["sequence"], ds["motif"])
        assert int(r["comparisons"]) == res.comparisons
        assert int(r["matches"]) == res.matches_found


def test_info_file_records_environment(project):
    run(project)
    info = json.loads(next((project / "results/raw").glob("*_info.json")).read_text())
    assert info["python_version"] and info["platform"]
    assert info["datasets_run"] == 24 and info["all_correct"] is True
    assert info["timing_enabled"] is False


def test_never_overwrites_old_results(project):
    run(project); run(project); run(project)
    files = list((project / "results/raw").glob("run_*.csv"))
    assert len(files) == 3 and len({f.name for f in files}) == 3


def test_timing_flag_adds_times(project):
    assert run(project, "--timing") == 0
    assert all(float(r["time_median_s"]) > 0 for r in read_rows(project))


def test_no_timing_by_default(project):
    run(project)
    assert all(r["time_median_s"] == "" for r in read_rows(project))


def test_wrong_answer_is_detected(project, monkeypatch):
    real = rx.find_motifs

    def broken(seq, motif):
        r = real(seq, motif)
        return type(r)(positions=r.positions[:-1] if r.positions else [0],
                       comparisons=r.comparisons,
                       positions_examined=r.positions_examined,
                       sequence_length=r.sequence_length,
                       motif_length=r.motif_length)
    monkeypatch.setattr(rx, "find_motifs", broken)
    assert run(project) == 2
    assert any(r["correct"] == "False" for r in read_rows(project))


def test_missing_data_gives_clear_error(tmp_path):
    (tmp_path / "config.json").write_text(json.dumps(CONFIG))
    assert rx.main(["--config", str(tmp_path / "config.json"),
                    "--root", str(tmp_path)]) == 1
