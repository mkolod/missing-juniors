"""Paper 4 dry run on simulated outcomes (preregistration/p4_missing_juniors.md, section 13).

BUILD AND TIME ONLY in this PR: the full Monte Carlo is scheduled by the author. No Paper 4 data
file is opened; every layout is simulated (p4_sim) because the layout check has not been done.
Design, scenarios, replications, seeds and pass criteria: papers/p4_missing_juniors/analysis/
dryrun/design.md.

Commands (python -m ailabor.analysis.p4_dryrun ...):
  time [--reps R]              time R replications of every part on this core; project the run
  prepare                      build and cache the H3 SDR replicate operators (once, before any
                               h3 job; about 40 min on one fast core)
  mc --part P --scenario S --seed K --reps N [--phi F] [--pretrend L]
                               Monte Carlo replications; parts h1, h1es, h2, h2es, h3, h3es,
                               s1, s2, rate
  rm --file F [--chunk i --of n]
                               Rambachan-Roth intervals (R) for an event-study replication file
  looks [--reps 40]            section 15 expected tightening
  summarize                    section 13 statistics and pass criteria -> summary.json
  pytest [args]                the test suite under the same compute guard
Every command first checks (in code) that at least 3 cores stay idle machine-wide and that
MemAvailable is at least 40 GB, starts a watchdog that stops the process group if MemAvailable
falls below 40 GB, and forces single-threaded BLAS / numba.
"""
from __future__ import annotations

import os

for _k, _v in {"OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
               "NUMBA_NUM_THREADS": "1", "VECLIB_MAXIMUM_THREADS": "1"}.items():
    os.environ[_k] = _v

import argparse
import json
import resource
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from ailabor.analysis import p4_estimators as est
from ailabor.analysis import p4_sim as sim

warnings.filterwarnings("ignore", category=UserWarning)
ROOT = Path(__file__).resolve().parents[3]
OUT = Path(os.environ.get("P4_DRYRUN_OUT", ROOT / "data" / "interim" / "p4" / "dryrun"))
REPORT = Path(os.environ.get("P4_DRYRUN_REPORT",
                           ROOT / "papers" / "p4_missing_juniors" / "analysis" / "dryrun"))
LOGS = Path(os.environ.get("P4_LOGS", Path.home() / "ai-labor-program" / "logs"))

DELTA = {"h1": 0.045, "h2": 0.045, "h3": 0.03, "s1": 0.10, "s2": 0.045}   # section 2
SCENARIOS = {"null": 0.0, "plus": 1.0, "minus": -1.0, "plus2": 2.0, "minus2": -2.0}
LAYOUT_SEED = 4
B_RI = 999                  # section 7
B_WILD = 999
H1_FE = ["fe_siaq", "fe_sat", "fe_sit"]
H2_FE = ["fe_oa", "fe_ay", "fe_oy"]
MIN_IDLE_AFTER, MIN_MEM_GB = 3, 40.0
# Excluded periods between the reference and the first post period, unobserved in the
# relative-magnitudes bound (author decision 2026-10-29): QWI 2020Q1-2022Q4, ACS 2020-2022.
N_GAP_QWI, N_GAP_ACS = 12, 3


# ============================================================================ compute guard


def _cpu_times() -> dict[int, tuple[int, int]]:
    out = {}
    with open("/proc/stat") as f:
        for line in f:
            if line.startswith("cpu") and line[3].isdigit():
                p = line.split()
                v = list(map(int, p[1:]))
                out[int(p[0][3:])] = (v[3] + v[4], sum(v))
    return out


def idle_cores(seconds: float = 2.0, busy_max: float = 0.25) -> list[int]:
    a = _cpu_times()
    time.sleep(seconds)
    b = _cpu_times()
    idle = []
    for c, (i1, t1) in b.items():
        i0, t0 = a.get(c, (i1, t1))
        dt = t1 - t0
        if dt <= 0 or 1 - (i1 - i0) / dt < busy_max:
            idle.append(c)
    return idle


def mem_available_gb() -> float:
    with open("/proc/meminfo") as f:
        for line in f:
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) / 2 ** 20
    return float("nan")


def guard(jobs: int = 1) -> dict:
    """Author rule (2026-10-29): at least 3 cores idle machine-wide once our `jobs` workers start,
    MemAvailable at least 40 GB. Raises otherwise. Also reports this process's core affinity."""
    idle = idle_cores()
    mem = mem_available_gb()
    if len(idle) - jobs < MIN_IDLE_AFTER:
        raise RuntimeError(f"only {len(idle)} idle cores; {jobs} worker(s) would leave fewer "
                           f"than {MIN_IDLE_AFTER} idle")
    if mem < MIN_MEM_GB:
        raise RuntimeError(f"MemAvailable {mem:.1f} GB below {MIN_MEM_GB} GB")
    aff = sorted(os.sched_getaffinity(0))
    return {"idle_cores": len(idle), "mem_available_gb": round(mem, 1), "affinity": aff}


def start_mem_watchdog(every: float = 10.0) -> None:
    import signal
    import threading

    def watch():
        while True:
            m = mem_available_gb()
            if m < MIN_MEM_GB:
                print(f"MEMORY WATCHDOG: MemAvailable {m:.1f} GB < {MIN_MEM_GB} GB; stopping",
                      file=sys.stderr, flush=True)
                os.kill(os.getpid(), signal.SIGTERM)
            time.sleep(every)
    threading.Thread(target=watch, daemon=True).start()


def single_thread() -> None:
    try:
        from threadpoolctl import threadpool_limits
        threadpool_limits(1)
    except ImportError:      # pragma: no cover
        pass
    try:
        import numba
        numba.set_num_threads(1)
    except (ImportError, ValueError):     # pragma: no cover - numba absent or fixed at import
        print("numba threads not set; NUMBA_NUM_THREADS=1 is in the environment", flush=True)


def peak_rss_gb() -> float:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 20


# ============================================================================ H1 (QWI)


class H1Setup:
    """The simulated QWI layout plus everything fixed across replications."""

    def __init__(self, seed: int = LAYOUT_SEED, n_states: int = sim.N_STATES,
                 n_ind: int = sim.N_IND, quarters: list[int] | None = None):
        self.ex = sim.simulate_exposure(seed, n_ind=n_ind)
        self.lay = sim.qwi_layout(seed, n_states=n_states, n_ind=n_ind, quarters=quarters,
                                  exposure=self.ex)
        c = self.lay.cells
        self.codes = [c[f].to_numpy() for f in H1_FE]
        self.unit = c.unit.to_numpy()
        self.D = c.jpost.to_numpy()
        # S1 (QWI): the two software industries (NAICS 5415, 5112/513210) are simulated as two
        # industries at the 85th-97th exposure percentiles; placebo pool = industries whose
        # expected 2019 junior hires exceed the software group's median member (section 6.4).
        E = self.lay.E_unit
        pct = np.argsort(np.argsort(E)) / (len(E) - 1)
        rng = np.random.default_rng([seed, 501])
        self.software = np.sort(rng.choice(np.flatnonzero((pct >= 0.85) & (pct <= 0.97)), 2,
                                           replace=False))
        j19 = pd.Series(np.exp(self.lay.base_log_mu)).where(
            (c.age == 1) & (c.year == 2019)).groupby(c.unit).sum().to_numpy()
        self.pool = np.setdiff1d(np.flatnonzero(j19 > np.median(j19[self.software])),
                                 self.software)
        self.es_cols = None


def h1_rep(S: H1Setup, beta: float, phi: float, rng: np.random.Generator, es: bool = False,
           pretrend: float = 0.0) -> tuple[dict, dict | None]:
    y = sim.panel_outcome(S.lay, beta, rng, phi=phi, pretrend=pretrend)
    d = S.lay.cells.assign(y=y)
    t0 = time.time()
    r = {k: v for k, v in est.ppml(d, "y", ["x"], H1_FE, "unit").items()
         if k not in ("coef", "vcov", "model")}
    r["sec_fit"] = time.time() - t0
    # Restricted fit (beta = 0) for the randomisation tests (H1 exposure; S1 QWI group).
    t0 = time.time()
    pos, mu0 = est.ppml_restricted(d, "y", H1_FE)
    ck = [c[pos] for c in S.codes]
    s, h = est.onestep_units(y[pos], mu0, S.D[pos], S.unit[pos], [ck[0], ck[2]],
                             G=len(S.lay.E_unit))
    ri = est.ri_permutation(S.lay.E_unit, s, h, B_RI, rng)
    r.update({"b_onestep": ri["b_onestep"], "p_ri": ri["p_ri"]})
    g = est.ri_group(s, h, S.software, S.pool, B_RI, rng)
    r.update({"s1q_b_onestep": g["b_group"], "s1q_p_ri": g["p_ri"]})
    r["sec_ri"] = time.time() - t0
    e = None
    if es:
        t0 = time.time()
        d = d.copy()
        cols = est.event_columns(d, "t", sim.QWI_REFS, exposure="E")
        m = est.ppml(d, "y", cols, H1_FE, "unit")
        pre = [c for c in cols if int(c[3:]) < sim.QWI_REFS[0]]
        b = m["coef"][cols].to_numpy()
        V = pd.DataFrame(m["vcov"], index=m["coef"].index, columns=m["coef"].index).loc[
            cols, cols].to_numpy()
        r["wald_pre_p"] = est.wald_pre(b[:len(pre)], V[:len(pre), :len(pre)], m["df_t"])
        r["sec_es"] = time.time() - t0
        e = {"b": b, "V": V, "n_pre": len(pre), "n_gap": N_GAP_QWI}
    return r, e


# ============================================================================ H2 (ACS counts)


class ACSSetup:
    def __init__(self, seed: int = LAYOUT_SEED, scale: float = 1.0):
        self.lay = sim.acs_layout(seed, scale=scale)
        c = self.lay.cells
        self.codes = [c[f].to_numpy() for f in H2_FE]
        self.unit = c.occ.to_numpy()
        self.D = c.jpost.to_numpy()
        self.e = self.lay.exposure.e_occ
        # H3: the person file is drawn once (fixed sample counts per cell, as the real layout),
        # with its 80 SDR replicate factors; outcomes are redrawn per replication.
        rng = np.random.default_rng([seed, 601])
        self.pers = sim.acs_outcome(self.lay, 0.0, 0.0, rng, replicates=0).persons
        self.h3 = None
        self.h3_es = None
        self.h3_unw = None
        self.sdr_rows = None

    def build_h3(self, es: bool = False, unweighted: bool = False, sdr: int = 0,
                 seed: int = LAYOUT_SEED) -> None:
        p = self.pers
        Z, names, nested, cl, w = est.h3_design(p, ["x"])
        self.h3 = est.NestedFEWLS(Z, names, 1, nested, cl, w)
        if unweighted:
            self.h3_unw = est.NestedFEWLS(Z, names, 1, nested, cl, None)
        if sdr:
            # Replicate operators: beta_r = c_r' y for each replicate weighting (the design and
            # the replicate factors are fixed per layout, as in the real file), built once per
            # layout and cached (float32) in OUT.
            cache = OUT / f"h3_sdr_rows_seed{seed}_n{len(p)}_R{sdr}.npy"
            if cache.exists():
                self.sdr_rows = np.load(cache, mmap_mode="r")
            else:
                rng = np.random.default_rng([seed, 602])
                rows = np.empty((sdr, len(p)), np.float32)
                for r in range(sdr):
                    f = est.sdr_factors(len(p), 1, rng)[:, 0]
                    m = est.NestedFEWLS(Z, names, 1, nested, cl, w * f, cv3=False)
                    rows[r] = m.operator_rows(0)
                    del m
                OUT.mkdir(parents=True, exist_ok=True)
                np.save(cache, rows)
                self.sdr_rows = rows
        del Z
        if es:
            p = p.copy()
            self.h3_es_cols = est.event_columns(p, "year", sim.ACS_REF, exposure="e")
            Z, names, nested, cl, w = est.h3_design(p, self.h3_es_cols)
            self.h3_es = est.NestedFEWLS(Z, names, len(self.h3_es_cols), nested, cl, w)


def h2_rep(S: ACSSetup, beta: float, rng: np.random.Generator, sdr: bool = True,
           es: bool = False, pretrend: float = 0.0, beta_s1: float = 0.0,
           s1_fit: bool = False) -> tuple[dict, dict | None]:
    dr = sim.acs_outcome(S.lay, beta, 0.0, rng, pretrend2=pretrend, beta_s1=beta_s1,
                         replicates=80 if sdr else 0, persons=False)
    d = S.lay.cells.assign(N=dr.N)
    t0 = time.time()
    m = est.ppml(d, "N", ["x"], H2_FE, "occ")
    r = {k: v for k, v in m.items() if k not in ("coef", "vcov", "model")}
    r["sec_fit"] = time.time() - t0
    if sdr:
        t0 = time.time()
        th = []
        for j in range(dr.N_rep.shape[1]):
            dj = d.assign(N=np.maximum(dr.N_rep[:, j], 0.0))
            th.append(est.ppml(dj, "N", ["x"], H2_FE, "occ")["beta"])
        r["se_sdr"] = est.sdr_se(r["beta"], np.array(th))
        r["sec_sdr"] = time.time() - t0
    t0 = time.time()
    y = dr.N
    pos, mu0 = est.ppml_restricted(d, "N", H2_FE)
    ck = [c[pos] for c in S.codes]
    s, h = est.onestep_units(y[pos], mu0, S.D[pos], S.unit[pos], [ck[0], ck[2]], G=len(S.e))
    ri = est.ri_permutation(S.e, s, h, B_RI, rng)
    r.update({"b_onestep": ri["b_onestep"], "p_ri": ri["p_ri"]})
    g = est.ri_group(s, h, S.lay.software, S.lay.s1_pool, B_RI, rng)
    r.update({"s1_b_onestep": g["b_group"], "s1_p_ri": g["p_ri"]})
    r["sec_ri"] = time.time() - t0
    if s1_fit:
        d2 = d.assign(sw=np.isin(d.occ, S.lay.software) * d.jpost)
        m1 = est.ppml(d2, "N", ["sw"], H2_FE, "occ")
        r.update({f"s1_{k}": m1[k] for k in ("beta", "se", "p", "lo95", "hi95", "lo90", "hi90")})
    e = None
    if es:
        d = d.copy()
        cols = est.event_columns(d, "year", sim.ACS_REF, exposure="e")
        me = est.ppml(d, "N", cols, H2_FE, "occ")
        pre = [c for c in cols if int(c[3:]) < sim.ACS_REF]
        b = me["coef"][cols].to_numpy()
        V = pd.DataFrame(me["vcov"], index=me["coef"].index, columns=me["coef"].index).loc[
            cols, cols].to_numpy()
        r["wald_pre_p"] = est.wald_pre(b[:len(pre)], V[:len(pre), :len(pre)], me["df_t"])
        e = {"b": b, "V": V, "n_pre": len(pre), "n_gap": N_GAP_ACS}
    return r, e


# ============================================================================ H3 (ACS wages)


def h3_rep(S: ACSSetup, beta: float, rng: np.random.Generator, es: bool = False,
           pretrend: float = 0.0, rif: bool = True) -> tuple[dict, dict | None]:
    p = S.pers
    y = sim.h3_outcome(p, len(S.lay.cells), beta, rng, pretrend3=pretrend)
    t0 = time.time()
    f = S.h3.fit(y)
    r = S.h3.tidy(f)
    r["sec_fit"] = time.time() - t0
    if S.h3_unw is not None:
        u = S.h3_unw.tidy(S.h3_unw.fit(y))
        r.update({"unw_beta": u["beta"], "unw_se": u["se"]})
    if S.sdr_rows is not None:
        th = S.sdr_rows @ y.astype(np.float32)
        r["se_sdr"] = est.sdr_se(r["beta"], th.astype(float))
    if rif:
        rr = S.h3.tidy(S.h3.fit(est.rif_quantile(y, p.w.to_numpy(), 0.5)))
        r.update({"rif_beta": rr["beta"], "rif_se": rr["se"]})
    t0 = time.time()
    yt = est.partial_out(y, S.h3.nested, S.h3.w)[:, 0]
    fitted = S.h3.restricted_fitted(yt)
    occ = p.occ.to_numpy()
    s, h = est.onestep_units(yt, fitted, p.age.to_numpy() * p.post.to_numpy().astype(float), occ,
                             S.h3.nested, w=S.h3.w, linear=True, G=len(S.e))
    ri = est.ri_permutation(S.e, s, h, B_RI, rng)
    r.update({"b_onestep": ri["b_onestep"], "p_ri": ri["p_ri"]})
    g = est.ri_group(s, h, S.lay.software, S.lay.s1_pool, B_RI, rng)
    r.update({"s1_b_onestep": g["b_group"], "s1_p_ri": g["p_ri"]})
    r["sec_ri"] = time.time() - t0
    e = None
    if es:
        fe = S.h3_es.fit(y)
        k = len(S.h3_es_cols)
        pre = [c for c in S.h3_es_cols if int(c[3:]) < sim.ACS_REF]
        b, V = fe["coef"][:k], fe["vcov"][:k, :k]
        r["wald_pre_p"] = est.wald_pre(b[:len(pre)], V[:len(pre), :len(pre)], fe["df_t"])
        e = {"b": b, "V": V, "n_pre": len(pre), "n_gap": N_GAP_ACS}
    return r, e


# ============================================================================ S2 (J2J)


class S2Setup:
    def __init__(self, seed: int = LAYOUT_SEED, n_states: int = sim.N_STATES):
        self.lay = sim.j2j_layout(seed, n_states=n_states)
        c = self.lay.cells
        self.codes = [c[f].to_numpy() for f in H1_FE]


def s2_rep(S: S2Setup, beta: float, rng: np.random.Generator, phi: float = 1.0) -> dict:
    y = sim.panel_outcome(S.lay, beta, rng, phi=phi)
    d = S.lay.cells.assign(y=y)
    t0 = time.time()
    r = {k: v for k, v in est.ppml(d, "y", ["x"], H1_FE, "unit").items()
         if k not in ("coef", "vcov", "model")}
    pos, mu0 = est.ppml_restricted(d, "y", H1_FE)
    ck = [c[pos] for c in S.codes]
    xt = est.partial_out(d.x.to_numpy()[pos], ck, mu0)[:, 0]
    wb = est.score_wild_bootstrap(xt, y[pos] - mu0, d.unit.to_numpy()[pos], B_WILD, rng)
    r.update({"t_score": wb["t_score"], "p_wild": wb["p_wild"]})
    r["sec"] = time.time() - t0
    return r


# ============================================================================ check 4 (rate)


def rate_rep(L: sim.RateLayout, beta: float, rng: np.random.Generator, B: int,
             phi: float = 1.0) -> dict:
    y = sim.rate_outcome(L, beta, rng, phi=phi)
    t0 = time.time()
    c = est.national_fe(L.cells.copy())
    est_w = sim.QWI_PRE + sim.QWI_POST
    naive = est.ppml(c[c.t.isin(est_w)].assign(y=y[c.t.isin(est_w).to_numpy()]), "y", ["x"],
                     ["fe_iaq", "fe_at", "fe_it"], "unit")
    bt = est.two_step_bootstrap(c, y, sim.RATE_PRE, est_w, est.national_fe, B, rng)
    return {"naive_beta": naive["beta"], "naive_se": naive["se"], "beta": bt["beta"],
            "se_crv1": bt["se_crv1"], "se_boot": bt["se_boot"], "B_ok": bt["B_ok"],
            "lo95": bt["lo95"], "hi95": bt["hi95"], "lo90": bt["lo90"], "hi90": bt["hi90"],
            "lo95_pct": bt["lo95_pct"], "hi95_pct": bt["hi95_pct"], "sec": time.time() - t0}


# ============================================================================ section 15 looks


def looks(reps: int = 40, seed: int = 15) -> Path:
    """Section 15 'expected tightening': standard errors at beta = 0 for the first run, a look's
    new data alone (against the frozen pre window) and the pooled data, with the same outcome
    draws in the three samples. H1: first run through 2025Q3, look = 2025Q4-2026Q4 (the four
    quarters after the window's end plus the 2025 quarter not in it); H2 and H3: first run post
    2023-2024, look = 2026 alone (ACS 2025 assumed in neither), pooled 2023, 2024, 2026."""
    rng = np.random.default_rng([seed, 15])
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    H = H1Setup(quarters=sim.QWI_PRE + sim.quarter_range(2023, 1, 2026, 4))
    c = H.lay.cells
    last = sim.qtr(2025, 3)
    h1s = {"first_run": c.t <= last, "look": (c.t < sim.qtr(2023, 1)) | (c.t > last),
           "pooled": c.t > 0}
    lay = sim.acs_layout(LAYOUT_SEED, years=sim.ACS_PRE + [2023, 2024, 2026])
    cc = lay.cells
    acs_s = {"first_run": cc.year <= 2024, "look": (cc.year <= 2019) | (cc.year == 2026),
             "pooled": cc.year > 0}
    pers = sim.acs_outcome(lay, 0.0, 0.0, np.random.default_rng([LAYOUT_SEED, 601]),
                           replicates=0).persons
    des = {}
    for k in acs_s:
        msk = acs_s[k].to_numpy()[pers.cell.to_numpy()]
        sub = pers[msk].reset_index(drop=True)
        Z, names, nested, cl, w = est.h3_design(sub, ["x"])
        des[k] = (np.flatnonzero(msk), est.NestedFEWLS(Z, names, 1, nested, cl, w))
        del Z
    for i in range(reps):
        _mem_check(rows, OUT / "looks.parquet")
        y1 = sim.panel_outcome(H.lay, 0.0, rng)
        n2 = sim.acs_outcome(lay, 0.0, 0.0, rng, replicates=0, persons=False).N
        y3 = sim.h3_outcome(pers, len(cc), 0.0, rng)
        for k in h1s:
            m1 = est.ppml(c[h1s[k].to_numpy()].assign(y=y1[h1s[k].to_numpy()]), "y", ["x"],
                          H1_FE, "unit")
            m2 = est.ppml(cc[acs_s[k].to_numpy()].assign(N=n2[acs_s[k].to_numpy()]), "N", ["x"],
                          H2_FE, "occ")
            idx, d3 = des[k]
            t3 = d3.tidy(d3.fit(y3[idx]))
            rows.append({"rep": i, "sample": k, "h1_beta": m1["beta"], "h1_se": m1["se"],
                         "h2_beta": m2["beta"], "h2_se": m2["se"], "h3_beta": t3["beta"],
                         "h3_se": t3["se"]})
        if (i + 1) % 5 == 0:
            pd.DataFrame(rows).to_parquet(OUT / "looks.parquet")
            print(f"looks: {i + 1}/{reps}", flush=True)
    pd.DataFrame(rows).to_parquet(OUT / "looks.parquet")
    return OUT / "looks.parquet"


# ============================================================================ MC driver


PARTS = ["h1", "h1es", "h2", "h2es", "h3", "h3es", "s1", "s2", "rate"]


def mc(part: str, scenario: str, reps: int, seed: int, phi: float = 1.0, B_rate: int = 199,
       pretrend: float = 0.0) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    key = [seed, list(SCENARIOS).index(scenario), PARTS.index(part), int(phi * 10),
           round(pretrend * 1e4)]
    rng = np.random.default_rng(key)
    mult = SCENARIOS[scenario]
    tag = f"{part}_{scenario}_s{seed}" + (f"_phi{phi:g}" if part in ("h1", "h1es") else "") + (
        f"_pt{pretrend:g}" if pretrend else "")
    path = OUT / f"mc_{tag}.parquet"
    rows, es = [], []
    t0 = time.time()
    if part in ("h1", "h1es"):
        S = H1Setup()
        dlt = DELTA["h1"]
        for i in range(reps):
            _mem_check(rows, path)
            r, e = h1_rep(S, mult * dlt, phi, rng, es=part == "h1es", pretrend=pretrend * dlt)
            rows.append({"rep": i, "true": mult * dlt, **r})
            if e:
                es.append(e)
            _progress(tag, i, reps, t0, rows, es, path)
    elif part in ("h2", "h2es", "s1"):
        S = ACSSetup()
        for i in range(reps):
            _mem_check(rows, path)
            if part == "s1":
                tr = mult * DELTA["s1"]
                r, e = h2_rep(S, 0.0, rng, sdr=False, beta_s1=tr, s1_fit=True)
            else:
                tr = mult * DELTA["h2"]
                r, e = h2_rep(S, tr, rng, sdr=part == "h2", es=part == "h2es",
                              pretrend=pretrend * DELTA["h2"])
            rows.append({"rep": i, "true": tr, **r})
            if e:
                es.append(e)
            _progress(tag, i, reps, t0, rows, es, path)
    elif part in ("h3", "h3es"):
        S = ACSSetup()
        S.build_h3(es=part == "h3es", unweighted=part == "h3", sdr=80 if part == "h3" else 0)
        for i in range(reps):
            _mem_check(rows, path)
            tr = mult * DELTA["h3"]
            r, e = h3_rep(S, tr, rng, es=part == "h3es", pretrend=pretrend * DELTA["h3"],
                          rif=part == "h3")
            rows.append({"rep": i, "true": tr, **r})
            if e:
                es.append(e)
            _progress(tag, i, reps, t0, rows, es, path)
    elif part == "s2":
        S = S2Setup()
        for i in range(reps):
            _mem_check(rows, path)
            tr = mult * DELTA["s2"]
            rows.append({"rep": i, "true": tr, **s2_rep(S, tr, rng, phi)})
            _progress(tag, i, reps, t0, rows, es, path)
    elif part == "rate":
        L = sim.rate_layout(LAYOUT_SEED)
        for i in range(reps):
            _mem_check(rows, path)
            tr = mult * DELTA["h1"]
            rows.append({"rep": i, "true": tr, **rate_rep(L, tr, rng, B_rate, phi)})
            _progress(tag, i, reps, t0, rows, es, path)
    _save(rows, es, path)
    print(f"{tag}: done {reps} in {time.time() - t0:.0f}s; peak RSS {peak_rss_gb():.2f} GB",
          flush=True)
    return path


def _mem_check(rows, path):
    if mem_available_gb() < MIN_MEM_GB:
        _save(rows, [], path)
        raise MemoryError(f"MemAvailable {mem_available_gb():.1f} GB < {MIN_MEM_GB} GB; stopped")


def _progress(tag, i, reps, t0, rows, es, path, every=10):
    if (i + 1) % every == 0 or i + 1 == reps:
        _save(rows, es, path)
        print(f"{tag}: {i + 1}/{reps} {time.time() - t0:.0f}s", flush=True)


def _save(rows: list[dict], es: list[dict], path: Path) -> None:
    pd.DataFrame(rows).to_parquet(path)
    if es:
        b = np.array([e["b"] for e in es])
        V = np.array([e["V"].ravel() for e in es])
        cols = {f"b{i}": b[:, i] for i in range(b.shape[1])}
        cols.update({f"V{i}": V[:, i] for i in range(V.shape[1])})
        pd.DataFrame({"rep": np.arange(len(es)), "n_pre": [e["n_pre"] for e in es],
                      "n_gap": [e["n_gap"] for e in es], **cols}
                     ).to_parquet(path.with_suffix(".es.parquet"))


# ============================================================================ summary

Z975, Z80 = 1.959963984540054, 0.8416212335729143


def mc_summary(d: pd.DataFrame, delta: float, p_col: str = "p", ri_col: str | None = "p_ri"
               ) -> dict:
    """Section 13 statistics for one scenario cell: mean estimate, bias and its Monte Carlo SE,
    sd of the estimate, mean SE, 95% and 90% coverage, rejection rate of the CR test and of the
    randomisation test (each with its Monte Carlo SE), and the 'no difference of practical size'
    share (90% interval inside +-delta)."""
    R = len(d)
    tr = float(d.true.iloc[0])
    b = d.beta.to_numpy()
    out = {"R": R, "true": tr, "mean_beta": float(b.mean()), "bias": float(b.mean() - tr),
           "mcse_bias": float(b.std(ddof=1) / np.sqrt(R)), "sd_beta": float(b.std(ddof=1)),
           "mean_se": float(d.se.mean())}
    for lev in ("95", "90"):
        c = ((d[f"lo{lev}"] <= tr) & (tr <= d[f"hi{lev}"])).mean()
        out[f"cover{lev}"] = float(c)
        out[f"mcse_cover{lev}"] = float(np.sqrt(c * (1 - c) / R))
    for name, col in (("reject", p_col), ("reject_ri", ri_col)):
        if col and col in d:
            r = float((d[col] < 0.05).mean())
            out[name] = r
            out[f"mcse_{name}"] = float(np.sqrt(r * (1 - r) / R))
    out["share_no_diff"] = float(((d.lo90 > -delta) & (d.hi90 < delta)).mean())
    return out


def in_band(rate: float, lo: float, hi: float, nominal: float, R: int, k: float = 2.0) -> bool:
    """Author decision 2026-10-29 (before the run, as Paper 6): a band counts as missed only if
    the estimated rate lies more than k = 2 Monte Carlo SE outside it, the MCSE taken at the
    nominal rate, sqrt(nominal (1 - nominal) / R) (so a rate of 0 or 1 still has a margin)."""
    m = k * np.sqrt(nominal * (1 - nominal) / R)
    return bool(lo - m <= rate <= hi + m)


def pass_checks(cells: dict, delta: float) -> dict:
    """Section 13 pass criteria (design.md): |bias| <= 2.576 MCSE in every cell; 95% coverage
    in [0.93, 0.97] in every cell; randomisation-test size in [0.04, 0.06] in the null cell(s);
    each band missed only if more than 2 MCSE outside it (in_band). Also the strict reading
    (inside the band as written), reported beside it.
    MDE at 80% power, 5% two-sided = (z_.975 + z_.80) x mean SE at beta = 0 (and with the
    Monte Carlo sd); power at Delta = mean rejection rate over the +-Delta cells."""
    res = {"bias_ok": all(abs(c["bias"]) <= 2.576 * c["mcse_bias"] for c in cells.values()),
           "cover_ok": all(in_band(c["cover95"], 0.93, 0.97, 0.95, c["R"])
                           for c in cells.values()),
           "cover_strict": all(0.93 <= c["cover95"] <= 0.97 for c in cells.values())}
    nulls = [c for c in cells.values() if c["true"] == 0]
    if nulls and "reject_ri" in nulls[0]:
        res["ri_size_ok"] = all(in_band(c["reject_ri"], 0.04, 0.06, 0.05, c["R"])
                                for c in nulls)
        res["ri_size_strict"] = all(0.04 <= c["reject_ri"] <= 0.06 for c in nulls)
    if nulls:
        res["mde"] = (Z975 + Z80) * float(np.mean([c["mean_se"] for c in nulls]))
        res["mde_mcsd"] = (Z975 + Z80) * float(np.mean([c["sd_beta"] for c in nulls]))
        res["mde_over_delta"] = res["mde"] / delta
    at = [c["reject"] for c in cells.values()
          if np.isclose(abs(c["true"]), delta) and "reject" in c]
    if at:
        res["power_at_delta"] = float(np.mean(at))
    return res


def rm_summary(rm: pd.DataFrame, mc: pd.DataFrame, truth: float = 0.0) -> pd.DataFrame:
    """Check 3: coverage of the true average post effect by the relative-magnitudes intervals at
    each M-bar, and the share of replications the section 8 gate words 'descriptive'."""
    out = []
    for mb, g in rm.groupby("Mbar"):
        cov = ((g.lb <= truth) & (truth <= g.ub)).mean()
        out.append({"Mbar": mb, "cover": float(cov), "n": len(g),
                    "share_na": float(g.lb.isna().mean()),
                    "share_grid_edge": float(g.edge.fillna(False).astype(bool).mean())
                    if "edge" in g else float("nan")})
    res = pd.DataFrame(out)
    m1 = rm[np.isclose(rm.Mbar, 1.0)].set_index("rep")
    gate = [est.pretrend_gate(p, m1.lb.get(r, np.nan), m1.ub.get(r, np.nan))
            for r, p in zip(mc.rep, mc.wald_pre_p, strict=True)]
    res.attrs["share_descriptive"] = float(np.mean(np.array(gate) == "descriptive"))
    res.attrs["wald_reject"] = float((mc.wald_pre_p < 0.05).mean())
    return res


def rm_chunk(es_file: str, chunk: int, of: int) -> Path:
    """Rambachan-Roth intervals (R HonestDiD) for chunk `chunk` of `of` of an event-study
    replication file (mc_<part>_...es.parquet), written next to it (check 3; the H1 batch is
    split over cores this way)."""
    f = Path(es_file)
    es = pd.read_parquet(f)
    part = es.iloc[chunk::of]
    out = f.with_name(f.name.replace(".es.parquet", f".rm{chunk}of{of}.csv"))
    est.rm_intervals(part, out_csv=out)
    return out


def summarize() -> dict:
    """Read every replication file in OUT and write summary.json to the dry-run directory
    (run by the author's scheduled job after the Monte Carlo)."""
    out: dict = {}
    files = sorted(OUT.glob("mc_*.parquet"))
    frames = {}
    for f in files:
        if f.name.endswith(".es.parquet"):
            continue
        frames[f.stem[3:]] = pd.read_parquet(f)
    groups: dict = {}
    for k, v in frames.items():
        part = k.split("_")[0]
        if part == "s1":
            v = v.drop(columns=[c for c in ("beta", "se", "p", "lo95", "hi95", "lo90", "hi90")
                                if c in v]).rename(columns=lambda c: c[3:] if c.startswith(
                                    "s1_") and c[3:] in ("beta", "se", "p", "lo95", "hi95",
                                                         "lo90", "hi90") else c)
            v = v.rename(columns={"s1_p_ri": "p_ri_group"})
        if part == "rate":
            v = v.rename(columns={"se_boot": "se"})
        groups.setdefault(part, {})[k] = v
    ri = {"h1": "p_ri", "h2": "p_ri", "h3": "p_ri", "s1": "p_ri_group"}
    dk = {"h1": "h1", "h2": "h2", "h3": "h3", "s1": "s1", "s2": "s2", "rate": "h1"}
    for part, fr in groups.items():
        if part not in dk:
            continue                     # event-study parts: check 3, rm_summary
        cells = {k: mc_summary(v, DELTA[dk[part]], p_col="p_wild" if part == "s2" else "p",
                               ri_col=ri.get(part)) for k, v in fr.items()}
        out[part] = {"cells": cells, "checks": pass_checks(cells, DELTA[dk[part]])}
    # Check 3: relative-magnitudes coverage and the gate, per event-study cell.
    for k, v in frames.items():
        part = k.split("_")[0]
        rms = sorted(OUT.glob(f"mc_{k}.rm*of*.csv"))
        if part.endswith("es") and rms:
            rm = pd.concat([pd.read_csv(r) for r in rms])
            res = rm_summary(rm, v)
            out.setdefault("check3", {})[k] = {"coverage": res.to_dict("records"), **res.attrs}
    REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / "summary.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    return out


# ============================================================================ timing


def time_parts(reps: int = 2, parts: list[str] | None = None) -> dict:
    """Seconds per replication of each part on this core (setup timed separately), peak memory,
    and the projection of the full design (design.md) on 1 and 6 cores."""
    parts = parts or ["h2", "h2es", "s1", "h3", "h3es", "s2", "rate", "h1", "h1es"]
    rng = np.random.default_rng(0)
    out: dict = {"reps": reps, "parts": {}}
    acs = None

    def acs_setup():
        nonlocal acs
        if acs is None:
            t = time.time()
            acs = ACSSetup()
            out["acs_setup_sec"] = round(time.time() - t, 1)
        return acs

    for part in parts:
        t = time.time()
        rec: dict = {}
        if part in ("h2", "h2es", "s1"):
            S = acs_setup()
            rec["setup_sec"] = 0.0
            fn = {"h2": lambda S=S: h2_rep(S, DELTA["h2"], rng, sdr=True),
                  "h2es": lambda S=S: h2_rep(S, 0.0, rng, sdr=False, es=True),
                  "s1": lambda S=S: h2_rep(S, 0.0, rng, sdr=False, beta_s1=0.1,
                                           s1_fit=True)}[part]
        elif part in ("h3", "h3es"):
            S = acs_setup()
            t1 = time.time()
            if part == "h3":
                S.build_h3(unweighted=True, sdr=80)
            else:
                S.build_h3(es=True)
            rec["setup_sec"] = round(time.time() - t1, 1)
            fn = {"h3": lambda S=S: h3_rep(S, DELTA["h3"], rng, rif=True),
                  "h3es": lambda S=S: h3_rep(S, 0.0, rng, es=True, rif=False)}[part]
        elif part == "s2":
            S2 = S2Setup()
            rec["setup_sec"] = round(time.time() - t, 1)
            fn = lambda S2=S2: s2_rep(S2, 0.0, rng)
        elif part == "rate":
            L = sim.rate_layout(LAYOUT_SEED)
            rec["setup_sec"] = round(time.time() - t, 1)
            t1 = time.time()
            rate_rep(L, 0.0, rng, 199)
            rec["sec_per_rep"] = round(time.time() - t1, 2)     # one replication, B = 199
            rec["peak_rss_gb"] = round(peak_rss_gb(), 2)
            out["parts"][part] = rec
            print(part, rec, flush=True)
            continue
        elif part in ("h1", "h1es"):
            H = H1Setup()
            rec["setup_sec"] = round(time.time() - t, 1)
            rec["layout"] = H.lay.meta
            fn = {"h1": lambda H=H: h1_rep(H, DELTA["h1"], 3.0, rng),
                  "h1es": lambda H=H: h1_rep(H, 0.0, 1.0, rng, es=True)}[part]
        fn()     # warm-up (numba compilation) not counted
        t1 = time.time()
        last = None
        for _ in range(reps):
            last = fn()
        rec["sec_per_rep"] = round((time.time() - t1) / reps, 2)
        rec["peak_rss_gb"] = round(peak_rss_gb(), 2)
        rec["last"] = {k: (round(v, 4) if isinstance(v, float) else v)
                       for k, v in (last[0] if isinstance(last, tuple) else last).items()
                       if isinstance(v, (float, int))}
        out["parts"][part] = rec
        print(part, {k: v for k, v in rec.items() if k != "last"}, flush=True)
    return out


# ============================================================================ CLI


def main(argv: list[str] | None = None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == "pytest":
        g = guard(1)
        print("guard:", g, flush=True)
        start_mem_watchdog()
        single_thread()
        import pytest
        sys.exit(pytest.main(argv[1:]))
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("time")
    t.add_argument("--reps", type=int, default=2)
    t.add_argument("--parts", default=None)
    t.add_argument("--out", default=None)
    m = sub.add_parser("mc")
    m.add_argument("--part", choices=PARTS, required=True)
    m.add_argument("--scenario", choices=list(SCENARIOS), required=True)
    m.add_argument("--seed", type=int, required=True)
    m.add_argument("--reps", type=int, required=True)
    m.add_argument("--phi", type=float, default=1.0)
    m.add_argument("--B-rate", type=int, default=199)
    m.add_argument("--pretrend", type=float, default=0.0)
    sub.add_parser("summarize")
    sub.add_parser("prepare")
    rmp = sub.add_parser("rm")
    rmp.add_argument("--file", required=True)
    rmp.add_argument("--chunk", type=int, default=0)
    rmp.add_argument("--of", type=int, default=1)
    lk = sub.add_parser("looks")
    lk.add_argument("--reps", type=int, default=40)
    lk.add_argument("--seed", type=int, default=15)
    a = ap.parse_args(argv)
    g = guard(1)
    print("guard:", g, flush=True)
    start_mem_watchdog()
    single_thread()
    if a.cmd == "time":
        res = time_parts(a.reps, a.parts.split(",") if a.parts else None)
        res["guard"] = g
        if a.out:
            Path(a.out).write_text(json.dumps(res, indent=1, default=str) + "\n")
        print(json.dumps(res, indent=1, default=str))
    elif a.cmd == "mc":
        mc(a.part, a.scenario, a.reps, a.seed, a.phi, a.B_rate, a.pretrend)
    elif a.cmd == "rm":
        print(rm_chunk(a.file, a.chunk, a.of), flush=True)
    elif a.cmd == "prepare":
        t = time.time()
        ACSSetup().build_h3(sdr=80)
        print(f"H3 SDR operators cached in {OUT} in {time.time() - t:.0f}s; peak RSS "
              f"{peak_rss_gb():.1f} GB", flush=True)
    elif a.cmd == "looks":
        looks(a.reps, a.seed)
    elif a.cmd == "summarize":
        print(json.dumps(summarize(), indent=1, default=float)[:5000])


if __name__ == "__main__":
    main()
