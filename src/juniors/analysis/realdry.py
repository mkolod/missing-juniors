"""Paper 4 dry run on the REAL layout (preregistration section 0.1 step 3, section 12 precision;
section 13 checks 1, 2 and 5 re-run on the real cells). Simulated outcomes only.

What is real: the QWI state x bridged NAICS unit x age x quarter grid of R2026Q3 and its pattern of
missing cells (status flags; AK and MI end before the post window), the J2J state x sector grid,
the 475 OCC2010 cells with their real exposure and major groups, the real industry and sector
exposure (OEWS May 2019 staffing), the software units (OCC2010 1010, 1020; NAICS 5415, 5132), and
the ACS sample persons per occupation and band (persons with an occupation code; the mean over the
12 years, so no change over time enters). What is simulated: every outcome and every cell size
other than those counts (p4_sim's parameters, unchanged from the first dry run).

Scenarios: beta in {0, +Delta} for H1 (phi 1 and 3), H2, H3 and S2; replications 200 (H1, S2) and
500 (H2, H3), as section 13. Statistics and pass criteria: p4_dryrun.mc_summary / pass_checks
(bias, 95% coverage, RI size, MDE at 80% power from the mean SE at beta = 0, power at Delta), S1's
matched test size and inverted-interval coverage at beta = 0. The event-study, Rambachan-Roth,
pre-test and check-4 parts are not re-run here (see docs/decisions.md 2026-11-05).

Commands: python -m ailabor.analysis.p4_realdry time | mc --part P --scenario S [--phi F]
          [--reps N] [--chunk i --of n] | summarize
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
from ailabor.analysis import p4_load as L
from ailabor.analysis import p4_sim as sim

OUT = L.INTERIM / "realdry"
REPORT = L.io.ROOT / "papers" / "p4_missing_juniors" / "analysis" / "dryrun" / "real_layout"
SEED = 4800
REPS = {"h1": 200, "h2": 500, "h3": 500, "s2": 200}
M_MATCH = 20


# ============================================================================ real layouts


def _panel_from_grid(seed: int, cells: pd.DataFrame, E_unit: np.ndarray, params: dict,
                     suppressed: np.ndarray) -> sim.PanelLayout:
    """sim.panel_layout on a given grid (state, unit, age, t) with a given missing pattern."""
    rng = np.random.default_rng([seed, 402])
    s, u, a, t = (cells[k].to_numpy() for k in ("state", "unit", "age", "t"))
    n_s, n_u = int(s.max()) + 1, len(E_unit)
    s_eff = rng.normal(0, params["state_sd"], n_s)
    u_eff = rng.normal(0, params.get("ind_sd", params.get("sector_sd")), n_u)
    su = s_eff[:, None] + u_eff[None, :] + rng.normal(0, params["cell_sd"], (n_s, n_u))
    su += np.log(params["junior_median"]) - np.median(su)
    ratio = np.log(params["senior_ratio"]) + rng.normal(0, params["senior_ratio_sd"], n_u)
    T = np.sort(np.unique(t))
    tix = np.searchsorted(T, t)
    nt = len(T)
    q = t % 4
    base = su[s, u] + np.where(a == 0, ratio[u], 0.0)
    base = (base + rng.normal(0, params["season_sd"], (n_s, n_u, 2, 4))[s, u, a, q]
            + rng.normal(0, params["sat_sd"], (n_s, 2, nt))[s, a, tix]
            + rng.normal(0, params["sit_sd"], (n_s, n_u, nt))[s, u, tix])
    year = t // 4
    years = np.unique(year)
    keys = {"iay": (u * 2 + a) * len(years) + np.searchsorted(years, year),
            "n_iay": n_u * 2 * len(years), "iat": (u * 2 + a) * nt + tix, "n_iat": n_u * 2 * nt}
    c2 = cells.drop(columns=[k for k in ("y",) if k in cells]).copy()
    meta = {"n_cells": len(c2), "n_suppressed": int(suppressed.sum()),
            "share_suppressed_junior": float(suppressed[a == 1].mean()), "n_units": int(n_u),
            "n_states": int(n_s), "n_quarters": int(nt)}
    return sim.PanelLayout(c2, E_unit, base, keys, dict(params), suppressed, meta)


class RealH1:
    def __init__(self, seed: int = SEED):
        c = L.cfg()
        self.c = c
        ex = L.exposure_occ(c)
        st = L.oews_staffing(c, ex)
        E = pd.Series(st["E"], index=st["units"])
        f = L.qwi_frame(c, "f", sexes=(0, 1, 2))
        f = f[f.sex == 0]
        qs = sorted(L.qrange(*c["windows"]["qwi_pre"]) + L.qrange(*c["windows"]["qwi_post"]))
        cells = L.panel_cells(c, f, "HirN", lambda i: L.unit_of(i, "22"), E, c["bands"]["qwi"],
                              "junior", "senior", qs)
        self.units = cells.attrs["units"]
        Eu = E.reindex(self.units).to_numpy()
        self.lay = _panel_from_grid(seed, cells, Eu, sim.QWI, cells.y.isna().to_numpy())
        cc = self.lay.cells
        self.codes = [cc[k].to_numpy() for k in dr.H1_FE]
        self.unit = cc.unit.to_numpy()
        self.D = cc.jpost.to_numpy()
        self.software = np.array([self.units.index(u) for u in c["software"]["qwi_main_naics"]])
        size = pd.Series(np.exp(self.lay.base_log_mu)).where(
            (cc.age == 1).to_numpy() & (cc.year == 2019).to_numpy() & ~self.lay.suppressed
        ).groupby(cc.unit.to_numpy()).sum().reindex(range(len(Eu))).fillna(0).to_numpy()
        self.pools = est.matched_pools(np.maximum(size, 1e-9), self.software, M_MATCH)
        self.meta = {**self.lay.meta, "sd_E": float(np.std(Eu)),
                     "software_units": [self.units[i] for i in self.software]}


def h1_rep(S: RealH1, beta: float, phi: float, rng: np.random.Generator) -> dict:
    y = sim.panel_outcome(S.lay, beta, rng, phi=phi)
    d = S.lay.cells.assign(y=y)
    t0 = time.time()
    r = {k: v for k, v in est.ppml(d, "y", ["x"], dr.H1_FE, "unit").items()
         if k not in ("coef", "vcov", "model")}
    pos, mu0 = est.ppml_restricted(d, "y", dr.H1_FE)
    ck = [k[pos] for k in S.codes]
    s, h = est.onestep_units(y[pos], mu0, S.D[pos], S.unit[pos], [ck[0], ck[2]],
                             G=len(S.lay.E_unit))
    ri = est.ri_permutation(S.lay.E_unit, s, h, dr.B_RI, rng)
    g = est.ri_group_matched(s, h, S.software, S.pools, dr.B_RI, rng)
    lo, hi = est.ri_group_interval(g["b_group"], g["placebo"], 0.05)
    r.update({"b_onestep": ri["b_onestep"], "p_ri": ri["p_ri"], "s1_b": g["b_group"],
              "s1_p": g["p_ri"], "s1_lo95": lo, "s1_hi95": hi, "sec": time.time() - t0})
    return r


class RealACS:
    def __init__(self, seed: int = SEED, h3: bool = False):
        c = L.cfg()
        ex = L.exposure_occ(c)
        rng = np.random.default_rng([seed, 404])
        n_occ = len(ex)
        cnt = pd.read_parquet(L.INTERIM / "acs_sample_counts.parquet")
        occ_ix = pd.Series(np.arange(n_occ), index=ex.occ2010.to_numpy())
        cnt["occ"] = cnt.occ2010.map(occ_ix)
        m = cnt.groupby(["occ", "band"]).n.mean().unstack("band").reindex(range(n_occ))
        nj = m["junior"].fillna(0.5).clip(lower=0.5).to_numpy()
        ns = m["senior"].fillna(0.5).clip(lower=0.5).to_numpy()
        p = sim.ACS
        years = sim.ACS_PRE + sim.ACS_POST
        size, ratio = np.log(nj), np.log(ns / nj)
        ft = np.column_stack([
            1 / (1 + np.exp(-(np.log(p["ftfy_senior"] / (1 - p["ftfy_senior"]))
                              + rng.normal(0, p["ftfy_sd"], n_occ)))),
            1 / (1 + np.exp(-(np.log(p["ftfy_junior"] / (1 - p["ftfy_junior"]))
                              + rng.normal(0, p["ftfy_sd"], n_occ))))])
        educ_p = rng.dirichlet(np.ones(sim.N_EDUC) * 2, n_occ)
        major = pd.factorize(ex.major)[0]
        e = ex.e.to_numpy()
        occ = pd.DataFrame({"e": e, "log_size": size, "ratio": ratio, "ftfy_senior": ft[:, 0],
                            "ftfy_junior": ft[:, 1], "major": major})
        o, a, y = (x.ravel() for x in np.meshgrid(np.arange(n_occ), np.array([1, 0]),
                                                  np.array(years), indexing="ij"))
        ny = len(years)
        yix = np.searchsorted(years, y)
        base = (size[o] + np.where(a == 0, ratio[o], 0.0) - np.log(p["sample_frac"])
                + rng.normal(0, p["oa_sd"], (n_occ, 2))[o, a]
                + rng.normal(0, p["ay_sd"], (2, ny))[a, yix]
                + rng.normal(0, p["oy_sd"], (n_occ, ny))[o, yix])
        cells = pd.DataFrame({"occ": o, "age": a, "year": y, "post": (y >= 2023).astype(np.int8)})
        cells["e"] = e[o]
        cells["x"] = cells.e * cells.post * cells.age
        cells["jpost"] = (cells.post * cells.age).astype(float)
        cells["fe_oa"], cells["fe_ay"], cells["fe_oy"] = o * 2 + a, a * ny + yix, o * ny + yix
        expo = sim.Exposure(e, ex.w.fillna(0).to_numpy() / ex.w.sum(), major, np.zeros((1, n_occ)),
                            np.zeros(1), np.ones(1))
        sw = np.array([int(np.flatnonzero(ex.occ2010 == k)[0])
                       for k in c["software"]["acs_main_occ2010"]])
        self.lay = sim.ACSLayout(occ, years, cells, base, expo, sw, np.array([], int))
        self.lay.occ["educ_p"] = list(educ_p)
        self.e = e
        self.codes = [cells[k].to_numpy() for k in dr.H2_FE]
        self.unit = cells.occ.to_numpy()
        self.D = cells.jpost.to_numpy()
        self.pools = est.matched_pools(nj, sw, M_MATCH)
        self.meta = {"n_occ": n_occ, "median_junior_sample": float(np.median(nj)),
                     "median_senior_sample": float(np.median(ns)),
                     "software_occ2010": c["software"]["acs_main_occ2010"]}
        if h3:
            self.pers = sim.acs_outcome(self.lay, 0.0, 0.0, np.random.default_rng([seed, 601]),
                                        replicates=0).persons
            Z, names, nested, cl, w = est.h3_design(self.pers, ["x"])
            self.h3 = est.NestedFEWLS(Z, names, 1, nested, cl, w)
            del Z
            self.meta["h3_persons"] = len(self.pers)


def h2_rep(S: RealACS, beta: float, rng: np.random.Generator) -> dict:
    drw = sim.acs_outcome(S.lay, beta, 0.0, rng, replicates=0, persons=False)
    d = S.lay.cells.assign(N=drw.N)
    t0 = time.time()
    r = {k: v for k, v in est.ppml(d, "N", ["x"], dr.H2_FE, "occ").items()
         if k not in ("coef", "vcov", "model")}
    pos, mu0 = est.ppml_restricted(d, "N", dr.H2_FE)
    ck = [k[pos] for k in S.codes]
    s, h = est.onestep_units(drw.N[pos], mu0, S.D[pos], S.unit[pos], [ck[0], ck[2]], G=len(S.e))
    ri = est.ri_permutation(S.e, s, h, dr.B_RI, rng)
    g = est.ri_group_matched(s, h, S.lay.software, S.pools, dr.B_RI, rng)
    lo, hi = est.ri_group_interval(g["b_group"], g["placebo"], 0.05)
    r.update({"b_onestep": ri["b_onestep"], "p_ri": ri["p_ri"], "s1_b": g["b_group"],
              "s1_p": g["p_ri"], "s1_lo95": lo, "s1_hi95": hi, "sec": time.time() - t0})
    return r


def h3_rep(S: RealACS, beta: float, rng: np.random.Generator) -> dict:
    p = S.pers
    y = sim.h3_outcome(p, len(S.lay.cells), beta, rng)
    t0 = time.time()
    r = S.h3.tidy(S.h3.fit(y))
    yt = est.partial_out(y, S.h3.nested, S.h3.w)[:, 0]
    fitted = S.h3.restricted_fitted(yt)
    s, h = est.onestep_units(yt, fitted, p.age.to_numpy() * p.post.to_numpy().astype(float),
                             p.occ.to_numpy(), S.h3.nested, w=S.h3.w, linear=True, G=len(S.e))
    ri = est.ri_permutation(S.e, s, h, dr.B_RI, rng)
    g = est.ri_group_matched(s, h, S.lay.software, S.pools, dr.B_RI, rng)
    lo, hi = est.ri_group_interval(g["b_group"], g["placebo"], 0.05)
    r.update({"b_onestep": ri["b_onestep"], "p_ri": ri["p_ri"], "s1_b": g["b_group"],
              "s1_p": g["p_ri"], "s1_lo95": lo, "s1_hi95": hi, "sec": time.time() - t0})
    return r


class RealS2:
    def __init__(self, seed: int = SEED):
        c = L.cfg()
        ex = L.exposure_occ(c)
        st = L.oews_staffing(c, ex)
        E = L.sector_exposure(c, st)
        f = L.j2j_frame(c)
        qs = sorted(L.qrange(*c["windows"]["qwi_pre"]) + L.qrange("2023Q1", "2025Q3"))
        cells = L.panel_cells(c, f, "J2JHire", lambda s: s if s in E.index else None, E,
                              c["bands"]["j2j"], "junior", "senior", qs)
        Eu = E.reindex(cells.attrs["units"]).to_numpy()
        self.lay = _panel_from_grid(seed, cells, Eu, sim.J2J, cells.y.isna().to_numpy())
        self.codes = [self.lay.cells[k].to_numpy() for k in dr.H1_FE]
        self.meta = {**self.lay.meta, "sd_E_sector": float(np.std(Eu))}


def s2_rep(S: RealS2, beta: float, rng: np.random.Generator) -> dict:
    y = sim.panel_outcome(S.lay, beta, rng)
    d = S.lay.cells.assign(y=y)
    t0 = time.time()
    r = {k: v for k, v in est.ppml(d, "y", ["x"], dr.H1_FE, "unit").items()
         if k not in ("coef", "vcov", "model")}
    pos, mu0 = est.ppml_restricted(d, "y", dr.H1_FE)
    ck = [k[pos] for k in S.codes]
    xt = est.partial_out(d.x.to_numpy()[pos], ck, mu0)[:, 0]
    wb = est.score_wild_bootstrap(xt, y[pos] - mu0, d.unit.to_numpy()[pos], dr.B_WILD, rng)
    r.update({"p_wild": wb["p_wild"], "sec": time.time() - t0})
    return r


# ============================================================================ wild-bootstrap diagnostic


def wild_rep(S, part: str, beta: float, phi: float, i: int, scenario: str) -> dict:
    """Diagnostic for the author (fixed 2026-11-05 before it was run, after the real-layout dry run
    found the CR1 test of H1 and H2 liberal): the restricted wild score bootstrap p-value (Kline-
    Santos, Webb weights, B = 999, clusters = units; the PPML test already used for S2 and the
    pre-tests) on the SAME simulated outcomes as the stored replication i (the outcome is the first
    draw of its stream). Criterion: size in [0.04, 0.06] at beta = 0 under the 2-MCSE rule; power
    at +Delta reported. No setting is chosen by this; the choice of a test of record is the
    author's."""
    rng = np.random.default_rng([SEED, PARTS.index(part), list(SCEN).index(scenario),
                                 int(phi * 10), i])
    if part == "h1":
        y = sim.panel_outcome(S.lay, beta, rng, phi=phi)
        d = S.lay.cells.assign(y=y)
        fe, ycol, cl = dr.H1_FE, "y", "unit"
        codes_all = S.codes
    else:
        y = sim.acs_outcome(S.lay, beta, 0.0, rng, replicates=0, persons=False).N
        d = S.lay.cells.assign(N=y)
        fe, ycol, cl = dr.H2_FE, "N", "occ"
        codes_all = S.codes
    t0 = time.time()
    pos, mu0 = est.ppml_restricted(d, ycol, fe)
    ck = [k[pos] for k in codes_all]
    xt = est.partial_out(d.x.to_numpy()[pos], ck, mu0)[:, 0]
    wb = est.score_wild_bootstrap(xt, y[pos] - mu0, d[cl].to_numpy()[pos], dr.B_WILD,
                                  np.random.default_rng([SEED, 99, i, int(phi * 10)]))
    return {"rep": i, "true": beta, "p_wild": wb["p_wild"], "t_score": wb["t_score"],
            "sec": time.time() - t0}


def wild(part: str, scenario: str, phi: float, reps: int, chunk: int = 0, of: int = 1) -> Path:
    dr.start_mem_watchdog()
    dr.single_thread()
    S = RealH1() if part == "h1" else RealACS()
    beta = SCEN[scenario] * DELTA[part]
    rows = [wild_rep(S, part, beta, phi, i, scenario) for i in range(reps) if i % of == chunk]
    path = OUT / f"wild_{part}_{scenario}_phi{phi:g}_{chunk}of{of}.parquet"
    pd.DataFrame(rows).to_parquet(path)
    return path


# ============================================================================ driver


DELTA = dr.DELTA
SCEN = {"null": 0.0, "plus": 1.0}
PARTS = ["h1", "h2", "h3", "s2"]


def mc(part: str, scenario: str, reps: int, phi: float = 1.0, chunk: int = 0, of: int = 1
       ) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    if dr.mem_available_gb() < dr.MIN_MEM_GB:
        raise SystemExit("MemAvailable below 40 GB")
    dr.start_mem_watchdog()
    dr.single_thread()
    beta = SCEN[scenario] * DELTA[part]
    S = {"h1": RealH1, "h2": RealACS, "h3": lambda: RealACS(h3=True), "s2": RealS2}[part]()
    rows = []
    t0 = time.time()
    path = OUT / f"{part}_{scenario}_phi{phi:g}_{chunk}of{of}.parquet"
    for i in range(reps):
        if i % of != chunk:
            continue
        rng = np.random.default_rng([SEED, PARTS.index(part), list(SCEN).index(scenario),
                                     int(phi * 10), i])
        if part == "h1":
            r = h1_rep(S, beta, phi, rng)
        elif part == "h2":
            r = h2_rep(S, beta, rng)
        elif part == "h3":
            r = h3_rep(S, beta, rng)
        else:
            r = s2_rep(S, beta, rng)
        rows.append({"rep": i, "true": beta, **r})
        if len(rows) % 10 == 0:
            pd.DataFrame(rows).to_parquet(path)
            print(f"{part} {scenario} phi{phi:g} {len(rows)} reps {time.time() - t0:.0f}s "
                  f"mem {dr.mem_available_gb():.0f}GB", flush=True)
    pd.DataFrame(rows).to_parquet(path)
    (OUT / f"meta_{part}.json").write_text(json.dumps(S.meta, indent=1, default=float))
    return path


def summarize() -> dict:
    out: dict = {"layout": {}, "cells": {}, "checks": {}}
    frames: dict = {}
    for f in sorted(OUT.glob("*of*.parquet")):
        if f.name.startswith("wild_"):
            continue
        part, scen, phi = f.stem.split("_")[:3]
        frames.setdefault((part, phi), {}).setdefault(scen, []).append(pd.read_parquet(f))
    for (part, phi), sc in frames.items():
        cells = {}
        for scen, fl in sc.items():
            d = pd.concat(fl).sort_values("rep")
            p_col = "p_wild" if part == "s2" else "p"
            cells[scen] = dr.mc_summary(d, DELTA[part], p_col=p_col,
                                        ri_col=None if part == "s2" else "p_ri")
            if part != "s2" and scen == "null":
                R = len(d)
                sz = float((d.s1_p < 0.05).mean())
                cov = float(((d.s1_lo95 <= 0) & (0 <= d.s1_hi95)).mean())
                cells[scen]["s1_size"] = sz
                cells[scen]["s1_size_ok"] = dr.in_band(sz, 0.04, 0.06, 0.05, R)
                cells[scen]["s1_cover95"] = cov
                cells[scen]["s1_cover_ok"] = dr.in_band(cov, 0.93, 0.97, 0.95, R)
                cells[scen]["s1_mde"] = float((est.Z95 + 0.8416) * np.std(d.s1_b, ddof=1))
            cells[scen]["sec_per_rep"] = float(d.sec.mean())
        key = f"{part}_{phi}"
        out["cells"][key] = cells
        out["checks"][key] = dr.pass_checks(cells, DELTA[part])
    wl: dict = {}
    for f in sorted(OUT.glob("wild_*.parquet")):
        _, part, scen, phi = f.stem.split("_")[:4]
        wl.setdefault(f"{part}_{phi}_{scen}", []).append(pd.read_parquet(f))
    for k, fl in wl.items():
        d = pd.concat(fl)
        r = float((d.p_wild < 0.05).mean())
        out.setdefault("wild_diagnostic", {})[k] = {
            "R": len(d), "reject": r, "mcse": float(np.sqrt(r * (1 - r) / len(d))),
            "size_ok_2mcse": dr.in_band(r, 0.04, 0.06, 0.05, len(d)) if "null" in k else None}
    for f in OUT.glob("meta_*.json"):
        out["layout"][f.stem[5:]] = json.loads(f.read_text())
    REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / "summary.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    return out


def time_parts(reps: int = 2) -> dict:
    dr.single_thread()
    res = {}
    for part, cls in (("h1", RealH1), ("h2", RealACS), ("h3", lambda: RealACS(h3=True)),
                      ("s2", RealS2)):
        t0 = time.time()
        S = cls()
        setup = time.time() - t0
        rng = np.random.default_rng(0)
        t0 = time.time()
        for _ in range(reps):
            {"h1": lambda: h1_rep(S, 0.0, 1.0, rng), "h2": lambda: h2_rep(S, 0.0, rng),
             "h3": lambda: h3_rep(S, 0.0, rng), "s2": lambda: s2_rep(S, 0.0, rng)}[part]()
        res[part] = {"setup_s": round(setup, 1), "sec_per_rep": round((time.time() - t0) / reps, 2),
                     "peak_rss_gb": round(dr.peak_rss_gb(), 2), "meta": S.meta}
        print(part, res[part], flush=True)
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["time", "mc", "wild", "summarize"])
    ap.add_argument("--part")
    ap.add_argument("--scenario", default="null")
    ap.add_argument("--phi", type=float, default=1.0)
    ap.add_argument("--reps", type=int)
    ap.add_argument("--chunk", type=int, default=0)
    ap.add_argument("--of", type=int, default=1)
    a = ap.parse_args()
    if a.cmd == "time":
        r = time_parts()
        REPORT.mkdir(parents=True, exist_ok=True)
        (REPORT / "timing.json").write_text(json.dumps(r, indent=1, default=float) + "\n")
    elif a.cmd == "wild":
        wild(a.part, a.scenario, a.phi, a.reps or REPS[a.part], a.chunk, a.of)
    elif a.cmd == "mc":
        mc(a.part, a.scenario, a.reps or REPS[a.part], a.phi, a.chunk, a.of)
    else:
        print(json.dumps(summarize()["checks"], indent=1, default=float))


if __name__ == "__main__":
    main()
