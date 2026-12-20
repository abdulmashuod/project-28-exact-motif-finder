"""Phase 8: run the assessed algorithm over generated data.

Per run: call find_motifs, compare positions with the oracle (and with the
expected positions stored at generation time), record n, m, family, seed,
comparisons, positions_examined, matches, correct(bool).
Save to a NEW timestamped file in results/raw/ (never overwrite old raw data).
Timing (secondary, optional): time.perf_counter(), 1 warm-up, 5 runs, median;
record Python version + machine details. Timing code lives HERE, not in the
algorithm. Operation counts are the primary evidence.

Output (per run):
  results/raw/run_<UTC timestamp>.csv        one row per dataset
  results/raw/run_<UTC timestamp>_info.json  python/machine/config/git info
"""
import argparse
import csv
import json
import platform
import statistics
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from motif_finder import find_motifs                 # noqa: E402
from motif_finder.oracle import oracle_find_all      # noqa: E402

COLUMNS = ["run_id", "dataset_id", "family", "n", "m", "replicate",
           "master_seed", "sequence_seed", "matches", "comparisons",
           "positions_examined", "windows", "max_comparisons", "correct",
           "time_median_s"]


def time_search(sequence, motif, warmup_runs, measured_runs, statistic):
    """Secondary evidence only. Includes validation + counting overhead."""
    for _ in range(warmup_runs):
        find_motifs(sequence, motif)
    samples = []
    for _ in range(measured_runs):
        start = time.perf_counter()
        find_motifs(sequence, motif)
        samples.append(time.perf_counter() - start)
    return {"median": statistics.median, "mean": statistics.mean,
            "min": min}[statistic](samples)


def _claim_run_id(raw_dir: Path) -> str:
    """Create a brand-new, empty results file; never reuse an existing one."""
    raw_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    for k in range(1000):
        run_id = f"run_{stamp}" + (f"_{k}" if k else "")
        try:
            (raw_dir / f"{run_id}.csv").touch(exist_ok=False)
            return run_id
        except FileExistsError:
            continue
    raise RuntimeError("could not create a new results file")


def _git_commit():
    try:
        out = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                             capture_output=True, text=True, timeout=10)
        return out.stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


def run_all(config: dict, root: Path, timing: bool) -> int:
    paths = config["paths"]
    gen_dir, meta_dir, exp_dir, raw_dir = (
        root / paths[k] for k in ("generated", "metadata", "expected",
                                  "raw_results"))
    index_file = gen_dir / "index.json"
    if not index_file.exists():
        print("ERROR: no datasets found. Run: python "
              "scripts/generate_datasets.py", file=sys.stderr)
        return 1
    index = json.loads(index_file.read_text(encoding="utf-8"))

    tcfg = config.get("timing", {})
    run_id = _claim_run_id(raw_dir)
    rows = []
    for entry in index:
        ds = json.loads((root / entry["path"]).read_text(encoding="utf-8"))
        meta = json.loads((meta_dir / f"{ds['id']}.json").read_text(encoding="utf-8"))
        stored = json.loads((exp_dir / f"{ds['id']}.json").read_text(encoding="utf-8"))

        result = find_motifs(ds["sequence"], ds["motif"])
        oracle = oracle_find_all(ds["sequence"], ds["motif"])
        correct = (result.positions == oracle == stored["positions"])

        seconds = ""
        if timing:
            seconds = time_search(ds["sequence"], ds["motif"],
                                  tcfg.get("warmup_runs", 1),
                                  tcfg.get("measured_runs", 5),
                                  tcfg.get("statistic", "median"))
        windows = max(0, ds["n"] - ds["m"] + 1)
        rows.append({
            "run_id": run_id, "dataset_id": ds["id"], "family": ds["family"],
            "n": ds["n"], "m": ds["m"], "replicate": ds["replicate"],
            "master_seed": meta["master_seed"],
            "sequence_seed": meta["sequence_seed"],
            "matches": result.matches_found,
            "comparisons": result.comparisons,
            "positions_examined": result.positions_examined,
            "windows": windows, "max_comparisons": windows * ds["m"],
            "correct": correct, "time_median_s": seconds})

    csv_path = raw_dir / f"{run_id}.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    all_correct = all(r["correct"] for r in rows)
    info = {"run_id": run_id,
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "python_version": sys.version, "platform": platform.platform(),
            "machine": platform.machine(), "processor": platform.processor(),
            "git_commit": _git_commit(), "timing_enabled": timing,
            "timing_settings": tcfg if timing else None,
            "datasets_run": len(rows), "all_correct": all_correct,
            "config": config}
    (raw_dir / f"{run_id}_info.json").write_text(
        json.dumps(info, indent=2) + "\n", encoding="utf-8")

    print(f"{run_id}: {len(rows)} datasets, "
          f"{sum(r['correct'] for r in rows)} correct, "
          f"{sum(not r['correct'] for r in rows)} WRONG")
    for family in config["families"]:
        fam = [r for r in rows if r["family"] == family]
        if fam:
            avg = sum(r["comparisons"] for r in fam) / len(fam)
            print(f"  {family:11s} avg comparisons = {avg:9.1f}")
    print(f"Saved: {csv_path}")
    return 0 if all_correct else 2


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", type=Path,
                        default=ROOT / "experiments" / "config.json")
    parser.add_argument("--root", type=Path, default=ROOT,
                        help="folder that the config paths are relative to")
    parser.add_argument("--timing", action="store_true",
                        help="also record run time (overrides config)")
    args = parser.parse_args(argv)
    config = json.loads(args.config.read_text(encoding="utf-8"))
    timing = args.timing or bool(config.get("timing", {}).get("enabled"))
    return run_all(config, args.root, timing)


if __name__ == "__main__":
    raise SystemExit(main())
