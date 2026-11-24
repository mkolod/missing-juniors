"""Paper 4 v9.5 checks V95-1 to V95-3 (docs/decisions.md 2026-11-23, logged before computing).
Exploratory: no label, no test of record changes; frozen code is called unchanged.

  cd ~/ai-labor-wt-p4v2 && PYTHONPATH=src taskset -c 0 \
      /home/marek/ai-labor-program/.venv/bin/python ~/ai-labor-wt-p4v8/papers/p4_missing_juniors/analysis/exploratory_v95.py STAGE
STAGE in {v1, v2, v3}. Outputs in exploratory_v95/ next to this file.
  v1: geometry of the inverted 22-group interval (wide grid, same Webb draws as exploratory_v92.k1)
  v2: observed score concentration against the stored simulation designs (replications regenerated)
  v3: range of the composition standardization weights (exploratory_v92.k3)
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
import exploratory_v92 as X92  # noqa: E402

from ailabor.analysis import p4_analysis as A  # noqa: E402
from ailabor.analysis import p4_estimators as est  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "exploratory_v95"
PRE, POST = X6.PRE, X6.POST


def save(name: str, obj) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump(obj, open(OUT / name, "w"), indent=1, default=float)


def wilson(k: int, n: int, z: float = 1.96) -> list[float]:
    if n == 0:
        return [float("nan"), float("nan")]
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [float(c - h), float(c + h)]


# ---------------------------------------------------------------- V95-1
def v1() -> None:
    from scipy import optimize
    X9.guard()
    t0 = time.time()
    k1 = json.load(open(HERE / "exploratory_v92" / "k1_major_stable.json"))
    rec = k1["record_B99999"]
    c, ex, p = X6.setup(PRE + POST)
    cells = A.acs_cells(c, {"ex": ex}, PRE + POST, persons=p)
    del p
    mg = pd.factorize(ex.major.to_numpy())[0]
    cells["mg"] = mg[cells.occ.to_numpy()]
    m = X6.strip(A.ppml_fit(cells, ["x"], A.H2_FE, "mg", y="N"))
    print("fit", m["beta"], k1["beta"], m["se"], k1["major_cr1"]["se"], flush=True)
    assert abs(m["beta"] - k1["beta"]) < 1e-9 and abs(m["se"] - k1["major_cr1"]["se"]) < 1e-9, "fit differs from k1"
    B = rec["B"]
    G = int(cells.mg.max()) + 1
    W = est.wild_draws(G, B, A._rng(c, "v92_major_B99999", "wild"), "webb")
    xv = cells["x"].to_numpy(float)
    cl = cells["mg"].to_numpy()
    codes = [cells[f].to_numpy() for f in A.H2_FE]
    alphas = (0.05, 0.10)
    cache: dict = {}
    fails: list = []

    def stat(b0: float) -> dict:
        b0 = float(b0)
        if b0 not in cache:
            try:
                d = cells.assign(_off_wild=b0 * xv)
                pos, mu0 = est.ppml_restricted(d, "N", A.H2_FE, offset="_off_wild")
                xt = est.partial_out(xv[pos], [k[pos] for k in codes], mu0)[:, 0]
                cache[b0] = est.score_wild_crit(xt, d["N"].to_numpy(float)[pos] - mu0, cl[pos], W, alphas)
            except Exception as e:  # reported, never dropped
                fails.append({"b0": b0, "error": str(e)[:200]})
                cache[b0] = None
        return cache[b0]

    def f(b0: float, a: float) -> float:
        r = stat(b0)
        return float("nan") if r is None else abs(r["t_score"]) - r["crit"][a]

    s0 = stat(0.0)
    gate = {"p0": s0["p_wild"], "p0_stored": rec["p"], "p0_equal": s0["p_wild"] == rec["p"]}
    if not gate["p0_equal"]:
        save("v1_inversion_grid.json", {"gate": gate, "stopped": "p at 0 does not reproduce"})
        raise SystemExit(f"gate failed: {gate}")
    bh, se = m["beta"], m["se"]
    grid = set(np.round(bh + se * np.arange(-20, 20.0001, 0.25), 12).tolist())
    grid |= set(np.round(np.arange(-0.010, 0.010 + 1e-12, 0.0005), 12).tolist())
    lo_st = rec["lo95"]
    grid |= set(np.round(lo_st + np.arange(-0.010, 0.010 + 1e-12, 0.0005), 12).tolist())
    grid |= {0.0, bh}
    grid = sorted(grid)
    for i, b in enumerate(grid):
        stat(b)
        if i % 20 == 0:
            print(f"grid {i}/{len(grid)} b0={b:.5f} {time.time() - t0:.0f}s", flush=True)
    res = {"gate": gate, "beta": bh, "se_major_cr1": se, "B": B, "G": G,
           "grid": {"n": len(grid), "lo": grid[0], "hi": grid[-1], "k_se": [-20, 20]}, "levels": {}}
    for a in alphas:
        tag = f"{round(100 * (1 - a)):d}"
        fv = np.array([f(b, a) for b in grid])
        acc = fv <= 0
        roots = []
        for i in range(len(grid) - 1):
            if np.isfinite(fv[i]) and np.isfinite(fv[i + 1]) and (fv[i] <= 0) != (fv[i + 1] <= 0):
                r = optimize.brentq(lambda b: f(b, a), grid[i], grid[i + 1], xtol=1e-5)
                roots.append({"root": float(r), "from": "accepted" if fv[i] <= 0 else "rejected"})
        # accepted regions: contiguous runs of accepted grid points, ends refined by the roots
        regions, i = [], 0
        while i < len(grid):
            if acc[i]:
                j = i
                while j + 1 < len(grid) and acc[j + 1]:
                    j += 1
                lo = next((r["root"] for r in roots if grid[i - 1] <= r["root"] <= grid[i]), None) if i > 0 else None
                hi = next((r["root"] for r in roots if grid[j] <= r["root"] <= grid[j + 1]), None) if j < len(grid) - 1 else None
                regions.append({"lo": lo, "hi": hi, "open_lo": i == 0, "open_hi": j == len(grid) - 1,
                                "contains_beta": bool(grid[i] <= bh <= grid[j]), "n_grid": int(j - i + 1)})
                i = j + 1
            else:
                i += 1
        main = [r for r in regions if r["contains_beta"]]
        st_lo, st_hi = rec[f"lo{tag}"], rec[f"hi{tag}"]
        match = (len(regions) == 1 and len(main) == 1 and main[0]["lo"] is not None and main[0]["hi"] is not None
                 and abs(main[0]["lo"] - st_lo) < 1e-4 and abs(main[0]["hi"] - st_hi) < 1e-4)
        res["levels"][tag] = {"regions": regions, "n_regions": len(regions), "roots": roots,
                              "stored": [st_lo, st_hi], "single_interval_matches_stored": bool(match),
                              "search_limit_hit": bool(acc[0] or acc[-1]),
                              "min_f_outside_main": float(np.nanmin(np.where(
                                  np.array([not (main and main[0]["lo"] is not None and main[0]["hi"] is not None
                                                 and main[0]["lo"] <= b <= main[0]["hi"]) for b in grid]), fv, np.inf)))}
    res["n_fits"] = len(cache)
    res["failed_fits"] = fails
    res["seconds"] = time.time() - t0
    res["curve"] = [{"b0": b, "t": cache[b]["t_score"], "c95": cache[b]["crit"][0.05], "c90": cache[b]["crit"][0.10]}
                    for b in sorted(cache) if cache[b] is not None]
    save("v1_inversion_grid.json", res)
    print(json.dumps({k: v for k, v in res.items() if k != "curve"}, indent=1, default=float))


# ---------------------------------------------------------------- V95-2
OBS_TOP, OBS_KISH = None, None


def _scores0(cells: pd.DataFrame, N: np.ndarray, mgcol: np.ndarray) -> np.ndarray:
    from ailabor.analysis import p4_dryrun as dr
    d = cells.assign(N=N, _off_wild=0.0)
    pos, mu0 = est.ppml_restricted(d, "N", dr.H2_FE, offset="_off_wild")
    xv = d["x"].to_numpy(float)
    xt = est.partial_out(xv[pos], [d[f].to_numpy()[pos] for f in dr.H2_FE], mu0)[:, 0]
    return np.bincount(mgcol[pos], weights=xt * (N[pos] - mu0), minlength=int(mgcol.max()) + 1)


def v2() -> None:
    import sims_v9 as S9
    from ailabor.analysis import p4_dryrun as dr
    from ailabor.analysis import p4_realdry as rd
    from ailabor.analysis import p4_sim as sim
    X9.guard()
    dr.single_thread()
    t0 = time.time()
    obs = json.load(open(HERE / "exploratory_v94" / "m1_influence.json"))
    top_obs = float(obs["groups"][0]["score_sq_share"])
    kish_obs = float(obs["kish_effective_groups"])
    designs = [  # name, module seed, cell index, beta multiple of Delta, major sd, stored files, test column
        ("emp_major_null", S9.SEED, list(S9.CELLS).index("emp_major_null"), 0.0, 0.04,
         ["exploratory_v9/sims/emp_major_null_0of1.parquet"], "occ"),
        ("mg_shock_null", 20261117, 0, 0.0, 0.04,
         ["exploratory_v92/sims/mg_shock_null_0of2.parquet", "exploratory_v92/sims/mg_shock_null_1of2.parquet"], "mg"),
        ("mg_shock_minus", 20261117, 1, -1.0, 0.04,
         ["exploratory_v92/sims/mg_shock_minus_0of2.parquet", "exploratory_v92/sims/mg_shock_minus_1of2.parquet"], "mg"),
        ("mg_noshock_null", 20261117, 2, 0.0, 0.0, ["exploratory_v92/sims/mg_noshock_null_0of1.parquet"], "mg"),
    ]
    out = {"observed": {"top_share": top_obs, "top_group": obs["groups"][0]["title"], "kish": kish_obs},
           "designs": {}}
    rows_all = []
    for name, seed, ci, mult, msd, files, test in designs:
        st = pd.concat([pd.read_parquet(HERE / f) for f in files]).sort_values("rep").reset_index(drop=True)
        beta = mult * dr.DELTA["h2"]
        S = rd.RealACS(seed=seed)
        lay = S.lay
        mgcol = lay.occ.major.to_numpy()[lay.cells.occ.to_numpy()]
        gate = []
        for n_done, i in enumerate(st.rep.astype(int)):
            rng = np.random.default_rng([seed, ci, i])
            N = S9.acs_N_stress(lay, beta, rng, major_sd=msd) if msd else \
                sim.acs_outcome(lay, beta, 0.0, rng, replicates=0, persons=False).N
            if n_done < 10:
                b = est.ppml(lay.cells.assign(N=N), "N", ["x"], dr.H2_FE, "occ")["beta"]
                sb = float(st.loc[st.rep == i, "beta"].iloc[0])
                gate.append({"rep": int(i), "beta": float(b), "stored": sb, "ok": abs(b - sb) < 1e-8})
                if not gate[-1]["ok"]:
                    save("v2_influence_sims.json", {"stopped": f"{name}: replication {i} does not reproduce", "gate": gate})
                    raise SystemExit(f"gate failed {name} rep {i}: {b} vs {sb}")
            Sg = _scores0(lay.cells, N, mgcol)
            s2 = Sg * Sg
            r = st.loc[st.rep == i].iloc[0]
            row = {"design": name, "rep": int(i), "top_share": float(s2.max() / s2.sum()),
                   "top_group": int(np.argmax(s2)), "kish": float(s2.sum() ** 2 / np.sum(s2 * s2)),
                   "p_wild": float(r.p_wild), "lo95": float(r.lo95), "hi95": float(r.hi95), "true": float(r.true),
                   "failed": int(r.get("failed", 0) or 0)}
            rows_all.append(row)
            if n_done % 50 == 0:
                print(f"{name} {n_done}/{len(st)} {time.time() - t0:.0f}s", flush=True)
        d = pd.DataFrame([r for r in rows_all if r["design"] == name])
        R = len(d)
        ok = d.failed == 0
        q = [0.05, 0.25, 0.5, 0.75, 0.95]
        k_top = int((d.top_share >= top_obs).sum())
        k_kish = int((d.kish <= kish_obs).sum())
        res = {"R": R, "test_clusters": test, "true": beta, "major_sd": msd, "gate": gate,
               "top_share_q": dict(zip(map(str, q), np.quantile(d.top_share, q).tolist())),
               "kish_q": dict(zip(map(str, q), np.quantile(d.kish, q).tolist())),
               "frac_top_ge_obs": k_top / R, "frac_top_ge_obs_mc95": wilson(k_top, R),
               "frac_kish_le_obs": k_kish / R, "frac_kish_le_obs_mc95": wilson(k_kish, R)}
        for lab, sel in (("top_ge_obs", d.top_share >= top_obs), ("kish_le_obs", d.kish <= kish_obs)):
            n = int(sel.sum())
            if beta == 0.0:
                k = int(((d.p_wild < 0.05) & ok & sel).sum())
                res[f"cond_{lab}"] = {"n": n, "reject5": (k / n) if n else None, "reject5_mc95": wilson(k, n)}
            else:
                k = int(((d.lo95 <= beta) & (beta <= d.hi95) & ok & sel).sum())
                res[f"cond_{lab}"] = {"n": n, "cover95": (k / n) if n else None, "cover95_mc95": wilson(k, n)}
        out["designs"][name] = res
        print(name, json.dumps({k: v for k, v in res.items() if k != "gate"}, default=float), flush=True)
    m = out["designs"]["mg_shock_null"]
    out["unusual"] = bool(top_obs > m["top_share_q"]["0.95"] or kish_obs < m["kish_q"]["0.05"])
    out["seconds"] = time.time() - t0
    save("v2_influence_sims.json", out)
    pd.DataFrame(rows_all).to_csv(OUT / "v2_influence_sims.csv", index=False)
    print(json.dumps({k: v for k, v in out.items() if k != "designs"}, default=float))


# ---------------------------------------------------------------- V95-3
def v3() -> None:
    X9.guard()
    t0 = time.time()
    c = X6.cfg()
    from ailabor.analysis import p4_load as L
    ex = L.exposure_occ(c)
    occ_ix = pd.Series(np.arange(len(ex)), index=ex.occ2010.to_numpy())
    fy = PRE + POST
    q = pd.concat([X92.persons_x(c, y, occ_ix)[0] for y in fy], ignore_index=True)
    b = c["bands"]["acs"]
    # the standardization of exploratory_v92.k3, unchanged
    band = np.where(q.AGEP.between(*b["junior"]), "J", np.where(q.AGEP.between(*b["senior"]), "S", ""))
    s = q.assign(band=band)
    s = s[s.band != ""].copy()
    s["k"] = s.AGEP.astype(str) + "_" + s.ba.astype(str) + "_" + s.native.astype(str)
    tot_y = s.groupby(["band", "year"]).PWGTP.transform("sum")
    pi_y = s.groupby(["band", "year", "k"]).PWGTP.transform("sum") / tot_y
    pre = s[s.year.isin(PRE)]
    pi_pre = (pre.groupby(["band", "k"]).PWGTP.sum() / pre.groupby("band").PWGTP.sum()).rename("pi_pre")
    s = s.join(pi_pre, on=["band", "k"])
    s["pi_pre"] = s.pi_pre.fillna(0.0)
    s["ratio"] = s.pi_pre / pi_y
    w0 = s.PWGTP.copy()
    s["PWGTP"] = s.PWGTP * s.ratio
    beta = X92.pooled(c, ex, s)["beta"]
    stored = json.load(open(HERE / "exploratory_v92" / "k3_composition.json"))["standardized"]["pooled"]["beta"]
    gate = {"beta": beta, "stored": stored, "ok": abs(beta - stored) < 1e-10}
    if not gate["ok"]:
        save("v3_std_weights.json", {"gate": gate, "stopped": "standardized beta does not reproduce"})
        raise SystemExit(f"gate failed {gate}")
    s["w0"] = w0
    cellr = s.groupby(["band", "year", "k"]).ratio.first().reset_index()
    rows = []
    for (bd, y), g in cellr.groupby(["band", "year"]):
        r = g.ratio.to_numpy()
        ps = s[(s.band == bd) & (s.year == y)]
        rows.append({"band": bd, "year": int(y), "n_cells": int(len(r)), "min": float(r.min()),
                     "p05": float(np.quantile(r, .05)), "p50": float(np.median(r)), "p95": float(np.quantile(r, .95)),
                     "max": float(r.max()),
                     "wshare_below_0_5": float(ps.w0[ps.ratio < 0.5].sum() / ps.w0.sum()),
                     "wshare_above_2": float(ps.w0[ps.ratio > 2].sum() / ps.w0.sum())})
    out = {"gate": gate, "by_band_year": rows,
           "overall": {bd: {"min": float(cellr.ratio[cellr.band == bd].min()), "max": float(cellr.ratio[cellr.band == bd].max())}
                       for bd in ("J", "S")},
           "n_k": int(s.k.nunique()), "seconds": time.time() - t0}
    save("v3_std_weights.json", out)
    pd.DataFrame(rows).to_csv(OUT / "v3_std_weights.csv", index=False)
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    {"v1": v1, "v2": v2, "v3": v3}[sys.argv[1]]()
