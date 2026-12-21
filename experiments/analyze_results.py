"""Phase 9: read results/raw/*, write results/processed, tables and figures.

Tables: counts by (family, n, m). Figures: labelled, simple (matplotlib).
Do NOT claim that graphs prove complexity; compare against the derived
bounds only as supporting evidence.

Reads the newest run in results/raw/ (or --run <run_id>) and writes:
  results/processed/comparisons_summary.csv   all statistics per (family,n,m)
  results/processed/analysis_info.json        which run files were used
  results/tables/comparisons_by_family_n_m.{csv,md}
  results/tables/theory_check.md              counts vs derived bounds
  results/tables/timing_summary.md            only if a run has timing data
  results/figures/*.png
Derived bounds drawn on the figures (n = text length, m = motif length,
w = n - m + 1 alignments):  lower bound w (>= 1 comparison per alignment),
upper bound w*m (worst case), and for uniform random DNA the expected
comparisons per alignment sum_{k=0}^{m-1} 4^-k.
"""
import argparse
import csv
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FAMILY_COLORS = {"random": "#1f77b4", "motif_rich": "#ff7f0e",
                 "motif_poor": "#2ca02c"}


# ------------------------------------------------------------------ loading
def read_run(csv_path: Path) -> list[dict]:
    rows = []
    with csv_path.open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            for key in ("n", "m", "replicate", "matches", "comparisons",
                        "positions_examined", "windows", "max_comparisons"):
                r[key] = int(r[key])
            r["correct"] = r["correct"] == "True"
            r["time_median_s"] = (float(r["time_median_s"])
                                  if r["time_median_s"] != "" else None)
            rows.append(r)
    return rows


def find_runs(raw_dir: Path) -> list[Path]:
    return sorted(p for p in raw_dir.glob("run_*.csv")
                  if not p.name.endswith("_info.csv"))


# --------------------------------------------------------------- statistics
def summarise(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[(r["family"], r["n"], r["m"])].append(r)
    out = []
    for (family, n, m), g in sorted(groups.items()):
        comps = [r["comparisons"] for r in g]
        windows = g[0]["windows"]
        out.append({
            "family": family, "n": n, "m": m, "replicates": len(g),
            "windows": windows,
            "comparisons_mean": statistics.mean(comps),
            "comparisons_min": min(comps), "comparisons_max": max(comps),
            "comparisons_stdev": statistics.pstdev(comps),
            "matches_mean": statistics.mean(r["matches"] for r in g),
            "per_window_mean": statistics.mean(comps) / windows if windows else 0.0,
            "lower_bound": windows, "upper_bound": windows * m,
            "fraction_of_worst_case": (statistics.mean(comps) / (windows * m)
                                       if windows else 0.0),
        })
    return out


def expected_random_per_window(m: int) -> float:
    """Expected comparisons per alignment on uniform random DNA."""
    return sum(0.25 ** k for k in range(m))


def md_table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |",
             "|" + "|".join("---" for _ in headers) + "|"]
    lines += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(lines) + "\n"


def write_csv(path: Path, fieldnames, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


# ------------------------------------------------------------------- tables
def write_tables(summary, tables_dir: Path, processed_dir: Path):
    fields = list(summary[0].keys())
    write_csv(processed_dir / "comparisons_summary.csv", fields, summary)

    compact = [{"family": s["family"], "n": s["n"], "m": s["m"],
                "replicates": s["replicates"],
                "mean_comparisons": round(s["comparisons_mean"], 1),
                "min": s["comparisons_min"], "max": s["comparisons_max"],
                "mean_matches": round(s["matches_mean"], 1)} for s in summary]
    write_csv(tables_dir / "comparisons_by_family_n_m.csv",
              list(compact[0].keys()), compact)
    (tables_dir / "comparisons_by_family_n_m.md").write_text(
        "# Character comparisons by (family, n, m)\n\n" +
        md_table(["family", "n", "m", "replicates", "mean comparisons",
                  "min", "max", "mean matches"],
                 [list(c.values()) for c in compact]), encoding="utf-8")

    theory_rows, all_ok = [], True
    for s in summary:
        ok = s["comparisons_min"] >= s["lower_bound"] and \
            s["comparisons_max"] <= s["upper_bound"]
        all_ok &= ok
        theory_rows.append([s["family"], s["n"], s["m"], s["lower_bound"],
                            s["comparisons_min"],
                            round(s["comparisons_mean"], 1),
                            s["comparisons_max"], s["upper_bound"],
                            f"{s['fraction_of_worst_case']:.3f}",
                            "yes" if ok else "NO"])
    (tables_dir / "theory_check.md").write_text(
        "# Measured comparisons vs derived bounds\n\n"
        "Bounds: lower = n-m+1 (every alignment needs >= 1 comparison), "
        "upper = (n-m+1)*m (every alignment compares all m characters).\n"
        "These tables are supporting evidence only; they do not prove "
        "complexity.\n\n" +
        md_table(["family", "n", "m", "lower bound", "min", "mean", "max",
                  "upper bound", "mean / upper", "within bounds"], theory_rows),
        encoding="utf-8")
    return all_ok


def write_timing_table(rows, tables_dir: Path):
    groups = defaultdict(list)
    for r in rows:
        groups[(r["family"], r["n"], r["m"])].append(r["time_median_s"])
    table = [[f, n, m, f"{statistics.mean(t) * 1e6:.1f}"]
             for (f, n, m), t in sorted(groups.items())]
    (tables_dir / "timing_summary.md").write_text(
        "# Mean run time per search (microseconds)\n\n"
        "Secondary evidence only: machine-dependent and includes validation "
        "and counting overhead. Operation counts are the primary evidence.\n\n"
        + md_table(["family", "n", "m", "mean time (us)"], table),
        encoding="utf-8")


# ------------------------------------------------------------------ figures
def _grid(plt, count):
    cols = 2 if count == 4 else min(count, 3)
    rows = -(-count // cols)
    fig, axes = plt.subplots(rows, cols, figsize=(5 * cols, 4 * rows),
                             squeeze=False)
    flat = list(axes.flat)
    for extra in flat[count:]:
        extra.set_visible(False)
    return fig, flat[:count]


def figures(summary, timing_rows, fig_dir: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig_dir.mkdir(parents=True, exist_ok=True)
    families = [f for f in FAMILY_COLORS if any(s["family"] == f for s in summary)]
    ns = sorted({s["n"] for s in summary})
    ms = sorted({s["m"] for s in summary})
    made = []

    # 1. comparisons vs n (one panel per m)
    fig, axes = _grid(plt, len(ms))
    for ax, m in zip(axes, ms):
        for fam in families:
            pts = [s for s in summary if s["family"] == fam and s["m"] == m]
            ax.plot([p["n"] for p in pts], [p["comparisons_mean"] for p in pts],
                    marker="o", color=FAMILY_COLORS[fam], label=fam)
        ax.plot(ns, [n - m + 1 for n in ns], "k--", lw=1,
                label="lower bound n-m+1")
        ax.plot(ns, [(n - m + 1) * m for n in ns], "r--", lw=1,
                label="upper bound (n-m+1)*m")
        ax.set(title=f"Motif length m = {m}", xlabel="Text length n",
               ylabel="Mean character comparisons")
        ax.grid(alpha=0.3)
    axes[0].legend(fontsize=8)
    fig.suptitle("Comparisons vs text length n (mean of replicates)")
    fig.tight_layout()
    fig.savefig(fig_dir / "comparisons_vs_n.png", dpi=150); plt.close(fig)
    made.append("comparisons_vs_n.png")

    # 2. comparisons vs m (one panel per n)
    fig, axes = _grid(plt, len(ns))
    for ax, n in zip(axes, ns):
        for fam in families:
            pts = [s for s in summary if s["family"] == fam and s["n"] == n]
            ax.plot([p["m"] for p in pts], [p["comparisons_mean"] for p in pts],
                    marker="o", color=FAMILY_COLORS[fam], label=fam)
        ax.plot(ms, [n - m + 1 for m in ms], "k--", lw=1,
                label="lower bound n-m+1")
        ax.plot(ms, [(n - m + 1) * m for m in ms], "r--", lw=1,
                label="upper bound (n-m+1)*m")
        ax.set_xticks(ms)
        ax.set(title=f"Text length n = {n}", xlabel="Motif length m",
               ylabel="Mean character comparisons")
        ax.grid(alpha=0.3)
    axes[0].legend(fontsize=8)
    fig.suptitle("Comparisons vs motif length m (mean of replicates)")
    fig.tight_layout()
    fig.savefig(fig_dir / "comparisons_vs_m.png", dpi=150); plt.close(fig)
    made.append("comparisons_vs_m.png")

    # 3. comparisons per alignment by family and m
    fig, ax = plt.subplots(figsize=(7, 4.5))
    width = 0.8 / len(families)
    for i, fam in enumerate(families):
        vals = []
        for m in ms:
            pts = [s for s in summary if s["family"] == fam and s["m"] == m]
            vals.append(statistics.mean(p["per_window_mean"] for p in pts))
        xs = [k + (i - (len(families) - 1) / 2) * width for k in range(len(ms))]
        ax.bar(xs, vals, width, color=FAMILY_COLORS[fam], label=fam)
    if "random" in families:        # mark the derived expectation on the RANDOM bars
        offset = (families.index("random") - (len(families) - 1) / 2) * width
        for k, m in enumerate(ms):
            ax.hlines(expected_random_per_window(m), k + offset - width / 2,
                      k + offset + width / 2, colors="black", linewidth=2.5,
                      label="derived expectation, uniform random DNA"
                      if k == 0 else None)
    ax.set_xticks(range(len(ms)), [f"m = {m}" for m in ms])
    ax.set(xlabel="Motif length", ylabel="Mean comparisons per alignment",
           title="Comparisons per alignment by data family")
    ax.legend(fontsize=8); ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(fig_dir / "comparisons_per_alignment_by_family.png", dpi=150)
    plt.close(fig)
    made.append("comparisons_per_alignment_by_family.png")

    # 4. timing vs n (only if timing data exists)
    if timing_rows:
        groups = defaultdict(list)
        for r in timing_rows:
            groups[(r["family"], r["n"], r["m"])].append(r["time_median_s"])
        fig, axes = _grid(plt, len(ms))
        for ax, m in zip(axes, ms):
            for fam in families:
                pts = sorted((n, statistics.mean(t) * 1e6)
                             for (f, n, mm), t in groups.items()
                             if f == fam and mm == m)
                ax.plot([p[0] for p in pts], [p[1] for p in pts], marker="o",
                        color=FAMILY_COLORS[fam], label=fam)
            ax.set(title=f"Motif length m = {m}", xlabel="Text length n",
                   ylabel="Mean time per search (microseconds)")
            ax.grid(alpha=0.3)
        axes[0].legend(fontsize=8)
        fig.suptitle("Run time vs n (secondary, machine-dependent evidence)")
        fig.tight_layout()
        fig.savefig(fig_dir / "time_vs_n.png", dpi=150); plt.close(fig)
        made.append("time_vs_n.png")
    return made


# --------------------------------------------------------------------- main
def analyze(config: dict, root: Path, run: str | None,
            allow_incorrect: bool) -> int:
    try:
        import matplotlib  # noqa: F401
    except ImportError:
        print("ERROR: matplotlib is not installed. Run: "
              "python -m pip install matplotlib", file=sys.stderr)
        return 1
    raw_dir = root / config["paths"]["raw_results"]
    results_dir = raw_dir.parent
    runs = find_runs(raw_dir) if raw_dir.exists() else []
    if not runs:
        print("ERROR: no results found in results/raw. Run: python "
              "scripts/run_experiments.py", file=sys.stderr)
        return 1
    if run:
        chosen = [p for p in runs if p.stem == run or p.name == run
                  or p == Path(run)]
        if not chosen:
            print(f"ERROR: run {run!r} not found in {raw_dir}", file=sys.stderr)
            return 1
        counts_path = chosen[0]
    else:
        counts_path = runs[-1]
    rows = read_run(counts_path)
    if not rows:
        print(f"ERROR: {counts_path.name} has no rows.", file=sys.stderr)
        return 1
    wrong = [r["dataset_id"] for r in rows if not r["correct"]]
    if wrong and not allow_incorrect:
        print(f"ERROR: {len(wrong)} dataset(s) were answered WRONG in "
              f"{counts_path.name} (e.g. {wrong[0]}). Fix the algorithm "
              "first, or use --allow-incorrect.", file=sys.stderr)
        return 2

    timing_path, timing_rows = None, []
    for p in reversed(runs):
        candidate = read_run(p)
        if candidate and all(r["time_median_s"] is not None for r in candidate):
            timing_path, timing_rows = p, candidate
            break

    summary = summarise(rows)
    tables_dir, processed_dir, fig_dir = (results_dir / x for x in
                                          ("tables", "processed", "figures"))
    within = write_tables(summary, tables_dir, processed_dir)
    if timing_rows:
        write_timing_table(timing_rows, tables_dir)
    made = figures(summary, timing_rows, fig_dir)
    (processed_dir / "analysis_info.json").write_text(json.dumps({
        "counts_run": counts_path.name,
        "timing_run": timing_path.name if timing_path else None,
        "datasets": len(rows), "settings": len(summary),
        "all_within_derived_bounds": within, "figures": made,
        "note": "Evidence supports, but does not prove, the derived bounds."},
        indent=2) + "\n", encoding="utf-8")

    print(f"Analysed {counts_path.name}: {len(rows)} datasets, "
          f"{len(summary)} settings.")
    print(f"All measurements within derived bounds: {'yes' if within else 'NO'}")
    print(f"Timing data: {timing_path.name if timing_path else 'none (run with --timing)'}")
    print(f"Wrote tables -> {tables_dir}\nWrote figures -> {fig_dir} "
          f"({len(made)} files)")
    return 0 if within else 3


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", type=Path,
                        default=ROOT / "experiments" / "config.json")
    parser.add_argument("--root", type=Path, default=ROOT,
                        help="folder that the config paths are relative to")
    parser.add_argument("--run", help="run id or csv name (default: newest)")
    parser.add_argument("--allow-incorrect", action="store_true",
                        help="analyse a run even if some answers were wrong")
    args = parser.parse_args(argv)
    config = json.loads(args.config.read_text(encoding="utf-8"))
    return analyze(config, args.root, args.run, args.allow_incorrect)


if __name__ == "__main__":
    raise SystemExit(main())
