"""Paper 4 dry run: re-checks for the author's decisions of 2026-11-01 on PR #124 (simulated data
only; design and pass criteria fixed in papers/p4_missing_juniors/analysis/dryrun/design.md
section 8 before any re-check was run).

Every re-check reuses the first dry run's simulated draws. Where the first run's files hold what is
needed (the event-study coefficients and covariances of check 3) they are read; otherwise the
replication stream of the first run is REPLAYED: the same `default_rng` key as `p4_dryrun.mc`, the
same calls in the same order (outcome draw, then the randomisation draws), so replication r gets
the identical outcome. Each replayed job checks that it reproduces a stored number of the first run
(`verify_*` columns). New random numbers (score-bootstrap weights, matched placebo groups) come
from separate streams keyed by replication, so they never shift the replayed stream.

Commands (python -m ailabor.analysis.p4_fix ...), all behind p4_dryrun's compute guard:
  rm      --file F --mode zero|step [--mbar 1] [--grid wide] [--chunk i --of n]
          item 1: Rambachan-Roth variant (a) "zero" or (b) "step" on a stored event-study file
  h1es    --pretrend L [--chunk i --of n]
          item 2: bootstrap-calibrated pre-trend test on the replayed H1 event-study draws
  s1acs   --scenario S                 item 4: matched-pool S1 on the replayed ACS S1 draws
  s1qwi   --phi F [--chunk i --of n]   item 4: matched-pool S1 on the replayed H1 null draws (QWI)
  s1h3    [--chunk i --of n]           item 4: matched-pool S1 on the replayed H3 null draws (pay)
  rate    --scenario S --seed K --stream replay|indep [--reps R] [--chunk i --of n]
          item 3: check 4 with the fix candidates (F1 bias-corrected bootstrap, F2 regression-
          calibrated step 1), same bootstrap resamples for every candidate
  summarize                            fix_summary.json
"""
from __future__ import annotations

import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS",
           "VECLIB_MAXIMUM_THREADS"):
    os.environ[_k] = "1"

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from ailabor.analysis import p4_dryrun as dr
from ailabor.analysis import p4_estimators as est
from ailabor.analysis import p4_sim as sim

FIX = Path(os.environ.get("P4_FIX_OUT", dr.ROOT / "data" / "interim" / "p4" / "fix20261101"))
TAG = 20261101                       # suffix of every new random stream
M_MATCH = 20                         # S1 matched pool: nearest units per group member (design 8)
B_RATE = 199


def _key(part: str, scenario: str, seed: int, phi: float = 1.0, pretrend: float = 0.0) -> list:
    """The first run's stream key (p4_dryrun.mc)."""
    return [seed, list(dr.SCENARIOS).index(scenario), dr.PARTS.index(part), int(phi * 10),
            round(pretrend * 1e4)]


def _chunk(reps: int, chunk: int, of: int) -> range:
    n = -(-reps // of)
    return range(chunk * n, min(reps, (chunk + 1) * n))


def _save(rows: list[dict], name: str) -> Path:
    FIX.mkdir(parents=True, exist_ok=True)
    p = FIX / name
    pd.DataFrame(rows).to_parquet(p)
    return p


def _ci(m: dict) -> dict:
    """S1 interval from the matched placebo statistics (round 2, item 4)."""
    lo95, hi95 = est.ri_group_interval(m["b_group"], m["placebo"], 0.05)
    lo90, hi90 = est.ri_group_interval(m["b_group"], m["placebo"], 0.10)
    return {"lo95": lo95, "hi95": hi95, "lo90": lo90, "hi90": hi90}


# ============================================================================ item 1


def rm_variant(es_file: str, mode: str, mbar: tuple = (1.0,), grid: str = "wide",
               chunk: int = 0, of: int = 1) -> Path:
    f = Path(es_file)
    es = pd.read_parquet(f).iloc[chunk::of]
    FIX.mkdir(parents=True, exist_ok=True)
    mtag = "-".join(f"{m:g}" for m in mbar)
    out = FIX / f.name.replace(".es.parquet", f".rm_{mode}_{grid}_M{mtag}_{chunk}of{of}.csv")
    est.rm_intervals(es, mbar=mbar, out_csv=out, mode=mode, grid=grid)
    return out


def rm_annual(es_file: str, mbar: tuple = (0.5, 1.0, 2.0), chunk: int = 0, of: int = 1) -> Path:
    """Round 2, item 2: variant (b) on annual averages of the stored quarterly H1 event-study
    coefficients (estimators.annualize_qwi_es), wide grid."""
    f = Path(es_file)
    es = est.annualize_qwi_es(pd.read_parquet(f).iloc[chunk::of])
    FIX.mkdir(parents=True, exist_ok=True)
    mtag = "-".join(f"{m:g}" for m in mbar)
    out = FIX / f.name.replace(".es.parquet", f".rm_annual_step_wide_M{mtag}_{chunk}of{of}.csv")
    est.rm_intervals(es, mbar=mbar, out_csv=out, mode="step", grid="wide")
    return out


def acs_pretest(part: str, pretrend: float, chunk: int = 0, of: int = 1, reps: int = 500) -> Path:
    """Round 2, item 3: bootstrap-calibrated joint pre-trend test (restricted wild score
    bootstrap, Webb, 999 draws) for the H2 (PPML) and H3 (WLS) event studies, on the replayed
    first-run draws (h2es seed 4402, h3es seed 4403)."""
    seed = {"h2es": 4402, "h3es": 4403}[part]
    S = dr.ACSSetup()
    lay = S.lay
    stored = pd.read_parquet(dr.OUT / f"mc_{part}_null_s{seed}"
                             f"{'_pt1' if pretrend else ''}.parquet").set_index("rep")
    rng = np.random.default_rng(_key(part, "null", seed, 1.0, pretrend))
    dlt = dr.DELTA["h2" if part == "h2es" else "h3"] * pretrend
    if part == "h2es":
        c0 = lay.cells.copy()
        cols = est.event_columns(c0, "year", sim.ACS_REF, exposure="e")
    else:
        p = S.pers.copy()
        cols = est.event_columns(p, "year", sim.ACS_REF, exposure="e")
        Z, names, nested, cl, w = est.h3_design(p, cols)
        npre = sum(int(c[3:]) < sim.ACS_REF for c in cols)
        model = est.NestedFEWLS(Z, names, npre, nested, cl, w, cv3=False)
        del Z
        occ = p.occ.to_numpy()
    pre = [c for c in cols if int(c[3:]) < sim.ACS_REF]
    post = [c for c in cols if c not in pre]
    rows = []
    todo = _chunk(reps, chunk, of)
    t0 = time.time()
    for i in range(reps):
        if part == "h2es":
            drw = sim.acs_outcome(lay, 0.0, 0.0, rng, pretrend2=dlt, replicates=0, persons=False)
            y = drw.N
        else:
            y = sim.h3_outcome(S.pers, len(lay.cells), 0.0, rng, pretrend3=dlt)
        rng.random((dr.B_RI, len(S.e)))                           # consumed as in h2_rep/h3_rep
        rng.random((dr.B_RI, len(lay.s1_pool)))
        if i not in todo:
            continue
        dr._mem_check([], FIX / "mem.parquet")
        brng = np.random.default_rng([seed, int(pretrend), i, TAG, 3])
        r = {"rep": i, "wald_pre_p": float(stored.loc[i, "wald_pre_p"])}
        if part == "h2es":
            d = c0.assign(N=y)
            if i == todo[0]:                  # reproduction check (first-run one-step estimate)
                pos0, mu00 = est.ppml_restricted(d, "N", dr.H2_FE)
                ck = [c[pos0] for c in S.codes]
                s_, h_ = est.onestep_units(y[pos0], mu00, S.D[pos0], S.unit[pos0],
                                           [ck[0], ck[2]], G=len(S.e))
                r["verify_b_onestep"] = float(S.e @ s_ / (S.e * S.e @ h_)) - float(
                    stored.loc[i, "b_onestep"])
            pos, mu0 = est.ppml_restricted(d, "N", dr.H2_FE, x=post)
            codes = [c[pos] for c in S.codes]
            xt = est.partial_out_on(c0[pre].to_numpy()[pos], c0[post].to_numpy()[pos], codes, mu0)
            bt = est.score_wild_wald(xt, y[pos] - mu0, S.unit[pos], dr.B_WILD, brng)
        else:
            if i == todo[0]:                  # reproduction check (first-run coefficient)
                es0 = pd.read_parquet(dr.OUT / f"mc_{part}_null_s{seed}"
                                      f"{'_pt1' if pretrend else ''}.es.parquet")
                fe = model.fit(y, vcov=False)
                r["verify_b_pre0"] = float(fe["coef"][0]) - float(es0.loc[es0.rep == i, "b0"]
                                                                  .iloc[0])
            xt, rw = est.wls_pretest_scores(model, y, len(pre))
            bt = est.score_wild_wald(xt, rw, occ, dr.B_WILD, brng)
        r.update({"lm": bt["lm"], "p_boot": bt["p_boot"], "p_lm_chi2": bt["p_chi2"]})
        rows.append(r)
        if len(rows) % 50 == 0:
            print(f"{part} pt{pretrend:g} {len(rows)}/{len(todo)} {time.time() - t0:.0f}s",
                  flush=True)
    return _save(rows, f"{part}_boot_pt{pretrend:g}_{chunk}of{of}.parquet")


# ============================================================================ H1 replay


def _h1_replay(S: dr.H1Setup, rng, beta: float, phi: float, pretrend: float):
    """One replication of the first run's h1/h1es stream: the outcome and the two blocks of
    randomisation draws (ri_permutation, then ri_group), consumed exactly as h1_rep does."""
    y = sim.panel_outcome(S.lay, beta, rng, phi=phi, pretrend=pretrend)
    U = rng.random((dr.B_RI, len(S.lay.E_unit)))
    G = rng.random((dr.B_RI, len(S.pool)))
    return y, U, G


def _ri_from_draws(E, s, h, U):
    b0 = float(E @ s / (E * E @ h))
    Ep = E[np.argsort(U, axis=1)]
    bp = (Ep @ s) / ((Ep * Ep) @ h)
    return b0, float((1 + np.sum(np.abs(bp) >= abs(b0) - 1e-15)) / (len(U) + 1))


def _group_from_draws(s, h, group, pool, Gd):
    k = len(group)
    bG = float(s[group].sum() / h[group].sum())
    g = pool[np.argsort(Gd, axis=1)[:, :k]]
    bp = s[g].sum(axis=1) / h[g].sum(axis=1)
    return bG, float((1 + np.sum(np.abs(bp) >= abs(bG) - 1e-15)) / (len(Gd) + 1))


def h1_size(S: dr.H1Setup) -> np.ndarray:
    c = S.lay.cells
    return pd.Series(np.exp(S.lay.base_log_mu)).where(
        (c.age == 1) & (c.year == 2019)).groupby(c.unit).sum().to_numpy()


def h1es_boot(pretrend: float, chunk: int = 0, of: int = 1, reps: int = 200,
              seed: int = 4401) -> Path:
    """Item 2: the restricted wild score bootstrap test of the 16 pre coefficients (QWI event
    study) on the first run's h1es draws (seed 4401, phi 1)."""
    S = dr.H1Setup()
    stored = pd.read_parquet(dr.OUT / f"mc_h1es_null_s{seed}_phi1"
                             f"{'_pt1' if pretrend else ''}.parquet").set_index("rep")
    rng = np.random.default_rng(_key("h1es", "null", seed, 1.0, pretrend))
    c0 = S.lay.cells.copy()
    cols = est.event_columns(c0, "t", sim.QWI_REFS, exposure="E")
    pre = [c for c in cols if int(c[3:]) < sim.QWI_REFS[0]]
    post = [c for c in cols if c not in pre]
    Xpre, Xpost = c0[pre].to_numpy(), c0[post].to_numpy()
    rows = []
    todo = _chunk(reps, chunk, of)
    t0 = time.time()
    for i in range(reps):
        y, U, _Gd = _h1_replay(S, rng, 0.0, 1.0, pretrend * dr.DELTA["h1"])
        if i not in todo:
            continue
        dr._mem_check([], FIX / "mem.parquet")
        d = c0.assign(y=y)
        r = {"rep": i}
        if i == todo[0]:          # reproduction check against the stored first run
            pos0, mu00 = est.ppml_restricted(d, "y", dr.H1_FE)
            ck = [c[pos0] for c in S.codes]
            s, h = est.onestep_units(y[pos0], mu00, S.D[pos0], S.unit[pos0], [ck[0], ck[2]],
                                     G=len(S.lay.E_unit))
            b0, p_ri = _ri_from_draws(S.lay.E_unit, s, h, U)
            r["verify_b_onestep"] = b0 - float(stored.loc[i, "b_onestep"])
            r["verify_p_ri"] = p_ri - float(stored.loc[i, "p_ri"])
        pos, mu0 = est.ppml_restricted(d, "y", dr.H1_FE, x=post)
        codes = [c[pos] for c in S.codes]
        xt = est.partial_out_on(Xpre[pos], Xpost[pos], codes, mu0)
        bt = est.score_wild_wald(xt, y[pos] - mu0, S.unit[pos], dr.B_WILD,
                                 np.random.default_rng([seed, int(pretrend), i, TAG]))
        r.update({"lm": bt["lm"], "p_boot": bt["p_boot"], "p_lm_chi2": bt["p_chi2"],
                  "wald_pre_p": float(stored.loc[i, "wald_pre_p"])})
        rows.append(r)
        print(f"h1es_boot pt{pretrend:g} rep {i} {time.time() - t0:.0f}s p_boot {bt['p_boot']:.3f}",
              flush=True)
    return _save(rows, f"h1es_boot_pt{pretrend:g}_{chunk}of{of}.parquet")


def s1qwi(phi: float, chunk: int = 0, of: int = 1, reps: int = 200) -> Path:
    """Item 4 (QWI): matched-pool S1 on the first run's H1 null draws (seed 4101 phi 1, 4103
    phi 3)."""
    seed = 4101 if phi == 1 else 4103
    S = dr.H1Setup()
    pools = est.matched_pools(h1_size(S), S.software, M_MATCH)
    stored = pd.read_parquet(dr.OUT / f"mc_h1_null_s{seed}_phi{phi:g}.parquet").set_index("rep")
    rng = np.random.default_rng(_key("h1", "null", seed, phi))
    rows = []
    todo = _chunk(reps, chunk, of)
    t0 = time.time()
    for i in range(reps):
        y, _U, Gd = _h1_replay(S, rng, 0.0, phi, 0.0)
        if i not in todo:
            continue
        dr._mem_check([], FIX / "mem.parquet")
        d = S.lay.cells.assign(y=y)
        pos, mu0 = est.ppml_restricted(d, "y", dr.H1_FE)
        ck = [c[pos] for c in S.codes]
        s, h = est.onestep_units(y[pos], mu0, S.D[pos], S.unit[pos], [ck[0], ck[2]],
                                 G=len(S.lay.E_unit))
        bG, p_old = _group_from_draws(s, h, S.software, S.pool, Gd)
        m = est.ri_group_matched(s, h, S.software, pools, dr.B_RI,
                                 np.random.default_rng([seed, int(phi), i, TAG, 4]))
        rows.append({"rep": i, "b_group": bG, "p_ri_old": p_old, "p_ri_matched": m["p_ri"],
                     "verify_p_old": p_old - float(stored.loc[i, "s1q_p_ri"]), **_ci(m)})
        if (len(rows)) % 10 == 0:
            print(f"s1qwi phi{phi:g} {len(rows)}/{len(todo)} {time.time() - t0:.0f}s", flush=True)
    return _save(rows, f"s1qwi_phi{phi:g}_{chunk}of{of}.parquet")


# ============================================================================ ACS replays


def s1acs(scenario: str, reps: int = 500, seed: int = 4601) -> Path:
    """Item 4 (ACS employment, check 5's S1): matched-pool S1 on the first run's s1 draws."""
    S = dr.ACSSetup()
    lay = S.lay
    pools = est.matched_pools(np.exp(lay.occ.log_size.to_numpy()), lay.software, M_MATCH)
    stored = pd.read_parquet(dr.OUT / f"mc_s1_{scenario}_s{seed}.parquet").set_index("rep")
    rng = np.random.default_rng(_key("s1", scenario, seed))
    tr = dr.SCENARIOS[scenario] * dr.DELTA["s1"]
    rows = []
    t0 = time.time()
    for i in range(reps):
        drw = sim.acs_outcome(lay, 0.0, 0.0, rng, pretrend2=0.0, beta_s1=tr, replicates=0,
                              persons=False)
        d = lay.cells.assign(N=drw.N)
        pos, mu0 = est.ppml_restricted(d, "N", dr.H2_FE)
        ck = [c[pos] for c in S.codes]
        s, h = est.onestep_units(drw.N[pos], mu0, S.D[pos], S.unit[pos], [ck[0], ck[2]],
                                 G=len(S.e))
        est.ri_permutation(S.e, s, h, dr.B_RI, rng)                 # consumed as in h2_rep
        g = est.ri_group(s, h, lay.software, lay.s1_pool, dr.B_RI, rng)
        m = est.ri_group_matched(s, h, lay.software, pools, dr.B_RI,
                                 np.random.default_rng([seed, list(dr.SCENARIOS).index(scenario),
                                                        i, TAG, 4]))
        rows.append({"rep": i, "true": tr, "b_group": g["b_group"], "p_ri_old": g["p_ri"],
                     "p_ri_matched": m["p_ri"],
                     "verify_p_old": g["p_ri"] - float(stored.loc[i, "s1_p_ri"]), **_ci(m)})
        if (i + 1) % 100 == 0:
            print(f"s1acs {scenario} {i + 1}/{reps} {time.time() - t0:.0f}s", flush=True)
    return _save(rows, f"s1acs_{scenario}.parquet")


def s1h3(chunk: int = 0, of: int = 1, reps: int = 500, seed: int = 4301) -> Path:
    """Item 4 (ACS pay): matched-pool S1 on the first run's H3 null draws (seed 4301)."""
    S = dr.ACSSetup()
    S.build_h3()
    lay = S.lay
    pools = est.matched_pools(np.exp(lay.occ.log_size.to_numpy()), lay.software, M_MATCH)
    stored = pd.read_parquet(dr.OUT / f"mc_h3_null_s{seed}.parquet").set_index("rep")
    rng = np.random.default_rng(_key("h3", "null", seed))
    p = S.pers
    occ = p.occ.to_numpy()
    D = p.age.to_numpy() * p.post.to_numpy().astype(float)
    rows = []
    todo = _chunk(reps, chunk, of)
    t0 = time.time()
    for i in range(reps):
        y = sim.h3_outcome(p, len(lay.cells), 0.0, rng)
        if i not in todo:
            rng.random((dr.B_RI, len(S.e)))
            rng.random((dr.B_RI, len(lay.s1_pool)))
            continue
        dr._mem_check([], FIX / "mem.parquet")
        yt = est.partial_out(y, S.h3.nested, S.h3.w)[:, 0]
        fitted = S.h3.restricted_fitted(yt)
        s, h = est.onestep_units(yt, fitted, D, occ, S.h3.nested, w=S.h3.w, linear=True,
                                 G=len(S.e))
        est.ri_permutation(S.e, s, h, dr.B_RI, rng)
        g = est.ri_group(s, h, lay.software, lay.s1_pool, dr.B_RI, rng)
        m = est.ri_group_matched(s, h, lay.software, pools, dr.B_RI,
                                 np.random.default_rng([seed, 0, i, TAG, 4]))
        rows.append({"rep": i, "b_group": g["b_group"], "p_ri_old": g["p_ri"],
                     "p_ri_matched": m["p_ri"],
                     "verify_p_old": g["p_ri"] - float(stored.loc[i, "s1_p_ri"]), **_ci(m)})
        if len(rows) % 50 == 0:
            print(f"s1h3 {len(rows)}/{len(todo)} {time.time() - t0:.0f}s", flush=True)
    return _save(rows, f"s1h3_{chunk}of{of}.parquet")


# ============================================================================ item 3


def rate_fix(scenario: str, seed: int, stream: str, reps: int = 200, chunk: int = 0,
             of: int = 1, B: int = B_RATE, cands: tuple = ("orig", "f2")) -> Path:
    """Item 3: check 4 with the original two-step bootstrap, F1 (bootstrap bias correction, from
    the same draws) and F2 (regression-calibrated step 1), every candidate on the same outcome
    and the same B industry resamples. stream "replay": the first run's stream (seed 4501);
    "indep": a screening stream keyed by replication (seed 4591), never the check's draws.
    Also the oracle two-step fit with the true rho (diagnosis) and the step-1 reliability.
    `cands` adds "f3" (split-half calibration, design.md 8.3); files of a run with other
    candidates carry their names."""
    L = sim.rate_layout(dr.LAYOUT_SEED)
    tr = dr.SCENARIOS[scenario] * dr.DELTA["h1"]
    c = est.national_fe(L.cells.copy())
    est_w = sim.QWI_PRE + sim.QWI_POST
    msk = c.t.isin(est_w).to_numpy()
    units = np.sort(c.unit.unique())
    stored = None
    if stream == "replay":
        stored = pd.read_parquet(dr.OUT / f"mc_rate_{scenario}_s{seed}.parquet").set_index("rep")
        rng = np.random.default_rng(_key("rate", scenario, seed))
    rows = []
    todo = _chunk(reps, chunk, of)
    t0 = time.time()
    for i in range(reps):
        if stream == "indep":
            if i not in todo:
                continue
            rng = np.random.default_rng([seed, list(dr.SCENARIOS).index(scenario), i, TAG])
        y = sim.rate_outcome(L, tr, rng)
        picks = [rng.choice(units, len(units), replace=True) for _ in range(B)]
        if i not in todo:
            continue
        dr._mem_check([], FIX / "mem.parquet")
        r = {"rep": i, "true": tr}
        cal = {"orig": False, "f2": "se", "f3": "split"}
        res = {nm: est.two_step_bootstrap(c, y, sim.RATE_PRE, est_w, est.national_fe, B, None,
                                          calibrate=cal[nm], picks=picks) for nm in cands}
        for nm, v in res.items():
            r.update({f"{nm}_beta": v["beta"], f"{nm}_se": v["se_boot"], f"{nm}_lo95": v["lo95"],
                      f"{nm}_hi95": v["hi95"], f"{nm}_lo90": v["lo90"], f"{nm}_hi90": v["hi90"],
                      f"{nm}_lo95_pct": v["lo95_pct"], f"{nm}_hi95_pct": v["hi95_pct"],
                      f"{nm}_boot_bias": v["boot_bias"], f"{nm}_B_ok": v["B_ok"]})
        if "orig" in res:
            r.update({"f1_lo95": res["orig"]["lo95_bc"], "f1_hi95": res["orig"]["hi95_bc"]})
        # Diagnosis: oracle (true rho) and step-1 reliability.
        d = c[msk].copy()
        d["y"] = y[msk]
        d["rho_x"] = L.rho[d.unit.to_numpy()] * d.jpost
        r["oracle_beta"] = est.ppml(d, "y", ["x", "rho_x"], est.fe_cols_of(c), "unit")["beta"]
        rho_hat, se2 = est.rate_sensitivity(c, y, sim.RATE_PRE, return_se=True)
        r["rel_slope"] = float(np.polyfit(rho_hat, L.rho, 1)[0])
        r["mean_se2_over_var"] = float(np.mean(se2) / np.var(rho_hat, ddof=1))
        r["err_var_over_var"] = float(np.var(rho_hat - L.rho, ddof=1) / np.var(rho_hat, ddof=1))
        if stored is not None:
            full = est.two_step_fit(c, y, sim.RATE_PRE, est_w, est.fe_cols_of(c))
            r["verify_beta"] = full["beta"] - float(stored.loc[i, "beta"])
            if "orig" in res:
                r["verify_se"] = res["orig"]["se_boot"] - float(stored.loc[i, "se_boot"])
        rows.append(r)
        print(f"rate {scenario} {stream} rep {i} {time.time() - t0:.0f}s", flush=True)
    ctag = "" if tuple(cands) == ("orig", "f2") else "_" + "-".join(cands)
    return _save(rows, f"rate_{stream}_s{seed}_{scenario}{ctag}_{chunk}of{of}.parquet")


# ============================================================================ summary


def _rate(x) -> dict:
    x = np.asarray(x, bool)
    p = float(x.mean())
    return {"rate": p, "mcse": float(np.sqrt(p * (1 - p) / len(x))), "n": len(x)}


def summarize() -> dict:
    """Re-check statistics against the criteria of design.md section 8 -> fix_summary.json."""
    out: dict = {}
    # Item 1: both variants at M-bar = 1 on the six event-study cells.
    cells = {"h1es_null_s4401_phi1": 200, "h1es_null_s4401_phi1_pt1": 200,
             "h2es_null_s4402": 500, "h2es_null_s4402_pt1": 500,
             "h3es_null_s4403": 500, "h3es_null_s4403_pt1": 500}
    it1: dict = {}
    for cell, R in cells.items():
        for mode in ("zero", "step", "inflate"):
            fs = sorted(FIX.glob(f"mc_{cell}.rm_{mode}_wide_M*of*.csv"))
            if not fs:
                continue
            rm = pd.concat([pd.read_csv(f) for f in fs]).drop_duplicates(["rep", "Mbar"])
            for mb, g in rm.groupby("Mbar"):
                cov = (g.lb <= 0) & (0 <= g.ub)
                w = (g.ub - g.lb).to_numpy()
                it1.setdefault(cell, {}).setdefault(mode, {})[f"{mb:g}"] = {
                    "n": len(g), "R_design": R, "cover": _rate(cov),
                    "cover_ok_2mcse": dr.in_band(float(cov.mean()), 0.93, 1.0, 0.95, len(g)),
                    "cover_strict": bool(cov.mean() >= 0.93),
                    "median_width": float(np.nanmedian(w)), "mean_width": float(np.nanmean(w)),
                    "share_edge": float(g.edge.fillna(False).astype(bool).mean()),
                    "share_na": float(g.lb.isna().mean())}
    out["item1_rm"] = it1
    # Round 2, item 2: annual H1 bound.
    it1b: dict = {}
    for cell in ("h1es_null_s4401_phi1", "h1es_null_s4401_phi1_pt1"):
        fs = sorted(FIX.glob(f"mc_{cell}.rm_annual_step_wide_M*of*.csv"))
        if not fs:
            continue
        rm = pd.concat([pd.read_csv(f) for f in fs]).drop_duplicates(["rep", "Mbar"])
        for mb, g in rm.groupby("Mbar"):
            cov = (g.lb <= 0) & (0 <= g.ub)
            w = (g.ub - g.lb).to_numpy()
            it1b.setdefault(cell, {})[f"{mb:g}"] = {
                "n": len(g), "cover": _rate(cov),
                "cover_ok_2mcse": dr.in_band(float(cov.mean()), 0.93, 1.0, 0.95, len(g)),
                "cover_strict": bool(cov.mean() >= 0.93),
                "median_width": float(np.nanmedian(w)), "mean_width": float(np.nanmean(w)),
                "share_edge": float(g.edge.fillna(False).astype(bool).mean()),
                "share_na": float(g.lb.isna().mean())}
    out["round2_item2_h1_annual_rm"] = it1b
    # Round 2, item 3: H2, H3 bootstrap pre-tests.
    for part in ("h2es", "h3es"):
        for pt in (0, 1):
            fs = sorted(FIX.glob(f"{part}_boot_pt{pt}_*of*.parquet"))
            if not fs:
                continue
            d = pd.concat([pd.read_parquet(f) for f in fs]).sort_values("rep")
            rej = d.p_boot < 0.05
            ver = d.filter(like="verify_b").to_numpy()
            out.setdefault("round2_item3_acs_pretest", {}).setdefault(part, {})[f"pt{pt}"] = {
                "reject_boot": _rate(rej), "reject_lm_chi2": _rate(d.p_lm_chi2 < 0.05),
                "reject_wald_F_first_run": _rate(d.wald_pre_p < 0.05),
                "size_ok_2mcse": dr.in_band(float(rej.mean()), 0.04, 0.06, 0.05, len(d))
                if pt == 0 else None,
                "size_strict": bool(0.04 <= rej.mean() <= 0.06) if pt == 0 else None,
                "max_abs_verify": float(np.nanmax(np.abs(ver))) if ver.size else None}
    # The section 8 gate with the chosen variant's M-bar = 1 interval: H1 with the
    # bootstrap-calibrated pre-test (item 2), H2 and H3 with their F tests (unchanged).
    gate: dict = {}
    gate2: dict = {}
    for cell in cells:
        fs = sorted(FIX.glob(f"mc_{cell}.rm_step_wide_M1_*of*.csv"))
        if not fs:
            continue
        rm = pd.concat([pd.read_csv(f) for f in fs]).set_index("rep")
        mc = pd.read_parquet(dr.OUT / f"mc_{cell}.parquet").set_index("rep")
        p = mc.wald_pre_p
        part = cell.split("_")[0]
        pt = 1 if "pt1" in cell else 0
        if cell.startswith("h1es"):
            bf = sorted(FIX.glob(f"h1es_boot_pt{pt}_*of*.parquet"))
            if not bf:
                continue
            p = pd.concat([pd.read_parquet(f) for f in bf]).set_index("rep").p_boot
        lab = [est.pretrend_gate(float(p[r]), rm.lb.get(r, np.nan), rm.ub.get(r, np.nan))
               for r in p.index]
        gate[cell] = {"share_descriptive": _rate(np.array(lab) == "descriptive"),
                      "pretest": "bootstrap" if cell.startswith("h1es") else "F"}
        # Round 2: annual H1 bound; bootstrap pre-tests for H2 and H3.
        rm2 = rm
        if cell.startswith("h1es"):
            fa = sorted(FIX.glob(f"mc_{cell}.rm_annual_step_wide_M*of*.csv"))
            if not fa:
                continue
            ra = pd.concat([pd.read_csv(f) for f in fa])
            rm2 = ra[np.isclose(ra.Mbar, 1.0)].set_index("rep")
        else:
            bf = sorted(FIX.glob(f"{part}_boot_pt{pt}_*of*.parquet"))
            if not bf:
                continue
            p = pd.concat([pd.read_parquet(f) for f in bf]).set_index("rep").p_boot
        lab = [est.pretrend_gate(float(p[r]), rm2.lb.get(r, np.nan), rm2.ub.get(r, np.nan))
               for r in p.index]
        gate2[cell] = {"share_descriptive": _rate(np.array(lab) == "descriptive"),
                       "share_interval_contains_0": float(((rm2.lb <= 0) & (0 <= rm2.ub)).mean())}
    out["gate_with_choice"] = gate
    out["gate_round2"] = gate2
    # Item 2.
    for pt in (0, 1):
        fs = sorted(FIX.glob(f"h1es_boot_pt{pt}_*of*.parquet"))
        if fs:
            d = pd.concat([pd.read_parquet(f) for f in fs]).sort_values("rep")
            rej = d.p_boot < 0.05
            out.setdefault("item2_h1_pretest", {})[f"pt{pt}"] = {
                "reject_boot": _rate(rej), "reject_lm_chi2": _rate(d.p_lm_chi2 < 0.05),
                "reject_wald_F_first_run": _rate(d.wald_pre_p < 0.05),
                "size_ok_2mcse": dr.in_band(float(rej.mean()), 0.04, 0.06, 0.05, len(d))
                if pt == 0 else None,
                "size_strict": bool(0.04 <= rej.mean() <= 0.06) if pt == 0 else None,
                "max_abs_verify": float(np.nanmax(np.abs(d.filter(like="verify").to_numpy())))
                if d.filter(like="verify").size else None}
    # Item 4.
    it4: dict = {}
    for name, pat, R in (("acs_employment", "s1acs_{}.parquet", 500),
                         ("qwi_phi1", "s1qwi_phi1_*of*.parquet", 200),
                         ("qwi_phi3", "s1qwi_phi3_*of*.parquet", 200),
                         ("acs_pay", "s1h3_*of*.parquet", 500)):
        scen = list(dr.SCENARIOS) if name == "acs_employment" else ["null"]
        for sc in scen:
            fs = sorted(FIX.glob(pat.format(sc)))
            if not fs:
                continue
            d = pd.concat([pd.read_parquet(f) for f in fs])
            rm_ = d.p_ri_matched < 0.05
            rec = {"reject_matched": _rate(rm_), "reject_old_pool": _rate(d.p_ri_old < 0.05),
                   "max_abs_verify": float(np.max(np.abs(d.verify_p_old)))}
            if "lo95" in d:                   # round 2, item 4: the inverted interval
                tr = float(d.true.iloc[0]) if "true" in d else 0.0
                c95 = (d.lo95 <= tr) & (tr <= d.hi95)
                rec["interval"] = {
                    "cover95": _rate(c95), "cover90": _rate((d.lo90 <= tr) & (tr <= d.hi90)),
                    "cover95_ok_2mcse": dr.in_band(float(c95.mean()), 0.93, 0.97, 0.95, len(d)),
                    "cover95_strict": bool(0.93 <= c95.mean() <= 0.97),
                    "median_width95": float((d.hi95 - d.lo95).median()),
                    "median_width90": float((d.hi90 - d.lo90).median()),
                    "bias_b_group": float(d.b_group.mean() - tr),
                    "mcse_bias": float(d.b_group.std(ddof=1) / np.sqrt(len(d)))}
            if sc == "null":
                rec["size_ok_2mcse"] = dr.in_band(float(rm_.mean()), 0.04, 0.06, 0.05, len(d))
                rec["size_strict"] = bool(0.04 <= rm_.mean() <= 0.06)
            it4.setdefault(name, {})[sc] = rec
    out["item4_s1"] = it4
    # Item 3.
    for stream, seed, ctag in (("indep", 4591, ""), ("indep", 4592, "_f3"),
                               ("replay", 4501, "_f3")):
        for sc in ("null", "minus"):
            fs = sorted(FIX.glob(f"rate_{stream}_s{seed}_{sc}{ctag}_[0-9]*of*.parquet"))
            if not fs:
                continue
            d = pd.concat([pd.read_parquet(f) for f in fs])
            tr = float(d.true.iloc[0])
            rec: dict = {"n": len(d), "true": tr}
            for nm in [n for n in ("orig", "f2", "f3") if f"{n}_beta" in d]:
                b = d[f"{nm}_beta"]
                cov = (d[f"{nm}_lo95"] <= tr) & (tr <= d[f"{nm}_hi95"])
                rec[nm] = {"bias": float(b.mean() - tr),
                           "mcse_bias": float(b.std(ddof=1) / np.sqrt(len(b))),
                           "sd_beta": float(b.std(ddof=1)), "mean_se_boot": float(d[f"{nm}_se"].mean()),
                           "cover95": _rate(cov),
                           "cover95_ok_2mcse": dr.in_band(float(cov.mean()), 0.93, 0.97, 0.95,
                                                          len(d)),
                           "cover95_pct": _rate((d[f"{nm}_lo95_pct"] <= tr)
                                                & (tr <= d[f"{nm}_hi95_pct"])),
                           "cover90": _rate((d[f"{nm}_lo90"] <= tr) & (tr <= d[f"{nm}_hi90"])),
                           "mean_boot_bias": float(d[f"{nm}_boot_bias"].mean())}
            if "f1_lo95" in d:
                c1 = (d.f1_lo95 <= tr) & (tr <= d.f1_hi95)
                rec["f1"] = {"cover95": _rate(c1),
                             "cover95_ok_2mcse": dr.in_band(float(c1.mean()), 0.93, 0.97, 0.95,
                                                            len(d))}
            rec["oracle_bias"] = float(d.oracle_beta.mean() - tr)
            rec["oracle_mcse"] = float(d.oracle_beta.std(ddof=1) / np.sqrt(len(d)))
            rec["reliability_slope_mean"] = float(d.rel_slope.mean())
            rec["err_var_share_mean"] = float(d.err_var_over_var.mean())
            rec["mean_se2_share_mean"] = float(d.mean_se2_over_var.mean())
            if "verify_beta" in d:
                rec["max_abs_verify"] = float(np.nanmax(np.abs(d.filter(like="verify")
                                                               .to_numpy())))
            out.setdefault("item3_rate", {}).setdefault(f"{stream}_s{seed}{ctag}", {})[sc] = rec
    dr.REPORT.mkdir(parents=True, exist_ok=True)
    (dr.REPORT / "fix_summary.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    return out


# ============================================================================ CLI


def main(argv: list[str] | None = None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("rm")
    a.add_argument("--file", required=True)
    a.add_argument("--mode", choices=["zero", "step", "inflate"], required=True)
    a.add_argument("--mbar", default="1")
    a.add_argument("--grid", default="wide")
    ra = sub.add_parser("rmannual")
    ra.add_argument("--file", required=True)
    ra.add_argument("--mbar", default="0.5,1,2")
    ap_ = sub.add_parser("acspre")
    ap_.add_argument("--part", choices=["h2es", "h3es"], required=True)
    ap_.add_argument("--pretrend", type=float, required=True)
    for p in [a, ra, ap_] + [sub.add_parser(n) for n in ("h1es", "s1qwi", "s1h3", "rate")]:
        p.add_argument("--chunk", type=int, default=0)
        p.add_argument("--of", type=int, default=1)
    sp = sub.choices
    sp["h1es"].add_argument("--pretrend", type=float, required=True)
    sp["s1qwi"].add_argument("--phi", type=float, required=True)
    sp["rate"].add_argument("--scenario", required=True)
    sp["rate"].add_argument("--seed", type=int, required=True)
    sp["rate"].add_argument("--stream", choices=["replay", "indep"], required=True)
    sp["rate"].add_argument("--reps", type=int, default=200)
    sp["rate"].add_argument("--cands", default="orig,f2")
    s1 = sub.add_parser("s1acs")
    s1.add_argument("--scenario", required=True)
    sub.add_parser("summarize")
    o = ap.parse_args(argv)
    if o.cmd != "summarize":
        g = dr.guard(1)
        print("guard:", g, flush=True)
        dr.start_mem_watchdog()
        dr.single_thread()
    t = time.time()
    if o.cmd == "rm":
        print(rm_variant(o.file, o.mode, tuple(float(x) for x in o.mbar.split(",")), o.grid,
                         o.chunk, o.of))
    elif o.cmd == "rmannual":
        print(rm_annual(o.file, tuple(float(x) for x in o.mbar.split(",")), o.chunk, o.of))
    elif o.cmd == "acspre":
        print(acs_pretest(o.part, o.pretrend, o.chunk, o.of))
    elif o.cmd == "h1es":
        print(h1es_boot(o.pretrend, o.chunk, o.of))
    elif o.cmd == "s1qwi":
        print(s1qwi(o.phi, o.chunk, o.of))
    elif o.cmd == "s1h3":
        print(s1h3(o.chunk, o.of))
    elif o.cmd == "s1acs":
        print(s1acs(o.scenario))
    elif o.cmd == "rate":
        print(rate_fix(o.scenario, o.seed, o.stream, o.reps, o.chunk, o.of,
                       cands=tuple(o.cands.split(","))))
    elif o.cmd == "summarize":
        print(json.dumps(summarize(), indent=1, default=float)[:6000])
    print(f"{o.cmd}: {time.time() - t:.0f}s; peak RSS {dr.peak_rss_gb():.2f} GB", flush=True)


if __name__ == "__main__":
    main()
