"""Phase 9: tables and figures are produced correctly from raw results."""
import csv
import json
import statistics
import sys
from pathlib import Path

import pytest

pytest.importorskip("matplotlib")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from experiments import analyze_results as ar        # noqa: E402
from experiments import generate_data as gd          # noqa: E402
from experiments import run_experiments as rx        # noqa: E402

CONFIG = {
    "master_seed": 5, "sequence_lengths": [50, 100], "motif_lengths": [2, 4],
    "families": ["random", "motif_rich", "motif_poor"], "family_parameters": {},
    "replicates_per_setting": 3,
    "timing": {"enabled": False, "warmup_runs": 1, "measured_runs": 2,
               "statistic": "median"},
    "paths": {"generated": "data/generated", "metadata": "data/metadata",
              "expected": "data/expected", "raw_results": "results/raw"},
}


@pytest.fixture
def project(tmp_path):
    cfg = str(tmp_path / "config.json")
    (tmp_path / "config.json").write_text(json.dumps(CONFIG))
    assert gd.main(["--config", cfg, "--root", str(tmp_path)]) == 0
    assert rx.main(["--config", cfg, "--root", str(tmp_path)]) == 0
    return tmp_path


def analyze(project, *extra):
    return ar.main(["--config", str(project / "config.json"),
                    "--root", str(project), *extra])


def test_outputs_exist(project):
    assert analyze(project) == 0
    res = project / "results"
    for rel in ["processed/comparisons_summary.csv",
                "processed/analysis_info.json",
                "tables/comparisons_by_family_n_m.csv",
                "tables/comparisons_by_family_n_m.md",
                "tables/theory_check.md",
                "figures/comparisons_vs_n.png",
                "figures/comparisons_vs_m.png",
                "figures/comparisons_per_alignment_by_family.png"]:
        assert (res / rel).stat().st_size > 0, rel
    assert not (res / "figures/time_vs_n.png").exists()   # no timing yet


def test_summary_has_one_row_per_setting(project):
    analyze(project)
    with (project / "results/processed/comparisons_summary.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 3 * 2 * 2                      # families x n x m


def test_summary_values_match_raw(project):
    analyze(project)
    raw = next((project / "results/raw").glob("run_*.csv"))
    with raw.open() as f:
        raw_rows = list(csv.DictReader(f))
    with (project / "results/processed/comparisons_summary.csv").open() as f:
        for s in csv.DictReader(f):
            comps = [int(r["comparisons"]) for r in raw_rows
                     if r["family"] == s["family"] and r["n"] == s["n"]
                     and r["m"] == s["m"]]
            assert len(comps) == int(s["replicates"]) == 3
            assert float(s["comparisons_mean"]) == pytest.approx(statistics.mean(comps))
            assert int(s["comparisons_min"]) == min(comps)
            assert int(s["comparisons_max"]) == max(comps)


def test_theory_check_all_within_bounds(project):
    analyze(project)
    info = json.loads((project / "results/processed/analysis_info.json").read_text())
    assert info["all_within_derived_bounds"] is True
    assert "| NO |" not in (project / "results/tables/theory_check.md").read_text()


def test_expected_random_formula():
    assert ar.expected_random_per_window(1) == 1.0
    assert ar.expected_random_per_window(2) == 1.25
    assert ar.expected_random_per_window(8) == pytest.approx(4 / 3, abs=1e-4)


def test_timing_outputs_appear_with_timing_run(project):
    assert rx.main(["--config", str(project / "config.json"),
                    "--root", str(project), "--timing"]) == 0
    assert analyze(project) == 0
    assert (project / "results/figures/time_vs_n.png").stat().st_size > 0
    assert (project / "results/tables/timing_summary.md").exists()


def test_refuses_wrong_results(project):
    raw = next((project / "results/raw").glob("run_*.csv"))
    text = raw.read_text().replace(",True,", ",False,", 1)
    raw.write_text(text)
    assert analyze(project) == 2
    assert analyze(project, "--allow-incorrect") == 0


def test_no_results_gives_clear_error(tmp_path):
    (tmp_path / "config.json").write_text(json.dumps(CONFIG))
    assert ar.main(["--config", str(tmp_path / "config.json"),
                    "--root", str(tmp_path)]) == 1


def test_unknown_run_gives_error(project):
    assert analyze(project, "--run", "run_does_not_exist") == 1
