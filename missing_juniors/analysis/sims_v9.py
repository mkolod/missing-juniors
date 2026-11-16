"""Paper 4 v9 check V9-C2 (docs/decisions.md 2026-11-16, fixed before running): the frozen
inference procedures on FRESH seeds (seed 20261116; the selection runs used 4800), and stress
designs for employment and pay. Frozen generators and estimators are called unchanged; the stress
designs change only the unabsorbed shocks, the sampling fraction or add a linear pre-trend.

  cd ~/ai-labor-wt-p4v2 && PYTHONPATH=src taskset -c 8 python <this file> run CELL [--chunk i --of n]
  ... summarize
Cells: see CELLS. Outputs in exploratory_v9/sims/.
"""
from __future__ import annotations

import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ[_k] = "1"

import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from ailabor.analysis import p4_dryrun as dr
from ailabor.analysis import p4_estimators as est
from ailabor.analysis import p4_realdry as rd
from ailabor.analysis import p4_sim as sim

OUT = Path(__file__).resolve().parent / "exploratory_v9" / "sims"
SEED = 20261116
B = dr.B_WILD
# name: (part, beta in units of Delta, reps, stress options)
CELLS = {
    "emp_fresh_null": ("h2", 0.0, 1000, {}),
    "emp_fresh_plus": ("h2", 1.0, 1000, {}),
    "emp_ar06_null": ("h2", 0.0, 500, {"rho": 0.6}),
    "emp_major_null": ("h2", 0.0, 500, {"major_sd": 0.04}),
    "emp_sparse_null": ("h2", 0.0, 500, {"frac_mult": 0.25}),
    "emp_trend01_null": ("h2", 0.0, 500, {"trend": 0.0045}),
    "emp_trend02_null": ("h2", 0.0, 500, {"trend": 0.009}),
    "pay_fresh_null": ("h3", 0.0, 1000, {}),
    "pay_fresh_plus": ("h3", 1.0, 1000, {}),
    "pay_ar06_null": ("h3", 0.0, 500, {"rho": 0.6}),
    "hire_fresh_null_phi3": ("h1", 0.0, 200, {"phi": 3.0}),
}
CELL_IX = {k: i for i, k in enumerate(CELLS)}


def ar1(rng, n_units: int, ny: int, sd: float, rho: float) -> np.ndarray:
    """Stationary AR(1) over the ny sampled years (index order), marginal sd `sd`; n_units x ny."""
    e = rng.normal(0, sd, (n_units, ny))
    u = np.empty_like(e)
    u[:, 0] = e[:, 0]
    s = np.sqrt(1 - rho * rho)
    for t in range(1, ny):
        u[:, t] = rho * u[:, t - 1] + s * e[:, t]
    return u


def acs_N_stress(lay, beta: float, rng, rho: float = 0.0, major_sd: float = 0.0,
                 frac_mult: float = 1.0, trend: float = 0.0) -> np.ndarray:
    """p4_sim.acs_outcome (persons=False, no replicates) with one change at a time: the
    occupation x band x year shock AR(1) (rho), an added major-group x band x year shock
    (major_sd), a smaller sampling fraction (frac_mult; weights 1/f follow it), or a linear
    junior x exposure trend (trend per year from 2019, through the post years)."""
    p = sim.ACS
    c = lay.cells
    o, a, y = c.occ.to_numpy(), c.age.to_numpy(), c.year.to_numpy()
    ny = len(lay.years)
    yix = np.searchsorted(np.array(lay.years), y)
    if rho:
        u = ar1(rng, len(lay.occ) * 2, ny, p["u_oay_sd"], rho)[o * 2 + (1 - a), yix]
    else:
        u = rng.normal(0, p["u_oay_sd"], len(c))
    log_n = lay.base_log_N + beta * c.x.to_numpy() + u
    if major_sd:
        mg = lay.occ.major.to_numpy()
        sh = rng.normal(0, major_sd, (mg.max() + 1, 2, ny))
        log_n = log_n + sh[mg[o], a, yix]
    if trend:
        log_n = log_n + trend * c.e.to_numpy() * a * (y - sim.ACS_REF)
    f = p["sample_frac"] * frac_mult
    n = rng.poisson(f * np.exp(log_n))
    cell_of = np.repeat(np.arange(len(c)), n)
    sw = p["weight_sd"]
    w = np.exp(rng.normal(-sw ** 2 / 2, sw, int(n.sum()))) / f
    return np.bincount(cell_of, weights=w, minlength=len(c))


def record(d, ycol, fe, cl, wrng) -> dict:
    m = est.ppml(d, ycol, ["x"], fe, cl)
    r = est.ppml_wild_record(d, ycol, "x", fe, cl, m["beta"], m["se"], B, wrng)
    return {"beta": m["beta"], "se_cr1": m["se"], "p_cr1": m["p"],
            **{f"cr1_{k}": m[k] for k in ("lo90", "hi90", "lo95", "hi95")},
            "p_wild": r["p"], **{k: r[k] for k in ("lo90", "hi90", "lo95", "hi95")},
            "edge": int(sum(bool(v) for v in r["edge"].values())), "n_fits": r["n_fits"]}


def pretest(d, fe, wrng) -> dict:
    dd = d.copy()
    cols = est.event_columns(dd, "year", sim.ACS_REF, exposure="e")
    pre = [k for k in cols if int(k[3:]) < sim.ACS_REF]
    post = [k for k in cols if k not in pre]
    pos, mu0 = est.ppml_restricted(dd, "N", fe, x=post)
    codes = [dd[f].to_numpy()[pos] for f in fe]
    xt = est.partial_out_on(dd[pre].to_numpy()[pos], dd[post].to_numpy()[pos], codes, mu0)
    bt = est.score_wild_wald(xt, dd.N.to_numpy()[pos] - mu0, dd.occ.to_numpy()[pos], B, wrng)
    return {"pretest_p": bt["p_boot"]}


def run(cell: str, chunk: int, of: int) -> None:
    if dr.mem_available_gb() < dr.MIN_MEM_GB:
        raise SystemExit("MemAvailable below 40 GB")
    dr.start_mem_watchdog()
    dr.single_thread()
    part, mult, reps, opt = CELLS[cell]
    beta = mult * dr.DELTA[part]
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{cell}_{chunk}of{of}.parquet"
    if part == "h2":
        S = rd.RealACS(seed=SEED)
    elif part == "h3":
        S = rd.RealACS(seed=SEED, h3=True)
    else:
        S = rd.RealH1(seed=SEED)
    ci = CELL_IX[cell]
    rows, t0 = [], time.time()
    for i in range(reps):
        if i % of != chunk:
            continue
        rng = np.random.default_rng([SEED, ci, i])
        wrng = np.random.default_rng([SEED, 99, ci, i])
        t1 = time.time()
        if part == "h2":
            if opt:
                N = acs_N_stress(S.lay, beta, rng, **opt)
            else:
                N = sim.acs_outcome(S.lay, beta, 0.0, rng, replicates=0, persons=False).N
            d = S.lay.cells.assign(N=N)
            r = record(d, "N", dr.H2_FE, "occ", wrng)
            if "trend" in opt:
                r.update(pretest(d, dr.H2_FE, np.random.default_rng([SEED, 98, ci, i])))
        elif part == "h3":
            if opt.get("rho"):
                pp = S.pers
                ny = len(S.lay.years)
                cells = S.lay.cells
                v = ar1(rng, len(S.lay.occ) * 2, ny, sim.ACS["wage_v_sd"], opt["rho"])
                yix = np.searchsorted(np.array(S.lay.years), cells.year.to_numpy())
                vc = v[cells.occ.to_numpy() * 2 + (1 - cells.age.to_numpy()), yix]
                y = (pp.mu.to_numpy() + beta * pp.x.to_numpy() + vc[pp.cell.to_numpy()]
                     + rng.normal(0, sim.ACS["wage_eps_sd"], len(pp)))
            else:
                y = sim.h3_outcome(S.pers, len(S.lay.cells), beta, rng)
            t = S.h3.tidy(S.h3.fit(y))
            r = {"beta": t["beta"], "se_cr3": t["se"], "p_wild": t["p"],
                 **{k: t[k] for k in ("lo90", "hi90", "lo95", "hi95")}}
        else:
            y = sim.panel_outcome(S.lay, beta, rng, phi=opt.get("phi", 1.0))
            d = S.lay.cells.assign(y=y)
            r = record(d, "y", dr.H1_FE, "unit", wrng)
        rows.append({"rep": i, "true": beta, **r, "sec": time.time() - t1})
        if len(rows) % 10 == 0:
            pd.DataFrame(rows).to_parquet(path)
            print(f"{cell} {chunk}/{of}: {len(rows)} reps {time.time() - t0:.0f}s "
                  f"mem {dr.mem_available_gb():.0f}GB", flush=True)
    pd.DataFrame(rows).to_parquet(path)


def wilson(k: float, n: int, z: float = 1.96) -> list[float]:
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [float(c - h), float(c + h)]


def summarize() -> dict:
    out = {"seed": SEED, "cells": {}}
    for cell, (part, mult, reps, opt) in CELLS.items():
        fl = sorted(OUT.glob(f"{cell}_*of*.parquet"))
        if not fl:
            continue
        d = pd.concat([pd.read_parquet(f) for f in fl]).sort_values("rep")
        R = len(d)
        b = float(d.true.iloc[0])
        targets = {"beta": b}
        if "trend" in opt:
            targets["trend_shifted"] = b + 6.5 * opt["trend"]
        cell_out = {"part": part, "R": R, "planned_R": reps, "true": b, "options": opt,
                    "mean_beta": float(d.beta.mean()), "bias": float(d.beta.mean() - b),
                    "bias_mcse": float(d.beta.std(ddof=1) / np.sqrt(R)), "sd_beta": float(d.beta.std(ddof=1)),
                    "sec_per_rep": float(d.sec.mean())}
        rej = int((d.p_wild < 0.05).sum())
        cell_out["reject5"] = rej / R
        cell_out["reject5_mc95"] = wilson(rej, R)
        for tn, tv in targets.items():
            for lv in ("95", "90"):
                k = int(((d[f"lo{lv}"] <= tv) & (tv <= d[f"hi{lv}"])).sum())
                cell_out[f"cover{lv}_{tn}"] = k / R
                cell_out[f"cover{lv}_{tn}_mc95"] = wilson(k, R)
        if "cr1_lo95" in d:
            for lv in ("95", "90"):
                k = int(((d[f"cr1_lo{lv}"] <= b) & (b <= d[f"cr1_hi{lv}"])).sum())
                cell_out[f"cr1_cover{lv}"] = k / R
                cell_out[f"cr1_cover{lv}_mc95"] = wilson(k, R)
            kr = int((d.p_cr1 < 0.05).sum())
            cell_out["cr1_reject5"], cell_out["cr1_reject5_mc95"] = kr / R, wilson(kr, R)
            cell_out["median_width95_over_cr1"] = float(np.median((d.hi95 - d.lo95) / (d.cr1_hi95 - d.cr1_lo95)))
            cell_out["open_endpoints"] = int(d.edge.sum())
        if "pretest_p" in d:
            kp = int((d.pretest_p < 0.05).sum())
            cell_out["pretest_reject5"], cell_out["pretest_reject5_mc95"] = kp / R, wilson(kp, R)
        out["cells"][cell] = cell_out
    (OUT.parent / "c2_sims_summary.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd")
    ap.add_argument("cell", nargs="?")
    ap.add_argument("--chunk", type=int, default=0)
    ap.add_argument("--of", type=int, default=1)
    a = ap.parse_args()
    if a.cmd == "run":
        run(a.cell, a.chunk, a.of)
    else:
        print(json.dumps(summarize(), indent=1, default=float))
