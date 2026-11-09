"""Paper 4: the pre-registered analysis on the REAL data (preregistration/p4_missing_juniors.md,
section 0.1 steps 5-6, section 17).

Refuses to run unless:
  1. the tag prereg-p4-v1 exists (p4_load.TAG);
  2. the frozen paths (every Paper 4 module, the loaders, build and ingest code, utils/io.py,
     R/p4_honestdid.R, the config and the preregistration) have no diff against the tag;
  3. the sha256 of config/p4_prereg.yaml equals that of the config blob at the tag, the sha256 of
     the preregistration document is logged in docs/decisions.md (the freeze entry), and the
     config has no open item (p4_analysis.config_complete: `pending` empty, derived inputs pinned);
  4. every raw file of the sources in the config's raw_sources matches the sha256 recorded for it
     in data/provenance.jsonl, and Paper 3's derived files match the sha256 pinned in the config.
Writes papers/p4_missing_juniors/analysis/findings.yaml (every pre-specified estimate, whatever
its sign or label; section 17) and findings_meta.json (tag, commits, hashes, time).

Run (in tmux, logs in logs/): python -m ailabor.analysis.p4_run. The process pins itself to the
config's run.cpu_set with one BLAS thread and stops if MemAvailable falls below run.mem_min_gb.
Logged deviations run on their own: python -m ailabor.analysis.p4_run --deviation 1
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import time

import yaml

from ailabor.analysis import p4_load as L
from ailabor.utils import io

OUT = io.ROOT / "papers" / "p4_missing_juniors" / "analysis"
CONFIG = L.CONFIG
PREREG = "preregistration/p4_missing_juniors.md"
FROZEN_PATHS = ["src/ailabor/analysis/p4_analysis.py", "src/ailabor/analysis/p4_load.py",
                "src/ailabor/analysis/p4_layout.py", "src/ailabor/analysis/p4_estimators.py",
                "src/ailabor/analysis/p4_sim.py", "src/ailabor/analysis/p4_dryrun.py",
                "src/ailabor/analysis/p4_fix.py", "src/ailabor/analysis/p4_power9.py",
                "src/ailabor/analysis/p4_realdry.py", "src/ailabor/analysis/p4_run.py",
                "src/ailabor/build/p4_samples.py", "src/ailabor/build/crosswalks.py",
                "src/ailabor/build/exposure.py", "src/ailabor/ingest/p4.py",
                "src/ailabor/utils/io.py", "R/p4_honestdid.R", CONFIG, PREREG]
DEVIATIONS: dict = {}   # k -> function(inputs, cfg) -> dict, added only with a logged deviation


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=io.ROOT, capture_output=True, text=True,
                          check=True).stdout.strip()


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def meta() -> dict:
    return {"tag": L.TAG, "tag_commit": git("rev-list", "-n", "1", L.TAG),
            "head": git("rev-parse", "HEAD"),
            "dirty": bool(git("status", "--porcelain", "--", *FROZEN_PATHS)),
            "config_sha256": sha256_bytes((io.ROOT / CONFIG).read_bytes()),
            "prereg_sha256": sha256_bytes((io.ROOT / PREREG).read_bytes()),
            "run_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}


def recorded_hashes(source: str) -> dict[str, str]:
    """file (relative path) -> sha256 from data/provenance.jsonl for one source."""
    out = {}
    for line in (io.ROOT / "data" / "provenance.jsonl").read_text().splitlines():
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue
        if r.get("source") == source:
            out[r["file"]] = r["sha256"]
    return out


def check_inputs(c: dict) -> None:
    """Step 4 of the docstring: raw pulls against provenance, derived inputs against the config."""
    for s in c["raw_sources"]:
        rec = recorded_hashes(s)
        d = io.latest_pull(s)
        files = [f for f in d.iterdir() if f.is_file() and f.name != "extract.json"]
        if not files:
            raise SystemExit(f"input check failed: no files for {s}")
        for f in files:
            rel = f"data/raw/{s}/{d.name}/{f.name}"
            want = rec.get(rel)
            if want is None:
                raise SystemExit(f"input check failed: {rel} has no provenance record")
            if io.sha256_file(f) != want:
                raise SystemExit(f"input check failed: {rel} differs from its provenance sha256")
    for rel, want in c["derived_inputs"].items():
        if not want or io.sha256_file(io.ROOT / rel) != want:
            raise SystemExit(f"input check failed: {rel} differs from the pinned sha256")


def check_frozen(c: dict) -> None:
    """Section 0.1, step 6: tag, frozen paths, config hash, logged document hash, no open item."""
    from ailabor.analysis.p4_analysis import config_complete
    if not L.frozen():
        raise SystemExit(f"not frozen: create the {L.TAG} tag first (preregistration section 0.1)")
    changed = git("diff", "--name-only", L.TAG, "--", *FROZEN_PATHS)
    if changed:
        # a logged deviation: the sha256 of the whole diff from the tag must appear in decisions.md
        dh = sha256_bytes(subprocess.run(["git", "diff", L.TAG, "--", *FROZEN_PATHS], cwd=io.ROOT,
                                         capture_output=True, check=True).stdout)
        if dh not in (io.ROOT / "docs" / "decisions.md").read_text():
            raise SystemExit(f"analysis code differs from {L.TAG}; log a deviation first "
                             f"(diff sha256 {dh}):\n{changed}")
    tagged = subprocess.run(["git", "show", f"{L.TAG}:{CONFIG}"], cwd=io.ROOT,
                            capture_output=True, check=True).stdout
    if sha256_bytes(tagged) != sha256_bytes((io.ROOT / CONFIG).read_bytes()):
        raise SystemExit("config hash differs from the tagged config")
    doc = sha256_bytes((io.ROOT / PREREG).read_bytes())
    if doc not in (io.ROOT / "docs" / "decisions.md").read_text():
        raise SystemExit(f"the preregistration sha256 {doc} is not logged in docs/decisions.md")
    open_items = config_complete(c)
    if open_items:
        raise SystemExit(f"config has open items: {open_items}")


def write(res: dict, name: str) -> None:
    import numpy as np
    import pandas as pd

    def plain(x):
        if isinstance(x, dict):
            return {str(k): plain(v) for k, v in x.items()}
        if isinstance(x, (list, tuple)):
            return [plain(v) for v in x]
        if isinstance(x, (pd.DataFrame, pd.Series)):
            return plain(x.to_dict())
        if isinstance(x, np.ndarray):
            return plain(x.tolist())
        if isinstance(x, (np.integer,)):
            return int(x)
        if isinstance(x, (np.floating, float)):
            return float(x) if np.isfinite(x) else None
        if isinstance(x, (np.bool_,)):
            return bool(x)
        return x
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(yaml.safe_dump(plain(res), sort_keys=False, width=100))


def pin(c: dict) -> None:
    for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
        os.environ[k] = "1"
    os.sched_setaffinity(0, set(c["run"]["cpu_set"]))
    from ailabor.analysis import p4_dryrun as dr
    dr.MIN_MEM_GB = float(c["run"]["mem_min_gb"])
    dr.start_mem_watchdog()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--deviation", type=int)
    args = ap.parse_args()
    c = L.cfg()
    from ailabor.analysis import p4_analysis as A
    if args.deviation is not None:
        if not L.frozen():
            raise SystemExit(f"not frozen: create the {L.TAG} tag first")
        if args.deviation not in DEVIATIONS:
            raise SystemExit(f"deviation {args.deviation} is not defined; log it in "
                             "docs/decisions.md and add it to DEVIATIONS")
        pin(c)
        check_inputs(c)
        res = {"deviation": args.deviation,
               **DEVIATIONS[args.deviation](A.build_inputs(c, "real"), c), "meta": meta()}
        write(res, f"findings_deviation{args.deviation}.yaml")
        return
    check_frozen(c)
    pin(c)
    check_inputs(c)
    inp = A.build_inputs(c, "real")
    t0 = time.time()
    res = A.run_all(inp, c)
    res["seconds"] = round(time.time() - t0, 1)
    write(res, "findings.yaml")
    (OUT / "findings_meta.json").write_text(json.dumps(meta(), indent=1) + "\n")
    print(f"wrote {OUT / 'findings.yaml'} in {res['seconds']} s")


if __name__ == "__main__":
    main()
