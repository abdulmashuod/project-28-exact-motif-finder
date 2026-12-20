"""Phase 7: reproducible synthetic DNA generation (NO real biological data).

For every dataset write:
  data/generated/<family>/<id>.json  - the sequence + motif
  data/metadata/<id>.json            - seed, family, generation parameters,
                                       motif, n, m, rule description
  data/expected/<id>.json            - true occurrences (from the ORACLE)
  data/generated/index.json          - list of all datasets (for Phase 8)
Use random.Random(seed) (never the global RNG) so runs are reproducible.
Refuse to overwrite existing files unless an explicit --force flag is given.

One dataset per (family, n, m, replicate). Every seed is derived from
master_seed + the dataset's identity with SHA-256 (NOT Python's hash(), which
changes between runs), so the same config always gives the same files.
This module never imports the assessed algorithm (algorithm.py); only the
oracle is used, to record the true answer.
"""
import argparse
import hashlib
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from motif_finder.oracle import oracle_find_all  # noqa: E402

BASES = "ACGT"
GENERATOR_VERSION = "1.0"
DEFAULT_PARAMS = {
    "random": {},
    "motif_rich": {"density": 0.3, "overlap_probability": 0.5},
    "motif_poor": {},
}


def derive_seed(master_seed: int, *parts) -> int:
    """Stable 64-bit seed from the master seed and the dataset identity."""
    text = "|".join([str(master_seed)] + [str(p) for p in parts])
    return int.from_bytes(hashlib.sha256(text.encode()).digest()[:8], "big")


def generate_random_sequence(n: int, seed: int) -> str:
    """Uniform random A/C/G/T of length n."""
    rng = random.Random(seed)
    return "".join(rng.choice(BASES) for _ in range(n))


def _self_overlap_shifts(motif: str) -> list[int]:
    """Shifts s (1..m-1) where two copies of the motif can overlap."""
    m = len(motif)
    return [s for s in range(1, m) if motif[s:] == motif[:m - s]]


def generate_motif_rich_sequence(n: int, motif: str, seed: int,
                                 density: float = 0.3,
                                 overlap_probability: float = 0.5,
                                 **params) -> str:
    """Sequence with many (incl. overlapping) motif occurrences."""
    rng = random.Random(seed)
    m = len(motif)
    chars = [rng.choice(BASES) for _ in range(n)]
    windows = n - m + 1
    if windows <= 0:
        return "".join(chars)
    shifts = _self_overlap_shifts(motif)
    previous = None
    for _ in range(max(1, round(density * windows))):
        start = rng.randrange(windows)
        if previous is not None and shifts and rng.random() < overlap_probability:
            candidate = previous + rng.choice(shifts)
            if candidate < windows:
                start = candidate
        chars[start:start + m] = motif
        previous = start
    return "".join(chars)


def generate_motif_poor_sequence(n: int, motif: str, seed: int,
                                 **params) -> str:
    """Sequence with NO occurrences: random text, then every occurrence is
    destroyed by changing one character without creating a new occurrence."""
    rng = random.Random(seed)
    m = len(motif)
    chars = [rng.choice(BASES) for _ in range(n)]

    def occurs_at(p: int) -> bool:
        return 0 <= p <= n - m and "".join(chars[p:p + m]) == motif

    for _ in range(100000):
        bad = next((p for p in range(n - m + 1) if occurs_at(p)), None)
        if bad is None:
            return "".join(chars)
        idx = bad + rng.randrange(m)
        old = chars[idx]
        options = [b for b in BASES if b != old]
        rng.shuffle(options)
        for b in options:
            chars[idx] = b
            if not any(occurs_at(p) for p in range(idx - m + 1, idx + 1)):
                break
        else:
            chars[idx] = old          # no safe base here; another try next loop
    raise RuntimeError("could not build a motif-poor sequence")


def _build_sequence(family, n, motif, seed, params):
    if family == "random":
        return generate_random_sequence(n, seed)
    if family == "motif_rich":
        return generate_motif_rich_sequence(n, motif, seed, **params)
    if family == "motif_poor":
        return generate_motif_poor_sequence(n, motif, seed, **params)
    raise ValueError(f"unknown family {family!r}")


def _write(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")


def _family_params(config, family):
    params = dict(DEFAULT_PARAMS.get(family, {}))
    given = config.get("family_parameters", {}).get(family, {})
    params.update({k: v for k, v in given.items() if not k.startswith("_")})
    return params


def generate_all(config: dict, root: Path, force: bool = False) -> int:
    master = config.get("master_seed")
    reps = config.get("replicates_per_setting")
    if not isinstance(master, int) or isinstance(master, bool):
        print("ERROR: config master_seed must be an integer (choose one and "
              "record it in the decision log).", file=sys.stderr)
        return 1
    if not isinstance(reps, int) or isinstance(reps, bool) or reps < 1:
        print("ERROR: config replicates_per_setting must be an integer >= 1.",
              file=sys.stderr)
        return 1

    paths = config["paths"]
    gen_dir, meta_dir, exp_dir = (root / paths[k]
                                  for k in ("generated", "metadata", "expected"))
    jobs = []
    for family in config["families"]:
        for n in config["sequence_lengths"]:
            for m in config["motif_lengths"]:
                for rep in range(reps):
                    ds_id = f"{family}_n{n}_m{m}_r{rep:02d}"
                    jobs.append((family, n, m, rep, ds_id))

    targets = [gen_dir / "index.json"]
    for family, _, _, _, ds_id in jobs:
        targets += [gen_dir / family / f"{ds_id}.json",
                    meta_dir / f"{ds_id}.json", exp_dir / f"{ds_id}.json"]
    existing = [t for t in targets if t.exists()]
    if existing and not force:
        print(f"ERROR: {len(existing)} output file(s) already exist "
              f"(e.g. {existing[0]}). Nothing written. Use --force to "
              "overwrite.", file=sys.stderr)
        return 1

    index = []
    for family, n, m, rep, ds_id in jobs:
        params = _family_params(config, family)
        motif_seed = derive_seed(master, family, n, m, rep, "motif")
        seq_seed = derive_seed(master, family, n, m, rep, "sequence")
        motif = generate_random_sequence(m, motif_seed)
        sequence = _build_sequence(family, n, motif, seq_seed, params)
        positions = oracle_find_all(sequence, motif)

        gen_path = gen_dir / family / f"{ds_id}.json"
        _write(gen_path, {"id": ds_id, "family": family, "replicate": rep,
                          "n": n, "m": m, "motif": motif, "sequence": sequence})
        _write(meta_dir / f"{ds_id}.json", {
            "id": ds_id, "family": family, "replicate": rep, "n": n, "m": m,
            "motif": motif, "master_seed": master,
            "motif_seed": motif_seed, "sequence_seed": seq_seed,
            "parameters": params,
            "rule": config.get("family_parameters", {}).get(family, {}).get("_rule"),
            "generator_version": GENERATOR_VERSION,
            "synthetic": True})
        _write(exp_dir / f"{ds_id}.json", {"id": ds_id, "positions": positions,
                                            "matches": len(positions),
                                            "source": "oracle_find_all"})
        index.append({"id": ds_id, "family": family, "n": n, "m": m,
                      "replicate": rep, "matches": len(positions),
                      "path": gen_path.relative_to(root).as_posix()})
    _write(gen_dir / "index.json", index)

    print(f"Generated {len(index)} datasets (master_seed={master}, "
          f"replicates={reps}).")
    for family in config["families"]:
        rows = [e["matches"] for e in index if e["family"] == family]
        print(f"  {family:11s} datasets={len(rows):3d}  "
              f"matches min/avg/max = {min(rows)}/{sum(rows)/len(rows):.1f}/{max(rows)}")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", type=Path,
                        default=ROOT / "experiments" / "config.json")
    parser.add_argument("--root", type=Path, default=ROOT,
                        help="folder that the config paths are relative to")
    parser.add_argument("--force", action="store_true",
                        help="overwrite existing generated files")
    args = parser.parse_args(argv)
    config = json.loads(args.config.read_text(encoding="utf-8"))
    return generate_all(config, args.root, force=args.force)


if __name__ == "__main__":
    raise SystemExit(main())
