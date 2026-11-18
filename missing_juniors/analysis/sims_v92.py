"""Paper 4 v9.2 check V92-2 (docs/decisions.md 2026-11-17, fixed before running): the major-group
(22-cluster) procedures under the shared-shock design, the no-shock design, and the occupation test
of record at beta = -Delta on fresh seeds. Frozen generators and estimators are called unchanged; the
shared-shock outcome is V9-C2's `sims_v9.acs_N_stress`.

  cd ~/ai-labor-wt-p4v2 && PYTHONPATH=src nice -n 10 taskset -c 0 python <this file> run CELL [--chunk i --of n]
  ... summarize
Outputs in exploratory_v92/sims/.
"""
from __future__ import annotations

import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ[_k] = "1"

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sims_v9 as S9  # noqa: E402

from ailabor.analysis import p4_dryrun as dr  # noqa: E402
from ailabor.analysis import p4_estimators as est  # noqa: E402
from ailabor.analysis import p4_realdry as rd  # noqa: E402
from ailabor.analysis import p4_sim as sim  # noqa: E402

OUT = Path(__file__).resolve().parent / "exploratory_v92" / "sims"
SEED = 20261117
B = dr.B_WILD
B_DEC = 999
# name: (beta in units of Delta, reps, major-group shock sd, procedures)
CELLS = {
    "mg_shock_null": (0.0, 500, 0.04, "major"),
    "mg_shock_minus": (-1.0, 500, 0.04, "major"),
    "mg_noshock_null": (0.0, 500, 0.0, "major"),
    "occ_fresh_minus": (-1.0, 500, 0.0, "occ"),
}
CELL_IX = {k: i for i, k in enumerate(CELLS)}


def decomp_stats(lay, N: np.ndarray):
    """Per-occupation log growth of each band (mean annual counts, pre vs post) and the common
    weights; occupations with a zero mean in some band and period are dropped (as V5)."""
    c = lay.cells
    o, a, y = c.occ.to_numpy(), c.age.to_numpy(), c.year.to_numpy()
    n_occ = len(lay.occ)
    pre = np.isin(y, sim.ACS_PRE)
    out = {}
    for nm, mk in (("pre", pre), ("post", ~pre)):
        ny = len(np.unique(y[mk]))
        out[nm] = np.zeros((n_occ, 2))
        np.add.at(out[nm], (o[mk], a[mk]), N[mk] / ny)     # column 1 = junior, 0 = mid-career
    keep = np.flatnonzero((out["pre"] > 0).all(1) & (out["post"] > 0).all(1))
    g = np.log(out["post"][keep]) - np.log(out["pre"][keep])
    w = out["pre"][keep].sum(1)
    return keep, g[:, 1], g[:, 0], w


def slopes_from_sums(sw, sx, sy, sxx, sxy):
    xm, ym = sx / sw, sy / sw
    return (sxy - sw * xm * ym) / (sxx - sw * xm * xm)


def decomp_major(lay, N: np.ndarray, rng, target_N: np.ndarray) -> dict:
    keep, gJ, gS, w = decomp_stats(lay, N)
    e = lay.occ.e.to_numpy()[keep]
    mg = lay.occ.major.to_numpy()[keep]
    G = int(lay.occ.major.max()) + 1
    def grp(v):
        return np.bincount(mg, weights=v, minlength=G)
    base = {k: grp(v) for k, v in (("w", w), ("x", w * e), ("xx", w * e * e),
                                   ("yJ", w * gJ), ("yS", w * gS), ("xyJ", w * e * gJ),
                                   ("xyS", w * e * gS))}
    present = np.flatnonzero(np.bincount(mg, minlength=G) > 0)
    M = len(present)
    cnt = np.zeros((B_DEC, G))
    for b in range(B_DEC):
        cnt[b] += np.bincount(present[rng.integers(0, M, M)], minlength=G)
    s = {k: cnt @ v for k, v in base.items()}
    bJ = slopes_from_sums(s["w"], s["x"], s["yJ"], s["xx"], s["xyJ"])
    bS = slopes_from_sums(s["w"], s["x"], s["yS"], s["xx"], s["xyS"])
    pt = {"bJ": float(slopes_from_sums(*(base[k].sum() for k in ("w", "x", "yJ", "xx", "xyJ")))),
          "bS": float(slopes_from_sums(*(base[k].sum() for k in ("w", "x", "yS", "xx", "xyS"))))}
    # target: the same decomposition on the expected counts, same occupations
    kt, tJ, tS, tw = decomp_stats(lay, target_N)
    sel = np.searchsorted(kt, keep)
    te = lay.occ.e.to_numpy()[keep]
    tgt = {"bJ": float(S9_wls(tJ[sel], te, tw[sel])), "bS": float(S9_wls(tS[sel], te, tw[sel]))}
    out = {"n_keep": int(len(keep))}
    draws = {"bJ": bJ, "bS": bS, "rel": bJ - bS, "maj": bJ + bS}
    point = {"bJ": pt["bJ"], "bS": pt["bS"], "rel": pt["bJ"] - pt["bS"], "maj": pt["bJ"] + pt["bS"]}
    target = {"bJ": tgt["bJ"], "bS": tgt["bS"], "rel": tgt["bJ"] - tgt["bS"], "maj": tgt["bJ"] + tgt["bS"]}
    for k, v in draws.items():
        ok = np.isfinite(v)
        out[f"dec_{k}"] = point[k]
        out[f"dec_{k}_target"] = target[k]
        for lv, (a, b) in (("95", (.025, .975)), ("90", (.05, .95))):
            lo, hi = np.quantile(v[ok], [a, b])
            out[f"dec_{k}_lo{lv}"], out[f"dec_{k}_hi{lv}"] = float(lo), float(hi)
    out["dec_rel_draws_nonneg"] = float(np.mean(draws["rel"] >= 0))
    return out


def S9_wls(y, x, w):
    xm, ym = np.average(x, weights=w), np.average(y, weights=w)
    return float(np.sum(w * (x - xm) * (y - ym)) / np.sum(w * (x - xm) ** 2))


def record(d, cl, wrng) -> dict:
    m = est.ppml(d, "N", ["x"], dr.H2_FE, cl)
    r = est.ppml_wild_record(d, "N", "x", dr.H2_FE, cl, m["beta"], m["se"], B, wrng)
    return {"beta": m["beta"], "se_cr1": m["se"], "p_cr1": m["p"],
            **{f"cr1_{k}": m[k] for k in ("lo90", "hi90", "lo95", "hi95")},
            "p_wild": r["p"], **{k: r[k] for k in ("lo90", "hi90", "lo95", "hi95")},
            "edge": int(sum(bool(v) for v in r["edge"].values())), "n_fits": r["n_fits"]}


def run(cell: str, chunk: int, of: int) -> None:
    if dr.mem_available_gb() < dr.MIN_MEM_GB:
        raise SystemExit("MemAvailable below 40 GB")
    dr.start_mem_watchdog()
    dr.single_thread()
    mult, reps, msd, proc = CELLS[cell]
    beta = mult * dr.DELTA["h2"]
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{cell}_{chunk}of{of}.parquet"
    Sx = rd.RealACS(seed=SEED)
    lay = Sx.lay
    lay.cells["mg"] = lay.occ.major.to_numpy()[lay.cells.occ.to_numpy()]
    target_N = np.exp(lay.base_log_N + beta * lay.cells.x.to_numpy())
    ci = CELL_IX[cell]
    rows, t0 = [], time.time()
    for i in range(reps):
        if i % of != chunk:
            continue
        rng = np.random.default_rng([SEED, ci, i])
        wrng = np.random.default_rng([SEED, 99, ci, i])
        drng = np.random.default_rng([SEED, 97, ci, i])
        t1 = time.time()
        N = S9.acs_N_stress(lay, beta, rng, major_sd=msd) if msd else \
            sim.acs_outcome(lay, beta, 0.0, rng, replicates=0, persons=False).N
        d = lay.cells.assign(N=N)
        r = {"rep": i, "true": beta, "failed": 0, "error": ""}
        try:
            r.update(record(d, "mg" if proc == "major" else "occ", wrng))
        except Exception as ex:   # counted, kept in the denominator
            r.update({"failed": 1, "error": str(ex)[:200]})
        if proc == "major":
            try:
                r.update(decomp_major(lay, N, drng, target_N))
            except Exception as ex:
                r.update({"dec_failed": 1, "error": (r["error"] + " | dec: " + str(ex))[:300]})
        r["sec"] = time.time() - t1
        rows.append(r)
        if len(rows) % 10 == 0:
            pd.DataFrame(rows).to_parquet(path)
            print(f"{cell} {chunk}/{of}: {len(rows)} reps {time.time() - t0:.0f}s "
                  f"mem {dr.mem_available_gb():.0f}GB", flush=True)
    pd.DataFrame(rows).to_parquet(path)


def summarize() -> dict:
    W = S9.wilson
    out = {"seed": SEED, "cells": {}}
    for cell, (mult, reps, msd, proc) in CELLS.items():
        fl = sorted(OUT.glob(f"{cell}_*of*.parquet"))
        if not fl:
            continue
        d = pd.concat([pd.read_parquet(f) for f in fl]).sort_values("rep")
        R = len(d)
        b = float(d.true.iloc[0])
        ok = d.failed == 0 if "failed" in d else pd.Series(True, index=d.index)
        co = {"procedure": proc, "major_sd": msd, "R": R, "planned_R": reps, "true": b,
              "failed": int((~ok).sum()), "open_endpoints": int(d.get("edge", pd.Series(0)).fillna(0).sum()),
              "mean_beta": float(d.beta[ok].mean()), "bias": float(d.beta[ok].mean() - b),
              "sd_beta": float(d.beta[ok].std(ddof=1)), "sec_per_rep": float(d.sec.mean())}
        # failed replications: non-rejecting, non-covering (in the denominator)
        rej = int(((d.p_wild < 0.05) & ok).sum())
        co["reject5"], co["reject5_mc95"] = rej / R, W(rej, R)
        kr = int(((d.p_cr1 < 0.05) & ok).sum())
        co["cr1_reject5"], co["cr1_reject5_mc95"] = kr / R, W(kr, R)
        for lv in ("95", "90"):
            k = int(((d[f"lo{lv}"] <= b) & (b <= d[f"hi{lv}"]) & ok).sum())
            co[f"cover{lv}"], co[f"cover{lv}_mc95"] = k / R, W(k, R)
            k = int(((d[f"cr1_lo{lv}"] <= b) & (b <= d[f"cr1_hi{lv}"]) & ok).sum())
            co[f"cr1_cover{lv}"], co[f"cr1_cover{lv}_mc95"] = k / R, W(k, R)
        if proc == "major" and "dec_rel" in d:
            okd = d.dec_rel.notna()
            co["dec_failed"] = int((~okd).sum())
            for k in ("bJ", "bS", "rel", "maj"):
                t = d[f"dec_{k}_target"]
                for lv in ("95", "90"):
                    kk = int(((d[f"dec_{k}_lo{lv}"] <= t) & (t <= d[f"dec_{k}_hi{lv}"]) & okd).sum())
                    co[f"dec_{k}_cover{lv}"], co[f"dec_{k}_cover{lv}_mc95"] = kk / R, W(kk, R)
                co[f"dec_{k}_bias"] = float((d[f"dec_{k}"] - t)[okd].mean())
                co[f"dec_{k}_target_mean"] = float(t[okd].mean())
            co["dec_rel_draws_nonneg_mean"] = float(d.dec_rel_draws_nonneg[okd].mean())
        out["cells"][cell] = co
    (OUT.parent / "v92_sims_summary.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd")
    ap.add_argument("cell", nargs="?")
    ap.add_argument("--chunk", type=int, default=0)
    ap.add_argument("--of", type=int, default=1)
    ap.add_argument("--reps", type=int, default=None)
    a = ap.parse_args()
    if a.cmd == "run":
        if a.reps:
            mult, _, msd, proc = CELLS[a.cell]
            CELLS[a.cell] = (mult, a.reps, msd, proc)
        run(a.cell, a.chunk, a.of)
    else:
        print(json.dumps(summarize(), indent=1, default=float))
