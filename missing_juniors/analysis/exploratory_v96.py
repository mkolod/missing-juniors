"""Paper 4 v9.6 check V96-1 (docs/decisions.md 2026-11-26, logged before computing).
Exploratory: no label, no test of record changes; frozen code is called unchanged.

  cd ~/ai-labor-wt-p4v2 && PYTHONPATH=src taskset -c 0 \\
      /home/marek/ai-labor-program/.venv/bin/python ~/ai-labor-wt-p4v8/papers/p4_missing_juniors/analysis/exploratory_v96.py
The frozen employment PPML without the five audited cells of Table S24 read "split/merged" or "unclear".
Output: exploratory_v96/v1_drop_audited.json next to this file.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ[_k] = "1"

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exploratory_v6 as X6  # noqa: E402
import exploratory_v9 as X9  # noqa: E402

from ailabor.analysis import p4_analysis as A  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "exploratory_v96"
PRE, POST = X6.PRE, X6.POST
DROP = {"split/merged": [5700, 4250, 3600], "unclear": [8965, 1107]}


def main() -> None:
    X9.guard()
    t0 = time.time()
    c, ex, p = X6.setup(PRE + POST)
    occ = ex.occ2010.astype(int).to_numpy()
    drop = [x for v in DROP.values() for x in v]
    assert all((occ == x).sum() == 1 for x in drop), "an audited cell is missing"
    keep = ~np.isin(occ, drop)
    G = int(keep.sum())
    remap = -np.ones(len(ex), int)
    remap[np.flatnonzero(keep)] = np.arange(G)
    e = ex.e.to_numpy()
    sub = X9._cells_from(p, remap, e[keep], PRE + POST)
    # reproduction gate: the same builder on all 475 cells gives the frozen beta
    full = X9._cells_from(p, np.arange(len(ex)), e, PRE + POST)
    del p
    mf = X6.strip(A.ppml_fit(full, ["x"], A.H2_FE, "occ", y="N"))
    print("full", mf["beta"], flush=True)
    m = X6.strip(A.ppml_fit(sub, ["x"], A.H2_FE, "occ", y="N"))
    print("drop5", m["beta"], m["se"], flush=True)
    m["record"] = A.wild_record(c, sub, "N", A.H2_FE, "occ", m, c["inference"]["B_wild"], "v96_drop5")
    mg_of = pd.factorize(ex.major.to_numpy())[0][keep]
    sub["mg"] = mg_of[sub.occ.to_numpy()]
    mm = X6.strip(A.ppml_fit(sub, ["x"], A.H2_FE, "mg", y="N"))
    res = {"dropped": DROP, "n_cells": G, "full_beta_gate": mf["beta"], **m,
           "major_cr1": {k: mm[k] for k in ("beta", "se", "p", "lo95", "hi95", "lo90", "hi90")},
           "pct": float(100 * np.expm1(m["beta"])), "seconds": time.time() - t0}
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump(res, open(OUT / "v1_drop_audited.json", "w"), indent=1, default=float)
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
