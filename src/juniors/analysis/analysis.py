"""Paper 4: every pre-specified estimate of preregistration/p4_missing_juniors.md (sections 2, 6-11,
17), as one function of an input bundle.

`build_inputs(c, mode)` assembles the bundle from p4_load: mode "real" after the tag only
(p4_load refuses otherwise), mode "synthetic" for the shape check (section 13 check 7): the real
files' shapes, codes, flags and missingness with every outcome column redrawn. `run_all(inp, c)`
returns a nested dict of results (findings.yaml via p4_run). `shape_check()` runs the whole
pipeline once on synthetic outcomes with small resampling counts and prints only timings, cell
counts and code-path errors, never an estimate.

Estimators are those of p4_estimators (validated in tests/estimators/test_p4_*); the dry run
(p4_dryrun, p4_fix) fixed every choice that this module repeats on the real cells.
"""
from __future__ import annotations

import time
import traceback

import numpy as np
import pandas as pd

from ailabor.analysis import p4_estimators as est
from ailabor.analysis import p4_load as L

H1_FE = ["fe_siaq", "fe_sat", "fe_sit"]
H2_FE = ["fe_oa", "fe_ay", "fe_oy"]
TIDY = ("beta", "se", "p", "lo95", "hi95", "lo90", "hi90", "n_obs")


def tidy(m: dict) -> dict:
    return {k: m[k] for k in TIDY if k in m}


def _rng(c: dict, *k) -> np.random.Generator:
    """Reproducible stream per estimate: the config seed and the stage names (crc32)."""
    import zlib
    return np.random.default_rng([c["inference"]["seed"], *[zlib.crc32(x.encode())
                                                             if isinstance(x, str) else x
                                                             for x in k]])


def _safe(fn, *a, **k) -> dict:
    """Every pre-specified estimate is attempted; an estimation failure is recorded with its
    message (reported as such, never dropped)."""
    try:
        return fn(*a, **k)
    except Exception as e:  # noqa: BLE001
        return {"error": f"{type(e).__name__}: {e}", "trace": traceback.format_exc()[-1500:]}


# ============================================================================ inputs


def build_inputs(c: dict, mode: str = "synthetic", acs_years: list[int] | None = None) -> dict:
    """The input bundle. mode 'real' (after the tag) or 'synthetic' (shape check)."""
    real, syn = mode == "real", mode == "synthetic"
    if not (real or syn):
        raise ValueError(mode)
    if real:
        L.require_frozen("build_inputs")
    ex = L.exposure_occ(c)
    st = L.oews_staffing(c, ex)
    E_u = pd.Series(st["E"], index=st["units"])
    inp = {"mode": mode, "ex": ex, "st": st, "E_unit": E_u}
    vals = L.QWI_VALUES
    inp["qwi"] = L.qwi_frame(c, "f", values=vals, real=real, synthetic=syn, sexes=(0, 1, 2))
    inp["qwi_fa"] = L.qwi_frame(c, "fa", values=["HirN"], real=real, synthetic=syn,
                                ages=["A03", "A05", "A06"])
    inp["qwi_fs"] = L.qwi_frame(c, "fs", values=["HirN"], real=real, synthetic=syn,
                                ages=["A03", "A05", "A06"])
    inp["j2j"] = L.j2j_frame(c, real=real, synthetic=syn)
    inp["E_sector"] = L.sector_exposure(c, st)
    inp["cpi"] = L.cpi_annual()
    inp["yield"] = L.yield_quarterly()
    years = acs_years or c["pins"]["acs_years"]
    inp["acs"] = build_acs(c, years, real, syn, ex)
    inp["cps"] = L.cps_monthly(c, real=real, synthetic=syn)
    return inp


def _race(d: pd.DataFrame) -> pd.Series:
    r = np.select([d.HISP > 1, d.RAC1P == 1, d.RAC1P == 2, d.RAC1P == 6], [0, 1, 2, 3], 4)
    return pd.Series(r, index=d.index)


def build_acs(c: dict, years: list[int], real: bool, syn: bool, ex: pd.DataFrame) -> dict:
    """Per year: the H2 person sample (employed civilians 22-64 not in group quarters, OCC2010
    with exposure), replicate cell sums for the SDR SEs of H2 and M1, and the H3 person sample with
    replicate weights. Section 3.2."""
    a = c["acs"]
    occ_ix = pd.Series(np.arange(len(ex)), index=ex.occ2010.to_numpy())
    cpi = L.cpi_annual()
    cpi21 = cpi.loc[a["cpi_base_year"]]
    h2, h3, reps, allp = [], [], [], []
    R = a["replicates"]
    rcols = [f"PWGTP{r}" for r in range(1, R + 1)]
    for y in years:
        d = L.acs_persons(c, y, real=real, synthetic=syn, replicates=True)
        d = d[d.occ2010.notna()].copy()
        d["occ"] = d.occ2010.astype(int).map(occ_ix)
        emp = d.ESR.isin(a["employed_esr"])
        mil = d.occp.astype(float).between(*a["military_occp"])
        keep = emp & ~mil & d.occ.notna()
        # every person 22-64 (employment rate beside H2, section 11) - weights and status only
        allp.append(pd.DataFrame({"year": y, "AGEP": d.AGEP, "w": d.PWGTP, "emp": emp}))
        s = d[keep].copy()
        s["occ"] = s.occ.astype(int)
        s["educ"] = L.schl_group(s.SCHL, c)
        s["yschool"] = L.years_school(s.SCHL, c)
        s["race"] = _race(s)
        s["state"] = s.ST.astype(int)
        s["nativity"] = s.NATIVITY.astype(int)
        s["naics4"] = s.NAICSP.astype("string").str[:4]
        s["wage21"] = s.WAGP * s.ADJINC / 1e6 * cpi21 / cpi.loc[y]
        rep_cells = s.groupby(["occ", "AGEP"])[rcols].sum()
        reps.append(rep_cells.assign(year=y))
        full_year = (s.WKW == a["full_year_wkw_before_2019"]) if y < 2019 else (
            s.WKWN >= a["full_year_wkwn_from_2019"])
        ftfy = ((s.WKHP >= a["full_time_hours"]) & full_year & (s.WAGP > 0)
                & s.COW.isin(a["wage_salary_cow"]) & ~s.SCH.isin(a["enrolled_sch"]))
        p3 = s[ftfy].copy()
        p3["lnw"] = np.log(p3.wage21)
        weeks = 51.0 if y < 2019 else p3.WKWN.astype(float)
        p3["lnw_hour"] = np.log(p3.wage21 / (p3.WKHP * weeks))
        h3.append(p3[["occ", "AGEP", "year", "educ", "yschool", "SEX", "race", "state",
                      "nativity", "PWGTP", "lnw", "lnw_hour"] + rcols])
        h2.append(s[["occ", "AGEP", "year", "educ", "yschool", "SEX", "race", "state",
                     "nativity", "PWGTP", "naics4", "wage21"]])
    h3 = pd.concat(h3, ignore_index=True)
    for col in rcols:
        h3[col] = h3[col].astype(np.float32)
    return {"h2": pd.concat(h2, ignore_index=True), "h3": h3,
            "rep_cells": pd.concat(reps).reset_index(), "all": pd.concat(allp,
                                                                          ignore_index=True)}


# ============================================================================ H1 (QWI)


def h1_cells(c: dict, inp: dict, value: str | None = None, frame: pd.DataFrame | None = None,
             junior: str = "junior", senior: str = "senior", bands: dict | None = None,
             pre: list[int] | None = None, post: list[int] | None = None, E: pd.Series | None = None,
             post_from: str = "2023Q1", sex: int = 0) -> pd.DataFrame:
    w = c["windows"]
    pre = pre if pre is not None else L.qrange(*w["qwi_pre"])
    post = post if post is not None else L.qrange(*w["qwi_post"])
    f = inp["qwi"] if frame is None else frame
    if "sex" in f.columns:
        f = f[f.sex == sex]
    E = inp["E_unit"] if E is None else E
    return L.panel_cells(c, f, value or c["qwi"]["outcome"], lambda i: L.unit_of(i, "22"), E,
                         bands or c["bands"]["qwi"], junior, senior, sorted(pre + post),
                         post_from=post_from)


def _E_vec(cells: pd.DataFrame, E: pd.Series) -> np.ndarray:
    return E.reindex(cells.attrs["units"]).to_numpy()


def ppml_fit(d: pd.DataFrame, x: list[str], fe: list[str], cluster: str, y: str = "y",
             offset: str | None = None) -> dict:
    m = est.ppml(d, y, x, fe, cluster, offset=offset)
    out = tidy(m)
    out["coef"] = {k: float(v) for k, v in m["coef"].items()}
    out["df_t"] = m["df_t"]
    out["_vcov"] = pd.DataFrame(m["vcov"], index=m["coef"].index, columns=m["coef"].index)
    return out


def _strip(r: dict) -> dict:
    return {k: v for k, v in r.items() if not k.startswith("_")}


def wild_record(c: dict, d: pd.DataFrame, y: str, fe: list[str], unit: str, main: dict,
                B: int, key: str) -> dict:
    """H1/H2 test of record (author decision P4-a, 2026-11-05): the restricted wild score
    bootstrap p of beta = 0 (Kline-Santos, Webb, B draws, clusters = units) and the 90/95%
    intervals inverting it (p4_estimators.ppml_wild_record); the CR1 result stays in `main`,
    reported beside it."""
    r = est.ppml_wild_record(d, y, "x", fe, unit, main["beta"], main["se"], B,
                             _rng(c, key, "wild"))
    return dict(r)


def of_record(h: dict) -> dict:
    """The estimate of record of H1 or H2: the PPML beta with the wild bootstrap p and inverted
    intervals (P4-a). Raises if the record failed (never falls back to CR1)."""
    r = h["record"]
    if "error" in r:
        raise RuntimeError(f"test of record failed: {r['error']}")
    return r


def ri_ppml(c: dict, d: pd.DataFrame, E_unit: np.ndarray, fe: list[str], unit: str, B: int,
            key: str, software: np.ndarray | None = None, sizes: np.ndarray | None = None,
            y: str = "y") -> dict:
    """Section 7 randomisation p (one-step score statistic from one restricted fit, 999
    permutations of exposure over units) and, with `software`, S1's matched placebo-group test
    and its inverted interval (sections 6.4, 7)."""
    pos, mu0 = est.ppml_restricted(d, y, fe)
    codes = [d[f].to_numpy()[pos] for f in fe]
    s, h = est.onestep_units(d[y].to_numpy()[pos], mu0, d.jpost.to_numpy()[pos],
                             d[unit].to_numpy()[pos], [codes[0], codes[2]], G=len(E_unit))
    ok = np.isfinite(E_unit)
    Ez = np.where(ok, E_unit, 0.0)
    r = est.ri_permutation(Ez, s, h, B, _rng(c, key, "ri"))
    out = {"b_onestep": r["b_onestep"], "p_ri": r["p_ri"], "B": B}
    if software is not None:
        out["s1"] = s1_group(c, s, h, software, sizes, B, key)
    return out


def s1_group(c: dict, s: np.ndarray, h: np.ndarray, group: np.ndarray, sizes: np.ndarray,
             B: int, key: str) -> dict:
    pools = est.matched_pools(np.maximum(sizes, 1e-9), group, c["software"]["pool_m"])
    m = est.ri_group_matched(s, h, group, pools, B, _rng(c, key, "s1"))
    lo95, hi95 = est.ri_group_interval(m["b_group"], m["placebo"], 0.05)
    lo90, hi90 = est.ri_group_interval(m["b_group"], m["placebo"], 0.10)
    return {"beta": m["b_group"], "p": m["p_ri"], "lo95": lo95, "hi95": hi95, "lo90": lo90,
            "hi90": hi90, "placebo_quantiles": np.quantile(m["placebo"], [0.025, 0.05, 0.5,
                                                                          0.95, 0.975]).tolist(),
            "n_units": len(group), "pool_sizes": [len(p) for p in pools]}


def event_study_ppml(c: dict, d: pd.DataFrame, time_col: str, refs, exposure: str, fe: list[str],
                     unit: str, B: int, key: str, n_gap: int, annual: bool = False) -> dict:
    """Event study, the bootstrap-calibrated joint pre-test (restricted wild score bootstrap,
    Webb, section 8) and the Rambachan-Roth relative-magnitudes intervals (variant b; H1 on
    annual averages); the gate wording."""
    d = d.copy()
    cols = est.event_columns(d, time_col, refs, exposure=exposure)
    ref0 = min(refs) if isinstance(refs, (list, tuple)) else refs
    pre = [k for k in cols if int(k[3:]) < ref0]
    post = [k for k in cols if k not in pre]
    m = ppml_fit(d, cols, fe, unit)
    b = np.array([m["coef"][k] for k in cols])
    V = m["_vcov"].loc[cols, cols].to_numpy()
    out = {"coef": dict(zip(cols, b.tolist(), strict=True)),
           "se": dict(zip(cols, np.sqrt(np.diag(V)).tolist(), strict=True)),
           "wald_pre_p_asymptotic": est.wald_pre(b[:len(pre)], V[:len(pre), :len(pre)],
                                                 m["df_t"])}
    pos, mu0 = est.ppml_restricted(d, "y", fe, x=post)
    codes = [d[f].to_numpy()[pos] for f in fe]
    xt = est.partial_out_on(d[pre].to_numpy()[pos], d[post].to_numpy()[pos], codes, mu0)
    bt = est.score_wild_wald(xt, d.y.to_numpy()[pos] - mu0, d[unit].to_numpy()[pos], B,
                             _rng(c, key, "pretest"))
    out.update({"pretest_p_boot": bt["p_boot"], "pretest_lm": bt["lm"],
                "pretest_p_chi2": bt["p_chi2"]})
    out["rm"] = rm_bound(c, b, V, len(pre), n_gap, annual=annual,
                         post_q=tuple(c["windows"]["qwi_post_quarters_per_year"]))
    return out


def rm_bound(c: dict, b: np.ndarray, V: np.ndarray, n_pre: int, n_gap: int, annual: bool = False,
             post_q: tuple = (4, 4, 4)) -> dict:
    k = len(b)
    row = {"rep": 0, "n_pre": n_pre, "n_gap": n_gap, **{f"b{i}": b[i] for i in range(k)},
           **{f"V{i}": v for i, v in enumerate(V.ravel())}}
    es = pd.DataFrame([row])
    if annual:
        es = est.annualize_qwi_es(es, n_pre_q=n_pre, post_q=post_q)
    rm = est.rm_intervals(es, mbar=tuple(c["inference"]["rm_mbar"]), n_gap=n_gap, mode="step",
                          grid="wide")
    return {f"Mbar{r.Mbar:g}": {"lb": float(r.lb), "ub": float(r.ub),
                                "edge": bool(r.edge) if "edge" in rm else None}
            for r in rm.itertuples()}


def gate(es: dict) -> str:
    if "error" in es:
        raise RuntimeError("event study failed; no gate")
    m1 = es.get("rm", {}).get("Mbar1", {})
    return est.pretrend_gate(es["pretest_p_boot"], m1.get("lb", np.nan), m1.get("ub", np.nan))


def binned(d: pd.DataFrame, E_unit: np.ndarray, w_unit: np.ndarray, unit: str, fe: list[str],
           k: int) -> dict:
    """Section 5: employment-weighted exposure quintiles, level effects (bins 2-5 against 1) x
    Post x J; clustering on units, never on bins."""
    d = d.copy()
    ok = np.isfinite(E_unit)
    bins = np.zeros(len(E_unit), int)
    bins[ok] = est.weighted_quantile_bins(E_unit[ok], np.nan_to_num(w_unit[ok], nan=0.0) + 1e-12,
                                          k)
    cols = est.bin_columns(d, bins, unit)
    m = ppml_fit(d, cols, fe, unit)
    return {kk: {"beta": m["coef"][kk], "se": float(np.sqrt(m["_vcov"].loc[kk, kk]))}
            for kk in cols}


def h1_main(c: dict, inp: dict, B: int) -> dict:
    E = inp["E_unit"]
    cells = h1_cells(c, inp)
    Eu = _E_vec(cells, E)
    out = {"main": _strip(ppml_fit(cells, ["x"], H1_FE, "unit")),
           "n_cells": len(cells), "n_missing": int(cells.y.isna().sum()),
           "n_units": len(cells.attrs["units"]), "n_states": len(cells.attrs["states"])}
    out["record"] = _safe(wild_record, c, cells, "y", H1_FE, "unit", out["main"], B, "h1")
    # S1 (QWI): NAICS 5415 and 5132 against the size-matched pool (2019 junior hires)
    sw = np.array([cells.attrs["units"].index(u) for u in c["software"]["qwi_main_naics"]
                   if u in cells.attrs["units"]])
    j19 = cells[(cells.age == 1) & (cells.year == 2019)].groupby("unit").y.sum(min_count=1)
    sizes = j19.reindex(np.arange(len(Eu))).fillna(0).to_numpy()
    out["ri"] = ri_ppml(c, cells, Eu, H1_FE, "unit", B, "h1", software=sw, sizes=sizes)
    out["s1_qwi"] = out["ri"].pop("s1")
    for name, codes in (("related_518", c["software"]["qwi_related_naics"]),):
        g = np.array([cells.attrs["units"].index(u) for u in codes if u in cells.attrs["units"]])
        d2 = cells.assign(sw=np.isin(cells.unit, g) * cells.jpost)
        out[f"s1_qwi_{name}_cr"] = _strip(ppml_fit(d2, ["sw"], H1_FE, "unit"))
    d2 = cells.assign(sw=np.isin(cells.unit, sw) * cells.jpost)
    out["s1_qwi_cr"] = _strip(ppml_fit(d2, ["sw"], H1_FE, "unit"))
    w_u = pd.Series(inp["st"]["emp"], index=inp["st"]["units"]).reindex(cells.attrs["units"])
    out["binned"] = binned(cells, Eu, w_u.to_numpy(), "unit", H1_FE, c["exposure"]["quintiles"])
    out["event_study"] = _safe(
        event_study_ppml, c, cells, "t", L.qrange(*c["windows"]["qwi_es_refs"]), "E", H1_FE,
        "unit", c["inference"]["B_wild"], "h1es", c["windows"]["n_gap"]["qwi_annual"],
        annual=True)
    out["gate"] = _safe(gate, out["event_study"])
    out["shift_share"] = _safe(h1_shift_share, c, inp, cells)
    out["_cells"] = cells
    out["_sizes19"] = sizes
    return out


def h1_shift_share(c: dict, inp: dict, cells: pd.DataFrame) -> dict:
    """Section 6.1 diagnostics: the shock-level effective sample size (1/HHI of the occupation
    weights in E) and AKM SEs with the 22 major groups as shocks on the linear form of H1."""
    st = inp["st"]
    pre, post = L.qrange(*c["windows"]["qwi_pre"]), L.qrange(*c["windows"]["qwi_post"])
    chg = est.h1_industry_change(cells, cells.y.to_numpy(), pre, post)
    chg = chg[np.isfinite(chg.dgap)]
    u_ix = {u: i for i, u in enumerate(st["units"])}
    rows = [u_ix[cells.attrs["units"][u]] for u in chg.unit]
    S = st["shares"][rows]
    grp = pd.factorize(inp["ex"].major)[0]
    akm = est.akm_major_groups(chg.dgap.to_numpy(), chg.E.to_numpy(), S, grp,
                               unit_w=st["emp"][rows])
    return {"effective_n_occupations": est.shock_effective_n(st["shares"], st["emp"]),
            "linear_form_beta": akm["beta"], "se_akm": akm["se_akm"],
            "se_akm0_null": akm["se_akm0_null"], "eff_n_major_groups": akm["eff_n_shocks"],
            "n_major_groups": akm["n_shocks"], "n_industries": len(chg)}


def national_cells(c: dict, cells: pd.DataFrame, yld: pd.Series) -> pd.DataFrame:
    """Robustness 3 and 9: national sums of the state cells (published cells summed; unit x age x
    quarter) with the quarterly 2-year yield."""
    g = cells.groupby(["unit", "age", "t"], observed=True).y.sum(min_count=1).reset_index()
    E = cells.groupby("unit").E.first()
    g["q"], g["year"] = g.t % 4, g.t // 4
    g["post"] = (g.t >= L.qparse("2023Q1")).astype(np.int8)
    g["E"] = g.unit.map(E)
    g["x"] = g.E * g.post * g.age
    g["jpost"] = (g.post * g.age).astype(float)
    g["y2"] = g.t.map(yld)
    return g


def h1_robustness(c: dict, inp: dict, base: dict, B_rate: int) -> dict:
    """Section 9 rows for H1 (1-5, 7-11, 15-18), placebos (section 8) and S4 (section 10)."""
    w = c["windows"]
    pre, post = L.qrange(*w["qwi_pre"]), L.qrange(*w["qwi_post"])
    E = inp["E_unit"]
    cells = base["_cells"]
    r: dict = {}

    def fit(cl, x=("x",), fe=H1_FE, cluster="unit", offset=None):
        return _strip(ppml_fit(cl, list(x), fe, cluster, offset=offset))
    r["r1_hira"] = _safe(lambda: fit(h1_cells(c, inp, value=c["qwi"]["robust_outcomes"]["hira"])))
    def balanced():
        ok = est_never_missing(cells)
        return fit(cells[ok])
    r["r2_balanced"] = _safe(balanced)
    def nat():
        g = est.national_fe(national_cells(c, cells, inp["yield"]))
        return fit(g, fe=["fe_iaq", "fe_at", "fe_it"])
    r["r3_national"] = _safe(nat)
    r["r4_rung_25_34"] = _safe(lambda: fit(h1_cells(c, inp, junior="rung")))
    b5a = {**c["bands"]["qwi"], "senior": ["A05"]}
    r["r5a_seniors_35_44"] = _safe(lambda: fit(h1_cells(c, inp, bands=b5a)))
    b5b = {**c["bands"]["qwi"], "senior": ["A04", "A05", "A06"]}
    r["r5b_nonjuniors_25_54"] = _safe(lambda: fit(h1_cells(c, inp, bands=b5b)))
    r["r7a_pre_from_2012"] = _safe(lambda: fit(h1_cells(
        c, inp, pre=L.qrange(w["qwi_pre_2012"], w["qwi_pre"][1]))))
    r["r7b_pre_with_2022q1_q3"] = _safe(lambda: fit(h1_cells(
        c, inp, pre=pre + L.qrange(*w["qwi_pre_2022"]))))
    r["r8_post_from_2023q3"] = _safe(lambda: fit(h1_cells(
        c, inp, post=L.qrange(w["qwi_post_late"], w["qwi_post"][1]), post_from=w["qwi_post_late"])))
    r["r9_rate_descriptive"] = _safe(h1_rate, c, inp, cells, B_rate)
    def tele():
        tw = pd.Series(inp["st"]["telework"], index=inp["st"]["units"])
        d = cells.assign(tx=_E_vec(cells, tw)[cells.unit] * cells.jpost)
        return fit(d, x=("x", "tx"))
    r["r10_telework"] = _safe(tele)
    r["r11_acs_staffing"] = _safe(h1_acs_staffing, c, inp, cells)
    r["r15_measures"] = {}
    for k in [k for k in inp["ex"].columns if k.startswith("e_")]:
        Ek = pd.Series(inp["st"]["alt"][k], index=inp["st"]["units"])
        def alt(Ek=Ek):
            d = cells.assign(E=_E_vec(cells, Ek)[cells.unit])
            d["x"] = d.E * d.jpost
            return fit(d[np.isfinite(d.E)])
        r["r15_measures"][k[2:]] = _safe(alt)
    r["r16_leave_one_sector_out"] = _safe(h1_loo, c, cells)
    r["r17_hirns"] = _safe(lambda: fit(h1_cells(c, inp, value=c["qwi"]["robust_outcomes"]["hirns"])))
    r["r18_wu_split"] = _safe(h1_wu_split, c, inp)
    r["placebo_date"] = _safe(lambda: fit(h1_cells(
        c, inp, pre=L.qrange(*w["qwi_placebo"]["pre"]), post=L.qrange(*w["qwi_placebo"]["post"]),
        post_from=w["qwi_placebo"]["post"][0])))
    r["placebo_age_55_64"] = _safe(lambda: fit(h1_cells(c, inp, junior="placebo55")))
    return r


def est_never_missing(cells: pd.DataFrame) -> np.ndarray:
    m = cells.y.isna().groupby([cells.state, cells.unit]).transform("sum")
    return (m == 0).to_numpy()


def h1_rate(c: dict, inp: dict, cells: pd.DataFrame, B: int) -> dict:
    """Robustness 9, descriptive (author decisions 2026-11-01/02): the two-step estimate with the
    step-1 sensitivity rho_hat and with the split-half calibrated rho_tilde, each with its pairs
    bootstrap interval labelled as failing the dry-run check; the estimate without the control
    beside them. National sums, 2005Q1-2019Q4 for step 1."""
    w = c["windows"]
    rate_w = L.qrange(*w["qwi_rate_window"])
    est_w = L.qrange(*w["qwi_pre"]) + L.qrange(*w["qwi_post"])
    full = h1_cells(c, inp, pre=sorted(set(rate_w) | set(L.qrange(*w["qwi_pre"]))))
    g = national_cells(c, full, inp["yield"])
    g = g[g.y.notna() & np.isfinite(g.E)].reset_index(drop=True)
    y = g.y.to_numpy()
    naive = _strip(ppml_fit(est.national_fe(g[g.t.isin(est_w)].copy()), ["x"],
                            ["fe_iaq", "fe_at", "fe_it"], "unit"))
    out = {"label": "descriptive: interval fails the dry-run check (section 6.5)",
           "without_control": naive}
    for name, cal in (("rho_hat", False), ("rho_tilde_split", "split")):
        bt = est.two_step_bootstrap(g, y, rate_w, est_w, est.national_fe, B, _rng(c, "rate", name),
                                    calibrate=cal)
        out[name] = {k: bt[k] for k in ("beta", "se_crv1", "se_boot", "B_ok", "lo95", "hi95",
                                        "lo90", "hi90")}
    return out


def h1_acs_staffing(c: dict, inp: dict, cells: pd.DataFrame) -> dict:
    """Robustness 11: E_i from ACS 2019 staffing (employed persons' NAICSP 4-digit, NAICS 2017,
    x OCC2010, person weights) in place of OEWS."""
    E = acs_staffing_E(c, inp)
    d = cells.assign(E=_E_vec(cells, E)[cells.unit])
    d["x"] = d.E * d.jpost
    r = _strip(ppml_fit(d[np.isfinite(d.E)], ["x"], H1_FE, "unit"))
    r["n_units_with_E"] = int(np.isfinite(_E_vec(cells, E)).sum())
    return r


def acs_staffing(c: dict, inp: dict) -> pd.DataFrame:
    p = inp["acs"]["h2"]
    p = p[(p.year == 2019) & p.naics4.str.fullmatch(r"\d{4}", na=False)].copy()
    p["unit"] = p.naics4.map(lambda s: L.unit_of(s, "17"))
    return p[p.unit.notna()]


def acs_staffing_E(c: dict, inp: dict) -> pd.Series:
    p = acs_staffing(c, inp)
    e = inp["ex"].e.to_numpy()
    p["e"] = e[p.occ.to_numpy()]
    return p.groupby("unit").apply(lambda g: np.average(g.e, weights=g.PWGTP),
                                   include_groups=False)


def sector_of(unit_label: str) -> str:
    s = unit_label[:2]
    return {"31": "31-33", "32": "31-33", "33": "31-33", "44": "44-45", "45": "44-45",
            "48": "48-49", "49": "48-49"}.get(s, s)


def h1_loo(c: dict, cells: pd.DataFrame) -> list:
    sec = np.array([sector_of(u) for u in cells.attrs["units"]])[cells.unit.to_numpy()]
    d = cells.assign(sector=sec)
    res = est.leave_one_out(d, "sector", lambda s: ppml_fit(s, ["x"], H1_FE, "unit"))
    return res.to_dict("records")


def h1_wu_split(c: dict, inp: dict) -> dict:
    """Robustness 18 (Wu 2026): log HirN = log(HirN / EmpS) + log EmpS; the H1 equation on the
    hire rate (PPML with log EmpS as offset) and on the employment base EmpS."""
    hc = h1_cells(c, inp)
    base = h1_cells(c, inp, value=c["qwi"]["employment_base"])
    d = hc.assign(emp=base.y.to_numpy())
    d = d[(d.emp > 0) & d.y.notna()].copy()
    d["log_emp"] = np.log(d.emp)
    rate = _strip(ppml_fit(d, ["x"], H1_FE, "unit", offset="log_emp"))
    b = base[base.y.notna()]
    return {"hire_rate": rate, "employment_base": _strip(ppml_fit(b, ["x"], H1_FE, "unit"))}


def h1_s4(c: dict, inp: dict) -> dict:
    """S4: H1 by firm age and firm size (QWI fa, fs), sex and Census region."""
    out = {}
    for kind, col in (("fa", "firmage"), ("fs", "firmsize")):
        f = inp[f"qwi_{kind}"]
        for v in sorted(f[col].astype(str).unique()):
            if v in ("0", "N"):
                continue
            sub = f[f[col].astype(str) == v]
            out[f"{col}_{v}"] = _safe(lambda sub=sub: _strip(ppml_fit(
                h1_cells(c, inp, frame=sub), ["x"], H1_FE, "unit")))
    for sx in (1, 2):
        out[f"sex_{sx}"] = _safe(lambda sx=sx: _strip(ppml_fit(h1_cells(c, inp, sex=sx), ["x"],
                                                               H1_FE, "unit")))
    for reg, sts in L.REGION.items():
        f = inp["qwi"][inp["qwi"].state.isin(sts)]
        out[f"region_{reg}"] = _safe(lambda f=f: _strip(ppml_fit(h1_cells(c, inp, frame=f), ["x"],
                                                                 H1_FE, "unit")))
    return out


def s6_levels_panel(d: pd.DataFrame, E_unit: np.ndarray, w_unit: np.ndarray, k: int,
                    fe: list[str], unit: str) -> dict:
    """S6: junior and senior levels separately: for each band, PPML of the level on quintile bins
    2-5 x Post (bin 1 the reference) with unit x calendar-quarter (or unit) and time effects."""
    ok = np.isfinite(E_unit)
    bins = np.zeros(len(E_unit), int)
    bins[ok] = est.weighted_quantile_bins(E_unit[ok], np.nan_to_num(w_unit[ok]) + 1e-12, k)
    out = {}
    for band, a in (("junior", 1), ("senior", 0)):
        s = d[d.age == a].copy()
        s["post_f"] = s.post.astype(float)
        cols = est.bin_columns(s, bins, unit, jpost="post_f")
        m = ppml_fit(s, cols, fe, unit)
        out[band] = {kk: {"beta": m["coef"][kk], "se": float(np.sqrt(m["_vcov"].loc[kk, kk]))}
                     for kk in cols}
    return out


# ============================================================================ ACS: H2 and H3


def acs_cells(c: dict, inp: dict, years: list[int], junior_mask=None, senior_mask=None,
              weighted: bool = True, persons: pd.DataFrame | None = None, ref: int | None = None,
              post_from: int = 2023, exposure: np.ndarray | None = None) -> pd.DataFrame:
    """H2 cells N_{o,a,y} (section 6.2): person-weighted employment counts of OCC2010 x {junior,
    senior} x year, the full occupation x band x year grid (an empty cell is a zero count)."""
    p = inp["acs"]["h2"] if persons is None else persons
    p = p[p.year.isin(years)]
    b = c["bands"]["acs"]
    jm = junior_mask(p) if junior_mask is not None else p.AGEP.between(*b["junior"])
    sm = senior_mask(p) if senior_mask is not None else p.AGEP.between(*b["senior"])
    p = p.assign(age=np.where(jm, 1, np.where(sm, 0, -1)))
    p = p[p.age >= 0]
    wcol = "PWGTP" if weighted else None
    g = p.groupby(["occ", "age", "year"])
    N = g.PWGTP.sum() if wcol else g.size().astype(float)
    n_occ = len(inp["ex"])
    full = pd.MultiIndex.from_product([range(n_occ), [1, 0], sorted(years)],
                                      names=["occ", "age", "year"])
    cells = N.rename("N").reindex(full, fill_value=0.0).reset_index()
    cells["n"] = g.size().reindex(full, fill_value=0).to_numpy()
    return finish_acs_cells(cells, inp if exposure is None else None, years, post_from,
                            exposure=exposure)


def finish_acs_cells(cells: pd.DataFrame, inp: dict | None, years: list[int], post_from: int,
                     exposure: np.ndarray | None = None) -> pd.DataFrame:
    e = inp["ex"].e.to_numpy() if exposure is None else exposure
    yrs = np.array(sorted(years))
    o, a = cells.occ.to_numpy(), cells.age.to_numpy()
    yix = np.searchsorted(yrs, cells.year.to_numpy())
    cells["post"] = (cells.year >= post_from).astype(np.int8)
    cells["e"] = e[o]
    cells["x"] = cells.e * cells.post * cells.age
    cells["jpost"] = (cells.post * cells.age).astype(float)
    cells["fe_oa"] = o * 2 + a
    cells["fe_ay"] = a * len(yrs) + yix
    cells["fe_oy"] = o * len(yrs) + yix
    cells["unit"] = o
    return cells


def h2_main(c: dict, inp: dict, B: int, R: int) -> dict:
    w = c["windows"]
    years = w["acs_pre"] + w["acs_post"]
    cells = acs_cells(c, inp, years)
    e = inp["ex"].e.to_numpy()
    out = {"main": _strip(ppml_fit(cells, ["x"], H2_FE, "occ", y="N")),
           "n_cells": len(cells), "n_zero": int((cells.N == 0).sum())}
    out["record"] = _safe(wild_record, c, cells, "N", H2_FE, "occ", out["main"], B, "h2")
    # SDR (80 replicate weights): refit on replicate cell counts
    rc = inp["acs"]["rep_cells"]
    b = c["bands"]["acs"]
    rc = rc[rc.year.isin(years)].copy()
    rc["age"] = np.where(rc.AGEP.between(*b["junior"]), 1,
                         np.where(rc.AGEP.between(*b["senior"]), 0, -1))
    rc = rc[rc.age >= 0].groupby(["occ", "age", "year"]).sum(numeric_only=True)
    th = []
    for r in range(1, R + 1):
        Nr = rc[f"PWGTP{r}"].reindex(pd.MultiIndex.from_frame(cells[["occ", "age", "year"]]),
                                     fill_value=0.0).to_numpy()
        th.append(est.ppml(cells.assign(N=np.maximum(Nr, 0.0)), "N", ["x"], H2_FE, "occ")["beta"])
    out["se_sdr"] = est.sdr_se(out["main"]["beta"], np.array(th)) if R else None
    out["sdr_R"] = R
    out["cr_se_at_least_sdr"] = bool(R and out["main"]["se"] >= out["se_sdr"])
    sw = np.array([int(np.flatnonzero(inp["ex"].occ2010 == o)[0])
                   for o in c["software"]["acs_main_occ2010"]])
    j19 = cells[(cells.age == 1) & (cells.year == 2019)].set_index("occ").N.reindex(
        range(len(e))).fillna(0).to_numpy()
    out["ri"] = ri_ppml(c, cells, e, H2_FE, "occ", B, "h2", software=sw, sizes=j19, y="N")
    out["s1_acs_employment"] = out["ri"].pop("s1")
    d2 = cells.assign(sw=np.isin(cells.occ, sw) * cells.jpost)
    out["s1_acs_employment_cr"] = _strip(ppml_fit(d2, ["sw"], H2_FE, "occ", y="N"))
    for name, occs in c["software"]["acs_separate_occ2010"].items():
        g = np.flatnonzero(inp["ex"].occ2010.isin(occs))
        d3 = cells.assign(sw=np.isin(cells.occ, g) * cells.jpost)
        out[f"s1_acs_{name}_cr"] = _safe(lambda d3=d3: _strip(ppml_fit(d3, ["sw"], H2_FE, "occ",
                                                                        y="N")))
    out["binned"] = binned(cells.rename(columns={"N": "y"}), e, inp["ex"].w.to_numpy(), "occ",
                           H2_FE, c["exposure"]["quintiles"])
    es = _safe(event_study_ppml, c, cells.rename(columns={"N": "y"}), "year", w["acs_ref"], "e",
               H2_FE, "occ", c["inference"]["B_wild"], "h2es", w["n_gap"]["acs"])
    out["event_study"] = es
    out["gate"] = _safe(gate, es)
    out["_cells"] = cells
    out["_j19"] = j19
    return out


def acs_variants(c: dict, inp: dict, fitfn, key: str) -> dict:
    """Section 9 rows shared by H2 and H3 (4, 5, 6, 7, 12, 14 via fitfn's flag) and the placebo
    date and age (section 8). `fitfn(years, junior_mask, senior_mask, post_from, **kw)`."""
    w, b = c["windows"], c["bands"]["acs"]
    years = w["acs_pre"] + w["acs_post"]
    out = {}
    out["r4_wide_junior_22_29"] = _safe(fitfn, years, lambda p: p.AGEP.between(*b["wide_junior"]),
                                        None, 2023)
    out["r4_rung_26_34"] = _safe(fitfn, years, lambda p: p.AGEP.between(*b["rung"]), None, 2023)
    out["r5a_seniors_35_44"] = _safe(fitfn, years, None,
                                     lambda p: p.AGEP.between(*b["senior_3544"]), 2023)
    out["r5b_nonjuniors_26_54"] = _safe(fitfn, years, None,
                                        lambda p: p.AGEP.between(*b["nonjunior_2554"]), 2023)
    pe = c["bands"]["potential_experience_max"]
    out["r6_potential_experience"] = _safe(
        fitfn, years, lambda p: (p.AGEP - p.yschool - 6).between(0, pe) & (p.AGEP >= 22),
        lambda p: p.AGEP.between(*b["senior"]) & ~(p.AGEP - p.yschool - 6).between(0, pe), 2023)
    out["r7a_pre_from_2012"] = _safe(fitfn, w["acs_pre_2012"] + w["acs_post"], None, None, 2023)
    out["r7b_pre_with_2021_2022"] = _safe(fitfn, w["acs_pre"] + [2021, 2022] + w["acs_post"],
                                          None, None, 2023)
    out["r12_without_2024"] = _safe(fitfn, w["acs_pre"] + [2023], None, None, 2023)
    pl = w["acs_placebo"]
    out["placebo_date"] = _safe(fitfn, pl["pre"] + pl["post"], None, None, pl["post"][0])
    out["placebo_age_55_64"] = _safe(fitfn, years, lambda p: p.AGEP.between(*b["placebo55"]),
                                     None, 2023)
    return out


def h2_fit(c: dict, inp: dict, years, jm=None, sm=None, post_from=2023, weighted=True,
           persons=None, extra=None, exposure=None) -> dict:
    cells = acs_cells(c, inp, years, jm, sm, weighted=weighted, persons=persons,
                      post_from=post_from, exposure=exposure)
    x = ["x"]
    if extra is not None:
        cells["z"] = extra[cells.occ.to_numpy()] * cells.jpost
        x = ["x", "z"]
    return _strip(ppml_fit(cells[np.isfinite(cells.e)], x, H2_FE, "occ", y="N"))


def h2_robustness(c: dict, inp: dict) -> dict:
    w = c["windows"]
    years = w["acs_pre"] + w["acs_post"]
    out = acs_variants(c, inp, lambda yrs, jm, sm, pf: h2_fit(c, inp, yrs, jm, sm, pf), "h2")
    out["r14_unweighted"] = _safe(h2_fit, c, inp, years, weighted=False)
    out["r10_telework"] = _safe(h2_fit, c, inp, years, extra=np.nan_to_num(
        inp["ex"].telework.to_numpy()))
    out["r9_rate_descriptive"] = _safe(h2_rate, c, inp)
    out["r15_measures"] = {k[2:]: _safe(h2_fit, c, inp, years, exposure=inp["ex"][k].to_numpy())
                           for k in inp["ex"].columns if k.startswith("e_")}
    return out


def occ_industry_mix(c: dict, inp: dict) -> tuple[np.ndarray, list[str]]:
    """2019 industry mix of each occupation (ACS 2019 employed persons; m_oi rows sum to 1)."""
    p = acs_staffing(c, inp)
    units = sorted(p.unit.unique())
    u_ix = {u: i for i, u in enumerate(units)}
    M = np.zeros((len(inp["ex"]), len(units)))
    np.add.at(M, (p.occ.to_numpy(), p.unit.map(u_ix).to_numpy()), p.PWGTP.to_numpy())
    s = M.sum(axis=1, keepdims=True)
    return np.divide(M, s, out=np.zeros_like(M), where=s > 0), units


def h2_rate(c: dict, inp: dict) -> dict:
    """Robustness 9 for H2 (descriptive): rho_o = sum_i m_oi rho_i with rho_i from step 1 (QWI
    national, 2005Q1-2019Q4) and m_oi the 2019 industry mix; both step-1 versions."""
    w = c["windows"]
    rate_w = L.qrange(*w["qwi_rate_window"])
    full = h1_cells(c, inp, pre=sorted(set(rate_w) | set(L.qrange(*w["qwi_pre"]))))
    g = national_cells(c, full, inp["yield"])
    g = g[g.y.notna() & np.isfinite(g.E)].reset_index(drop=True)
    y = g.y.to_numpy()
    rho = est.rate_sensitivity(g, y, rate_w)
    odd = [t for t in rate_w if (t // 4) % 2 == 1]
    even = [t for t in rate_w if (t // 4) % 2 == 0]
    Eu = g.groupby("unit").E.first().reindex(np.arange(len(rho))).to_numpy()
    rho_t = est.calibrate_rho_split(rho, est.rate_sensitivity(g, y, odd),
                                    est.rate_sensitivity(g, y, even), Eu)
    M, units = occ_industry_mix(c, inp)
    lab = full.attrs["units"]
    years = w["acs_pre"] + w["acs_post"]
    out = {"label": "descriptive (section 6.5)"}
    for name, r in (("rho_hat", rho), ("rho_tilde_split", rho_t)):
        ri = pd.Series(r, index=[lab[i] for i in range(len(r))]).reindex(units).fillna(0).to_numpy()
        out[name] = _safe(h2_fit, c, inp, years, extra=est.occupation_rate_sensitivity(M, ri))
    return out


def h3_persons(c: dict, inp: dict, years: list[int], jm=None, sm=None, persons=None,
               post_from: int = 2023, exposure: np.ndarray | None = None,
               outcome: str = "lnw") -> pd.DataFrame:
    p = inp["acs"]["h3"] if persons is None else persons
    p = p[p.year.isin(years)]
    b = c["bands"]["acs"]
    j = jm(p) if jm is not None else p.AGEP.between(*b["junior"])
    s = sm(p) if sm is not None else p.AGEP.between(*b["senior"])
    p = p.assign(age=np.where(j, 1, np.where(s, 0, -1)))
    p = p[(p.age >= 0) & p.educ.notna() & np.isfinite(p[outcome])]
    e = inp["ex"].e.to_numpy() if exposure is None else exposure
    p = p.assign(e=e[p.occ.to_numpy()])
    p = p[np.isfinite(p.e)]
    p = p.assign(post=(p.year >= post_from).astype(np.int8), sex=p.SEX.astype(int),
                 educ=p.educ.astype(int), w=p.PWGTP.astype(float), y=p[outcome])
    p["x"] = p.e * p.post * p.age
    p["year"] = p.year - 2000
    return p.sort_values("occ", kind="stable").reset_index(drop=True)


def h3_model(p: pd.DataFrame, x_cols: list[str], weighted: bool = True,
             w: np.ndarray | None = None, cv3: bool = True) -> est.NestedFEWLS:
    Z, names, nested, cl, ww = est.h3_design(p, x_cols, weighted=weighted)
    if w is not None:
        ww = w
    m = est.NestedFEWLS(Z, names, len(x_cols), nested, cl, ww, cv3=cv3)
    del Z
    return m


def h3_fit(c: dict, inp: dict, years, jm=None, sm=None, post_from=2023, weighted=True,
           persons=None, exposure=None, outcome="lnw", extra=None) -> dict:
    p = h3_persons(c, inp, years, jm, sm, persons, post_from, exposure, outcome)
    cols = ["x"]
    if extra is not None:
        p["z"] = extra[p.occ.to_numpy()] * p.age * p.post
        cols = ["x", "z"]
    m = h3_model(p, cols, weighted=weighted)
    r = m.tidy(m.fit(p.y.to_numpy()))
    r["n_obs"] = len(p)
    return r


def h3_main(c: dict, inp: dict, B: int, R: int) -> dict:
    w = c["windows"]
    years = w["acs_pre"] + w["acs_post"]
    p = h3_persons(c, inp, years)
    e = inp["ex"].e.to_numpy()
    m = h3_model(p, ["x"])
    y = p.y.to_numpy()
    out = {"main": {**m.tidy(m.fit(y)), "n_obs": len(p), "G": m.G}}
    mu = h3_model(p, ["x"], weighted=False)
    out["r14_unweighted"] = mu.tidy(mu.fit(y))
    del mu
    rif = est.rif_quantile(y, p.w.to_numpy(), 0.5)
    out["r13a_median_rif"] = m.tidy(m.fit(rif))
    # SDR: 80 replicate-weight refits (point estimates; the design fixed, the weights replaced)
    th = []
    for r in range(1, R + 1):
        wr = np.maximum(p[f"PWGTP{r}"].to_numpy(float), 0.0)
        mr = h3_model(p, ["x"], w=np.where(wr > 0, wr, 1e-12), cv3=False)
        th.append(float(mr.fit(y, vcov=False)["coef"][0]))
        del mr
    out["se_sdr"] = est.sdr_se(out["main"]["beta"], np.array(th)) if R else None
    out["sdr_R"] = R
    out["cr_se_at_least_sdr"] = bool(R and out["main"]["se"] >= out["se_sdr"])
    # randomisation (linear one-step) and S1 (ACS pay)
    yt = est.partial_out(y, m.nested, m.w)[:, 0]
    fitted = m.restricted_fitted(yt)
    occ = p.occ.to_numpy()
    s, h = est.onestep_units(yt, fitted, p.age.to_numpy() * p.post.to_numpy().astype(float), occ,
                             m.nested, w=m.w, linear=True, G=len(e))
    ri = est.ri_permutation(np.nan_to_num(e), s, h, B, _rng(c, "h3", "ri"))
    out["ri"] = {"b_onestep": ri["b_onestep"], "p_ri": ri["p_ri"], "B": B}
    sw = np.array([int(np.flatnonzero(inp["ex"].occ2010 == o)[0])
                   for o in c["software"]["acs_main_occ2010"]])
    out["s1_acs_pay"] = s1_group(c, s, h, sw, inp["_j19"], B, "h3s1")
    del m
    out["event_study"] = _safe(h3_event_study, c, p, y, occ)
    out["gate"] = _safe(gate, out["event_study"])
    return out


def h3_event_study(c: dict, p: pd.DataFrame, y: np.ndarray, occ: np.ndarray) -> dict:
    """H3 event study, the bootstrap-calibrated pre-test (WLS form) and Rambachan-Roth."""
    w = c["windows"]
    pe = p.copy()
    cols = est.event_columns(pe, "year", w["acs_ref"] - 2000, exposure="e")
    pre = [k for k in cols if int(k[3:]) < w["acs_ref"] - 2000]
    me = h3_model(pe, cols)
    fe = me.fit(y)
    k = len(cols)
    b, V = fe["coef"][:k], fe["vcov"][:k, :k]
    es = {"coef": dict(zip(cols, b.tolist(), strict=True)),
          "se": dict(zip(cols, np.sqrt(np.diag(V)).tolist(), strict=True)),
          "wald_pre_p_asymptotic": est.wald_pre(b[:len(pre)], V[:len(pre), :len(pre)],
                                                fe["df_t"])}
    xt, rw = est.wls_pretest_scores(me, y, len(pre))
    bt = est.score_wild_wald(xt, rw, occ, c["inference"]["B_wild"], _rng(c, "h3es", "pretest"))
    es.update({"pretest_p_boot": bt["p_boot"], "pretest_lm": bt["lm"],
               "pretest_p_chi2": bt["p_chi2"]})
    es["rm"] = rm_bound(c, b, V, len(pre), w["n_gap"]["acs"])
    del me
    return es


def h3_robustness(c: dict, inp: dict) -> dict:
    w = c["windows"]
    years = w["acs_pre"] + w["acs_post"]
    out = acs_variants(c, inp, lambda yrs, jm, sm, pf: h3_fit(c, inp, yrs, jm, sm, pf), "h3")
    out["r13b_hourly"] = _safe(h3_fit, c, inp, years, outcome="lnw_hour")
    out["r10_telework"] = _safe(h3_fit, c, inp, years,
                                extra=np.nan_to_num(inp["ex"].telework.to_numpy()))
    out["r15_measures"] = {k[2:]: _safe(h3_fit, c, inp, years, exposure=inp["ex"][k].to_numpy())
                           for k in inp["ex"].columns if k.startswith("e_")}
    return out


def acs_s5(c: dict, inp: dict) -> dict:
    """S5: H2 and H3 by education, sex, race and Hispanic origin, and nativity."""
    years = c["windows"]["acs_pre"] + c["windows"]["acs_post"]
    groups = {"educ": {"less_ba": 0, "ba": 1, "graduate": 2}, "SEX": {"male": 1, "female": 2},
              "race": {"hispanic": 0, "white_nh": 1, "black_nh": 2, "asian_nh": 3, "other_nh": 4},
              "nativity": {"native": 1, "foreign_born": 2}}
    out = {}
    for var, levels in groups.items():
        for name, v in levels.items():
            p2 = inp["acs"]["h2"][inp["acs"]["h2"][var] == v]
            p3 = inp["acs"]["h3"][inp["acs"]["h3"][var] == v]
            out[f"{var}_{name}"] = {"h2": _safe(h2_fit, c, inp, years, persons=p2),
                                    "h3": _safe(h3_fit, c, inp, years, persons=p3)}
    return out


def acs_s4(c: dict, inp: dict) -> dict:
    """S4 (ACS part): H2 by sex and by Census region."""
    years = c["windows"]["acs_pre"] + c["windows"]["acs_post"]
    p = inp["acs"]["h2"]
    out = {f"sex_{s}": _safe(h2_fit, c, inp, years, persons=p[p.SEX == s]) for s in (1, 2)}
    for reg, sts in L.REGION.items():
        fips = [L.FIPS[s] for s in sts]
        out[f"region_{reg}"] = _safe(h2_fit, c, inp, years, persons=p[p.state.isin(fips)])
    return out


# ============================================================================ S2 (J2J), S3 (CPS)


def s2(c: dict, inp: dict, B: int) -> dict:
    f = inp["j2j"].copy()
    f["industry"] = f.industry.astype(str)
    E = inp["E_sector"]
    w = c["windows"]
    post = [t for t in L.qrange(*w["qwi_post"]) if t <= f.assign(
        t=4 * f.year + f.quarter - 1).t.max()]
    cells = L.panel_cells(c, f, c["j2j"]["outcome"], lambda s: s if s in E.index else None, E,
                          c["bands"]["j2j"], "junior", "senior",
                          sorted(L.qrange(*w["qwi_pre"]) + post))
    m = ppml_fit(cells, ["x"], H1_FE, "unit")
    pos, mu0 = est.ppml_restricted(cells, "y", H1_FE)
    codes = [cells[k].to_numpy()[pos] for k in H1_FE]
    xt = est.partial_out(cells.x.to_numpy()[pos], codes, mu0)[:, 0]
    wb = est.score_wild_bootstrap(xt, cells.y.to_numpy()[pos] - mu0, cells.unit.to_numpy()[pos],
                                  B, _rng(c, "s2"))
    return {**_strip(m), "p_wild": wb["p_wild"], "t_score": wb["t_score"], "G": wb["G"],
            "post_quarters": [f"{t // 4}Q{t % 4 + 1}" for t in (post[0], post[-1])]}


def s3(c: dict, inp: dict) -> dict:
    """S3 (CPS monthly): (a) quarterly employment of 22-25 against 35-54 by occupation exposure
    (weighted counts, PPML with occupation x age, age x quarter and occupation x quarter effects),
    pooled Post and quarterly event study (reference 2019); (b) monthly entries from non-employment
    into employment (CPSIDP linked month to month), same contrast, pooled Post. October 2025 not
    collected: pairs across it are not formed."""
    d = inp["cps"]
    b = c["bands"]["acs"]
    ex = inp["ex"]
    occ_ix = pd.Series(np.arange(len(ex)), index=ex.occ2010.to_numpy())
    d = d.assign(occ=d.OCC2010.map(occ_ix), m=12 * d.YEAR + d.MONTH - 1,
                 emp=d.EMPSTAT.isin([10, 12]))
    d["age"] = np.where(d.AGE.between(*b["junior"]), 1, np.where(d.AGE.between(*b["senior"]), 0,
                                                                 -1))
    d = d[d.age >= 0]
    d["t"] = 4 * d.YEAR + (d.MONTH - 1) // 3
    win = set(L.qrange(*c["windows"]["qwi_pre"])) | set(L.qrange("2023Q1", "2026Q3"))
    out = {}
    e_ = d[d.emp & d.occ.notna() & d.t.isin(win)]
    cells = e_.groupby(["occ", "age", "t"]).WTFINL.sum() / 3.0
    out["employment"] = _safe(_cps_ppml, c, cells, ex, "t", es=True)
    # entries: non-employed at m-1, employed at m (consecutive months, same CPSIDP)
    k = d[["CPSIDP", "m", "emp"]].rename(columns={"emp": "emp_prev"})
    k["m"] = k.m + 1
    j = d[d.CPSIDP > 0].merge(k[k.CPSIDP > 0], on=["CPSIDP", "m"], how="inner")
    ent = j[(~j.emp_prev) & j.emp & j.occ.notna() & j.t.isin(win)]
    cells2 = ent.groupby(["occ", "age", "t"]).WTFINL.sum()
    out["entries"] = _safe(_cps_ppml, c, cells2, ex, "t", es=False)
    out["note"] = "October 2025 not collected; no pair spans it"
    return out


def _cps_ppml(c: dict, cells: pd.Series, ex: pd.DataFrame, tcol: str, es: bool) -> dict:
    T = sorted(cells.index.get_level_values(tcol).unique())
    full = pd.MultiIndex.from_product([range(len(ex)), [1, 0], T], names=["occ", "age", tcol])
    d = cells.rename("y").reindex(full, fill_value=0.0).reset_index()
    o, a = d.occ.to_numpy(), d.age.to_numpy()
    tix = np.searchsorted(np.array(T), d[tcol].to_numpy())
    d["post"] = (d[tcol] >= L.qparse("2023Q1")).astype(np.int8)
    d["e"] = ex.e.to_numpy()[o]
    d["x"] = d.e * d.post * d.age
    d["jpost"] = (d.post * d.age).astype(float)
    d["fe_oa"], d["fe_ay"], d["fe_oy"] = o * 2 + a, a * len(T) + tix, o * len(T) + tix
    r = {"pooled": _strip(ppml_fit(d, ["x"], H2_FE, "occ"))}
    if es:
        dd = d.copy()
        cols = est.event_columns(dd, tcol, L.qrange("2019Q1", "2019Q4"), exposure="e")
        m = ppml_fit(dd, cols, H2_FE, "occ")
        r["event_study"] = {k: {"beta": m["coef"][k], "se": float(np.sqrt(m["_vcov"].loc[k, k]))}
                            for k in cols}
    return r


# ============================================================================ magnitudes, M1


def magnitudes(c: dict, inp: dict, h1: dict, h2: dict, h3: dict) -> dict:
    """Section 11: missing junior jobs and hires at 2019 levels, the junior wage bill (2021
    dollars), intervals from the coefficient's intervals; the overall employment rate of 22-25s
    beside H2; the lifetime illustration (labelled scenario)."""
    e = inp["ex"].e.to_numpy()
    cells = h2["_cells"]
    N19 = cells[(cells.age == 1) & (cells.year == 2019)].set_index("occ").N.reindex(
        range(len(e))).fillna(0).to_numpy()
    p = inp["acs"]["h2"]
    b = c["bands"]["acs"]
    j = p[(p.year == 2019) & p.AGEP.between(*b["junior"]) & (p.wage21 > 0)]
    earn = j.groupby("occ").apply(lambda g: np.average(g.wage21, weights=g.PWGTP),
                                  include_groups=False).reindex(range(len(e))).fillna(0).to_numpy()
    out = {}
    m2 = of_record(h2)
    for lev in ("90", "95"):
        lo, hi = m2[f"lo{lev}"], m2[f"hi{lev}"]
        out[f"jobs_{lev}"] = est.magnitude_interval(lambda bb: est.missing_jobs(bb, e, N19), lo, hi)
        out[f"wage_bill_{lev}"] = est.magnitude_interval(
            lambda bb: est.wage_bill(bb, e, N19, earn), lo, hi)
    out["jobs"] = est.missing_jobs(m2["beta"], e, N19)
    out["wage_bill"] = est.wage_bill(m2["beta"], e, N19, earn)
    hc = h1["_cells"]
    Eu = _E_vec(hc, inp["E_unit"])
    h19 = hc[(hc.age == 1) & (hc.year == 2019)].groupby(["state", "unit"]).y.sum(min_count=1)
    h19 = h19.reset_index()
    Hs = h19.groupby("unit").y.sum().reindex(range(len(Eu))).fillna(0).to_numpy()   # annual
    m1 = of_record(h1)
    out["hires_per_year"] = est.missing_jobs(m1["beta"], np.nan_to_num(Eu), Hs)
    for lev in ("90", "95"):
        out[f"hires_per_year_{lev}"] = est.magnitude_interval(
            lambda bb: est.missing_jobs(bb, np.nan_to_num(Eu), Hs), m1[f"lo{lev}"], m1[f"hi{lev}"])
    a = inp["acs"]["all"]
    a = a[a.AGEP.between(*b["junior"])]
    er = a.groupby("year").apply(lambda g: np.average(g.emp, weights=g.w), include_groups=False)
    out["employment_rate_22_25"] = {str(k): float(v) for k, v in er.items()}
    mean_earn = float(np.average(j.wage21, weights=j.PWGTP)) if len(j) else np.nan
    lt = c["magnitudes"]["lifetime"]
    out["lifetime_illustration"] = {
        "label": "scenario, not an estimate (section 11)", "annual_earnings_2019_2021usd":
        mean_earn, **{f"loss_{x:g}": est.lifetime_pv(x, mean_earn, lt["years"], lt["rate"])
                      for x in lt["losses"]}}
    out["m1"] = _safe(m1_projection, c, inp, h2)
    return out


def m1_projection(c: dict, inp: dict, h2: dict) -> dict:
    """M1 (accounting, no label): Delta S_{o,y+9} = pi_o Delta J_{o,y}, pi_o = N_{o,31-34,2019} /
    N_{o,22-25,2010}; bands from beta's 90% and 95% intervals crossed with pi's SDR uncertainty;
    by major group; projected years y + 9 for the post years."""
    e = inp["ex"].e.to_numpy()
    b = c["bands"]["acs"]
    rc = inp["acs"]["rep_cells"]
    p = inp["acs"]["h2"]
    R = c["acs"]["replicates"]

    def counts(year, band, rep=False):
        s = p[(p.year == year) & p.AGEP.between(*band)].groupby("occ").PWGTP.sum()
        out = s.reindex(range(len(e))).fillna(0).to_numpy()
        if not rep:
            return out
        r = rc[(rc.year == year) & rc.AGEP.between(*band)].groupby("occ")[
            [f"PWGTP{k}" for k in range(1, R + 1)]].sum().reindex(range(len(e))).fillna(0)
        return out, r.to_numpy()
    N3134, N3134r = counts(2019, b["rung_3134"], True)
    N2225, N2225r = counts(2010, b["junior"], True)
    grp = inp["ex"].major.to_numpy()
    m2 = of_record(h2)
    out = {"pi_by_major": pd.Series(N3134).groupby(grp).sum().div(
        pd.Series(N2225).groupby(grp).sum()).to_dict()}
    for y in c["windows"]["acs_post"]:
        NJ = counts(y, b["junior"])
        z = {"90": est.Z90, "95": est.Z95}
        res = {"central": est.pipeline_m1(m2["beta"], e, NJ, N3134, N2225, grp)["by_group"]
               .to_dict()}
        for lev in ("90", "95"):
            band = est.m1_band(m2[f"lo{lev}"], m2[f"hi{lev}"], e, NJ, N3134, N2225, N3134r,
                               N2225r, z[lev], grp)
            res[f"band_{lev}"] = band.set_index("group").to_dict("index")
        out[f"projected_{y + 9}"] = res
    out["label"] = "accounting projection, no label; ignores re-entry and mid-career entry"
    return out


# ============================================================================ families, run_all


def families(c: dict, res: dict) -> dict:
    """Section 7: Holm over H2, H3 (confirmatory); BH at 10% over H1, S1 (ACS employment) and S2
    (secondary hypotheses family); labels (section 2). H1 and H2 use their test of record, the
    wild score bootstrap p and inverted intervals (P4-a); S1 (QWI) is descriptive (P4-b: its
    matched test failed the real-layout size check at phi = 1), reported with its estimate, p and
    interval, outside the family and without a label."""
    D = c["inference"]["delta"]
    out = {}
    conf = {"H2": of_record(res["h2"]), "H3": res["h3"]["main"]}
    adj = est.holm([conf["H2"]["p"], conf["H3"]["p"]])
    for (k, m), pa in zip(conf.items(), adj, strict=True):
        out[k] = {"p_raw": m["p"], "p_holm": float(pa), "label": est.decide(
            m["lo90"], m["hi90"], float(pa), D[k.lower()], c["inference"]["alpha"])}
    sec = {"H1": (of_record(res["h1"]), D["h1"]), "S1_acs_employment":
           (res["h2"]["s1_acs_employment"], D["s1"]),
           "S2": ({**res["s2"], "p": res["s2"]["p_wild"]} if "p_wild" in res["s2"]
                  else res["s2"], D["s2"])}
    ok = {k: v for k, v in sec.items() if "p" in v[0]}
    q = est.bh([v[0]["p"] for v in ok.values()])
    for (k, (m, d)), qq in zip(ok.items(), q, strict=True):
        out[k] = {"p_raw": m["p"], "q_bh": float(qq), "label": est.decide(
            m["lo90"], m["hi90"], float(qq), d, c["inference"]["bh_level"])}
    q1 = res["h1"]["s1_qwi"]
    out["S1_qwi"] = {"p_raw": q1.get("p"), "label": "descriptive (P4-b; no label, not in the "
                     "secondary family)"}
    return out


def bh_family(entries: dict) -> dict:
    ok = {k: v for k, v in entries.items() if isinstance(v, dict) and "p" in v}
    if not ok:
        return {}
    q = est.bh([v["p"] for v in ok.values()])
    return {k: float(x) for k, x in zip(ok, q, strict=True)}


def run_all(inp: dict, c: dict, B: int | None = None, B_rate: int | None = None,
            R: int | None = None, log=print) -> dict:
    """Every pre-specified estimate (sections 2, 6-11). B, B_rate, R override the resampling
    counts (shape check only; the real run uses the config's 999, 999, 199 and 80)."""
    inf = c["inference"]
    B = B or inf["B_ri"]
    B_rate = B_rate or c["rates"]["B"]
    R = c["acs"]["replicates"] if R is None else R
    res: dict = {}
    timing = {}

    def stage(name, fn, *a):
        t0 = time.time()
        res[name] = _safe(fn, *a)
        timing[name] = round(time.time() - t0, 1)
        log(f"{name}: {timing[name]} s{' ERROR ' + res[name]['error'] if 'error' in res[name] else ''}")
    stage("h1", h1_main, c, inp, B)
    stage("h1_robustness", h1_robustness, c, inp, res["h1"], B_rate)
    stage("s4_qwi", h1_s4, c, inp)
    stage("h2", h2_main, c, inp, B, R)
    inp["_j19"] = res["h2"].get("_j19")
    stage("h2_robustness", h2_robustness, c, inp)
    stage("h3", h3_main, c, inp, B, R)
    stage("h3_robustness", h3_robustness, c, inp)
    stage("s2", s2, c, inp, inf["B_wild"] if B == inf["B_ri"] else B)
    stage("s3", s3, c, inp)
    stage("s4_acs", acs_s4, c, inp)
    stage("s5", acs_s5, c, inp)

    def s6():
        h1c = res["h1"]["_cells"]
        w_u = pd.Series(inp["st"]["emp"], index=inp["st"]["units"]).reindex(h1c.attrs["units"])
        h2c = res["h2"]["_cells"].rename(columns={"N": "y"})
        return {"qwi_hires": s6_levels_panel(h1c, _E_vec(h1c, inp["E_unit"]), w_u.to_numpy(),
                                             c["exposure"]["quintiles"], ["fe_siaq", "fe_sat"],
                                             "unit"),
                "acs_employment": s6_levels_panel(h2c, inp["ex"].e.to_numpy(),
                                                  inp["ex"].w.to_numpy(),
                                                  c["exposure"]["quintiles"], ["fe_oa", "fe_ay"],
                                                  "occ")}
    stage("s6", s6)
    if all("error" not in res[k] for k in ("h1", "h2", "h3")):
        stage("magnitudes", magnitudes, c, inp, res["h1"], res["h2"], res["h3"])
        stage("families", families, c, res)
    res["secondary_bh"] = {
        "s3": bh_family({k: v.get("pooled", {}) for k, v in res["s3"].items()
                         if isinstance(v, dict)}) if "error" not in res["s3"] else {},
        "s4": bh_family({**{f"qwi_{k}": v for k, v in res["s4_qwi"].items()},
                         **{f"acs_{k}": v for k, v in res["s4_acs"].items()}}),
        "s5": bh_family({f"{k}_{h}": v[h] for k, v in res["s5"].items()
                         if isinstance(v, dict) and "error" not in v for h in ("h2", "h3")}),
        "measures": bh_family({f"{h}_{k}": v for h, r in (
            ("h1", res["h1_robustness"]), ("h2", res["h2_robustness"]),
            ("h3", res["h3_robustness"])) if "r15_measures" in r
            for k, v in r["r15_measures"].items()})}
    for k in ("h1", "h2"):
        for kk in [x for x in res[k] if x.startswith("_")]:
            res[k].pop(kk)
    res["timing_s"] = timing
    return res


def config_complete(c: dict) -> list[str]:
    """Open items that block the tag: a non-empty `pending` block or an unpinned derived input."""
    out = [f"pending.{k}" for k in (c.get("pending") or {})]
    out += [f"derived_inputs.{k}" for k, v in c["derived_inputs"].items() if not v]
    return out


def shape_check(B: int = 19, B_rate: int = 3, R: int = 2) -> dict:
    """Section 13 check 7: the full pipeline once on synthetic outcomes with the real files'
    shapes. Prints only stage timings, cell counts and errors; returns error messages and
    timings (no estimate is returned)."""
    c = L.cfg()
    t0 = time.time()
    inp = build_inputs(c, "synthetic")
    t_build = round(time.time() - t0, 1)
    res = run_all(inp, c, B=B, B_rate=B_rate, R=R)

    def errors(x, path=""):
        out = []
        if isinstance(x, dict):
            if "error" in x:
                out.append(f"{path}: {x['error']}")
            for k, v in x.items():
                if k != "error":
                    out += errors(v, f"{path}/{k}")
        elif isinstance(x, list):
            for i, v in enumerate(x):
                out += errors(v, f"{path}[{i}]")
        return out
    return {"build_s": t_build, "timing_s": res["timing_s"], "errors": errors(res),
            "B": B, "B_rate": B_rate, "R": R,
            "counts": {"h1_cells": res["h1"].get("n_cells"), "h1_units": res["h1"].get("n_units"),
                       "h1_states": res["h1"].get("n_states"), "h2_cells": res["h2"].get("n_cells"),
                       "h3_persons": res["h3"].get("main", {}).get("n_obs")},
            "record_keys": {k: sorted(res[k].get("record", {})) for k in ("h1", "h2")},
            "record_fits": {k: res[k].get("record", {}).get("n_fits") for k in ("h1", "h2")},
            "family_keys": sorted(res.get("families", {}))}
