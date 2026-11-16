"""Paper 4 v6 post-freeze exploratory analyses (E1-E3), specified in docs/decisions.md on
2026-11-12 before this script was run. No label, no test of record; frozen code called unchanged.

Run from this worktree, whose data/raw is the pinned view (cut-off = the frozen real run):
  cd <worktree> && PYTHONPATH=src python papers/p4_missing_juniors/analysis/exploratory_v6.py STAGE
STAGE in {e1, e2acs, e2qwi, e3acs, e3qwi}. Outputs in papers/p4_missing_juniors/analysis/exploratory_v6/.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import yaml

from ailabor.analysis import p4_analysis as A
from ailabor.analysis import p4_estimators as est
from ailabor.analysis import p4_load as L

OUT = Path(__file__).resolve().parent / "exploratory_v6"
PRE, POST = [2015, 2016, 2017, 2018, 2019], [2023, 2024]
SEED, B = 20261112, 999


def cfg() -> dict:
    return yaml.safe_load(open(L.io.ROOT / "config" / "p4_prereg.yaml"))


def save(name: str, obj) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump(obj, open(OUT / name, "w"), indent=1, default=float)


def strip(m: dict) -> dict:
    return {k: m[k] for k in ("beta", "se", "p", "lo90", "hi90", "lo95", "hi95", "n_obs")}


# ---------------------------------------------------------------- ACS persons (frozen H2 rules)
def persons(c: dict, y: int, occ_ix: pd.Series, ftfy: bool = False) -> pd.DataFrame:
    a = c["acs"]
    p = L.acs_extract(c, y)
    names = pq.read_schema(p).names
    rel = "RELP" if y < 2019 else "RELSHIPP"
    want = ["AGEP", "ESR", "PWGTP", "OCCP", rel]
    if ftfy:
        want += ["WKHP", "WKW", "WKWN", "WAGP", "COW", "SCH"]
    d = L.numeric_outcomes(pq.read_table(p, columns=[k for k in want if k in names]).to_pandas())
    gqv = a["group_quarters"]["relp_before_2019" if y < 2019 else "relshipp_from_2019"]
    d = d[~d[rel].isin(gqv)]
    d["occp"] = L.occp_code(d.OCCP)
    d["occ2010"] = L.map_occ2010(d.OCCP, y)
    d = d[d.occ2010.notna()].copy()
    d["occ"] = d.occ2010.astype(int).map(occ_ix)
    emp = d.ESR.isin(a["employed_esr"])
    mil = d.occp.astype(float).between(*a["military_occp"])
    d = d[emp & ~mil & d.occ.notna()].copy()
    d["occ"] = d.occ.astype(int)
    d["year"] = y
    if ftfy:
        full_year = (d.WKW == a["full_year_wkw_before_2019"]) if y < 2019 else (
            d.WKWN >= a["full_year_wkwn_from_2019"])
        d["ftfy"] = ((d.WKHP >= a["full_time_hours"]) & full_year & (d.WAGP > 0)
                     & d.COW.isin(a["wage_salary_cow"]) & ~d.SCH.isin(a["enrolled_sch"]))
        d["r_hours"] = d.WKHP >= a["full_time_hours"]
        d["r_fullyear"] = full_year
        d["r_cow"] = d.COW.isin(a["wage_salary_cow"])
        d["r_earn"] = d.WAGP > 0
        d["r_notenrolled"] = ~d.SCH.isin(a["enrolled_sch"])
    return d


def setup(years, ftfy=False):
    c = cfg()
    ex = L.exposure_occ(c)
    occ_ix = pd.Series(np.arange(len(ex)), index=ex.occ2010.to_numpy())
    p = pd.concat([persons(c, y, occ_ix, ftfy) for y in years], ignore_index=True)
    return c, ex, p


def quintile_bins(e, w):
    b = est.weighted_quantile_bins(e, np.nan_to_num(w) + 1e-12, 5)
    return b + (1 if b.min() == 0 else 0)


# ---------------------------------------------------------------- E1
def wls(y, x, w):
    xm, ym = np.average(x, weights=w), np.average(y, weights=w)
    return float(np.sum(w * (x - xm) * (y - ym)) / np.sum(w * (x - xm) ** 2))


def e1() -> None:
    c, ex, p = setup(PRE + POST)
    inp = {"ex": ex}
    res = {}
    cells = A.acs_cells(c, inp, PRE + POST, persons=p)
    res["ppml_all"] = strip(A.ppml_fit(cells, ["x"], A.H2_FE, "occ", y="N"))
    res["n_cells_all"] = int(len(cells))
    b = c["bands"]["acs"]
    p["band"] = np.where(p.AGEP.between(*b["junior"]), "J", np.where(p.AGEP.between(*b["senior"]), "S", ""))
    q = p[p.band != ""].groupby(["occ", "band", "year"]).PWGTP.sum()
    full = pd.MultiIndex.from_product([range(len(ex)), ["J", "S"], PRE + POST])
    q = q.reindex(full, fill_value=0.0)
    pre = q[q.index.get_level_values(2).isin(PRE)].groupby(level=[0, 1]).mean().unstack()
    post = q[q.index.get_level_values(2).isin(POST)].groupby(level=[0, 1]).mean().unstack()
    ok = ((pre > 0).all(axis=1) & (post > 0).all(axis=1)).to_numpy()
    keep = np.flatnonzero(ok)
    sub = cells[cells.occ.isin(keep)]
    res["ppml_455"] = strip(A.ppml_fit(sub, ["x"], A.H2_FE, "occ", y="N"))
    e = ex.e.to_numpy()
    g = (np.log(post.iloc[keep]) - np.log(pre.iloc[keep]))
    gJ, gS, ek = g.J.to_numpy(), g.S.to_numpy(), e[keep]
    wJ, wS = pre.J.to_numpy()[keep], pre.S.to_numpy()[keep]
    major = ex.major.to_numpy()[keep]

    def comps(w, ix=None):
        ix = np.arange(len(ek)) if ix is None else ix
        bJ, bS = wls(gJ[ix], ek[ix], w[ix]), wls(gS[ix], ek[ix], w[ix])
        return {"junior": bJ, "midcareer": -bS, "relative": bJ - bS}
    wC = wJ + wS
    res["components_common"] = comps(wC)
    res["components_junior_weights"] = comps(wJ)
    res["components_midcareer_weights"] = comps(wS)
    res["components_equal_weights"] = comps(np.ones_like(wC))
    loo = {}
    for m in sorted(pd.unique(major)):
        ix = np.flatnonzero(major != m)
        loo[str(m)] = comps(wC, ix)
    res["leave_one_major_out"] = loo
    rel = {k: v["relative"] for k, v in loo.items()}
    mid = {k: v["midcareer"] for k, v in loo.items()}
    res["loo_relative_range"] = [min(rel.values()), max(rel.values())]
    res["loo_midcareer_range"] = [min(mid.values()), max(mid.values())]
    res["loo_junior_range"] = [min(v["junior"] for v in loo.values()), max(v["junior"] for v in loo.values())]
    base = res["components_common"]["relative"]
    res["loo_most_influential"] = max(rel, key=lambda k: abs(rel[k] - base))
    top5 = np.argsort(-wC)[:5]
    res["drop_top5_occ2010"] = [int(x) for x in ex.occ2010.to_numpy()[keep][top5]]
    res["components_drop_top5"] = comps(wC, np.setdiff1d(np.arange(len(ek)), top5))
    rng = np.random.default_rng(SEED)
    n = len(ek)
    draws = []
    for _ in range(B):
        ix = rng.integers(0, n, n)
        draws.append([wls(gJ[ix], ek[ix], wC[ix]), wls(gS[ix], ek[ix], wC[ix])])
    draws = np.array(draws)
    brel = draws[:, 0] - draws[:, 1]
    share = -draws[:, 1] / brel
    res["ratio"] = {"share_point": -wls(gS, ek, wC) / base,
                    "frac_brel_ge0": float(np.mean(brel >= 0)),
                    "frac_abs_brel_lt_0.01": float(np.mean(np.abs(brel) < 0.01)),
                    "share_pct90": [float(np.quantile(share, .05)), float(np.quantile(share, .95))],
                    "share_pct95": [float(np.quantile(share, .025)), float(np.quantile(share, .975))],
                    "share_median": float(np.median(share)),
                    "method": "percentile interval over the 999 pairs-bootstrap draws (seed 20261112)"}
    for nm, v in (("junior", draws[:, 0]), ("midcareer", -draws[:, 1]), ("relative", brel)):
        res[f"{nm}_90"] = [float(np.quantile(v, .05)), float(np.quantile(v, .95))]
        res[f"{nm}_95"] = [float(np.quantile(v, .025)), float(np.quantile(v, .975))]
    exc = np.flatnonzero(~ok)
    tot = (pre.J + pre.S).to_numpy()
    res["excluded"] = {"n": int(len(exc)), "occ2010": [int(x) for x in ex.occ2010.to_numpy()[exc]],
                       "base_employment_share": float(tot[exc].sum() / tot.sum()),
                       "exposure_quantiles": [float(np.quantile(e[exc], qq)) for qq in (0, .25, .5, .75, 1)],
                       "included_exposure_quantiles": [float(np.quantile(e[keep], qq)) for qq in (0, .25, .5, .75, 1)]}
    bins = quintile_bins(e, ex.w.to_numpy())
    rows = []
    for label, occs in (("all", np.arange(len(ex))), ("455", keep)):
        qq = q[q.index.get_level_values(0).isin(occs)].reset_index()
        qq.columns = ["occ", "band", "year", "N"]
        qq["quintile"] = bins[qq.occ.to_numpy()]
        lv = qq.groupby(["band", "quintile", "year"]).N.sum().unstack()
        idx = lv.div(lv[PRE].mean(axis=1), axis=0) * 100
        for (band, qn), r in idx.iterrows():
            rows.append({"sample": label, "band": band, "quintile": int(qn),
                         **{str(y): float(r[y]) for y in PRE + POST}})
    pd.DataFrame(rows).to_csv(OUT / "e1_levels.csv", index=False)
    save("e1.json", res)
    print(json.dumps({k: res[k] for k in ("ppml_all", "ppml_455", "components_common", "ratio",
                                          "loo_relative_range", "loo_most_influential",
                                          "components_drop_top5", "excluded")}, indent=1, default=float))


# ---------------------------------------------------------------- PPML drop classification
def iterative_drop(d: pd.DataFrame, y: str, fe: list[str]) -> np.ndarray:
    """Rows surviving iterated removal of fixed-effect groups whose outcomes are all zero (pyfixest's
    fepois drops these; it does not drop singletons by default, so singletons are kept, a correction
    to the 2026-11-12 specification logged in decisions.md)."""
    keep = np.ones(len(d), bool)
    yv = d[y].to_numpy()
    while True:
        changed = False
        for f in fe:
            g = d[f].to_numpy()
            s = pd.DataFrame({"g": g[keep], "y": yv[keep]}).groupby("g").y.agg(["size", "sum"])
            bad = s.index[s["sum"] == 0]
            m = keep & np.isin(g, bad)
            if m.any():
                keep &= ~m
                changed = True
        if not changed:
            return keep


def e2acs() -> None:
    c, ex, p = setup(PRE + POST, ftfy=True)
    cells = A.acs_cells(c, {"ex": ex}, PRE + POST, persons=p)
    keep = iterative_drop(cells, "N", A.H2_FE)
    zero = (cells.N == 0).to_numpy()
    m = A.ppml_fit(cells, ["x"], A.H2_FE, "occ", y="N")
    res = {"cells": int(len(cells)), "zero": int(zero.sum()), "used_pyfixest": int(m["n_obs"]),
           "dropped_iterative": int((~keep).sum()), "dropped_and_zero": int((~keep & zero).sum()),
           "dropped_nonzero": int((~keep & ~zero).sum()), "zero_retained": int((keep & zero).sum()),
           "residual_other_drops": int(keep.sum() - m["n_obs"])}
    bins = quintile_bins(ex.e.to_numpy(), ex.w.to_numpy())
    b = c["bands"]["acs"]
    p["band"] = np.where(p.AGEP.between(*b["junior"]), "22-25", np.where(p.AGEP.between(*b["senior"]), "35-54", ""))
    p = p[p.band != ""]
    p["quintile"] = bins[p.occ.to_numpy()]
    g = p.groupby(["band", "quintile", "year"])
    t = pd.DataFrame({"weighted": g.apply(lambda s: np.average(s.ftfy, weights=s.PWGTP), include_groups=False),
                      "unweighted": g.ftfy.mean(), "n": g.size()}).reset_index()
    t.to_csv(OUT / "e2_ftfy.csv", index=False)
    save("e2_acs.json", res)
    print(json.dumps(res, indent=1))
    print(t.pivot_table(index=["band", "quintile"], columns="year", values="weighted").round(3))


def qwi_inputs(c):
    ex = L.exposure_occ(c)
    st = L.oews_staffing(c, ex)
    E_u = pd.Series(st["E"], index=st["units"])
    qwi = L.qwi_frame(c, "f", values=["HirN"], real=True, sexes=(0,))
    return {"ex": ex, "st": st, "E_unit": E_u, "qwi": qwi}


def e2qwi() -> None:
    c = cfg()
    inp = qwi_inputs(c)
    cells = A.h1_cells(c, inp)
    miss = cells.y.isna().to_numpy()
    d = cells[~miss]
    keep = np.zeros(len(cells), bool)
    keep[np.flatnonzero(~miss)] = iterative_drop(d, "y", A.H1_FE)
    m = A.ppml_fit(cells, ["x"], A.H1_FE, "unit")
    pos, _ = est.ppml_restricted(cells, "y", A.H1_FE)   # pyfixest's own kept rows (y ~ 1 | fe)
    used = np.zeros(len(cells), bool)
    used[pos] = True
    status = np.where(miss, "missing", np.where(used, "used", np.where(keep, "separation or other",
                                                                          "all-zero FE group")))
    other = int(keep.sum() - m["n_obs"])
    Eu = A._E_vec(cells, inp["E_unit"])
    w_u = pd.Series(inp["st"]["emp"], index=inp["st"]["units"]).reindex(cells.attrs["units"]).to_numpy()
    ok = np.isfinite(Eu)
    qb = np.zeros(len(Eu), int)
    qb[ok] = est.weighted_quantile_bins(Eu[ok], np.nan_to_num(w_u[ok]) + 1e-12, 5)
    qb = qb + (1 if qb[ok].min() == 0 else 0)
    t = pd.DataFrame({"band": np.where(cells.age == 1, "22-24", "35-54"),
                      "quintile": qb[cells.unit.to_numpy()], "period": np.where(cells.post == 1, "post", "pre"),
                      "status": status, "hires": cells.y.fillna(0).to_numpy(),
                      "state": np.asarray(cells.attrs["states"], dtype=object)[cells.state.to_numpy()]})
    tab = t.groupby(["band", "quintile", "period", "status"]).agg(cells=("hires", "size"), hires=("hires", "sum")).reset_index()
    tab.to_csv(OUT / "e2_qwi_flow.csv", index=False)
    res = {"cells": int(len(cells)), "missing": int(miss.sum()), "nonmissing": int((~miss).sum()),
           "dropped_allzero_fe_group": int((~miss & ~keep).sum()), "survive_iterative": int(keep.sum()),
           "used_pyfixest": int(m["n_obs"]), "used_restricted_fit": int(used.sum()),
           "used_not_in_iterative": int((used & ~keep).sum()),
           "dropped_other_separation": other,
           "hires_in_separation_drops": float(np.nansum(cells.y.to_numpy()[keep & ~used])),
           "beta_check": m["beta"],
           "hires_total_nonmissing": float(t.hires[~miss].sum()),
           "hires_in_dropped": float(t.hires[(~miss) & (~keep)].sum())}
    sts = pd.Series(t.state.astype(str))
    for s in sorted(set(sts)):
        if s.lower() in ("ak", "mi"):
            mk = (sts == s).to_numpy()
            res[f"state_{s}"] = {"cells": int(mk.sum()), "missing": int((mk & miss).sum()),
                                 "survive": int((mk & keep).sum()), "used": int((mk & used).sum()),
                                 "used_post": int((mk & used & (cells.post == 1).to_numpy()).sum()),
                                 "post_nonmissing": int((mk & ~miss & (cells.post == 1).to_numpy()).sum())}
    res["states_seen"] = sorted(set(sts))[:60]
    save("e2_qwi.json", res)
    print(json.dumps({k: v for k, v in res.items() if k != "states_seen"}, indent=1, default=float))
    print(tab.groupby(["period", "status"]).agg(cells=("cells", "sum"), hires=("hires", "sum")))


# ---------------------------------------------------------------- E3
def e3acs() -> None:
    years = PRE + [2021, 2022] + POST
    c, ex, p = setup(years)
    inp = {"ex": ex}
    cells = A.acs_cells(c, inp, years, persons=p)
    cols = est.event_columns(cells, "year", 2019, exposure="e")
    m = A.ppml_fit(cells, cols, A.H2_FE, "occ", y="N")
    V = m["_vcov"]
    es = {k: {"beta": float(m["coef"][k]), "se": float(np.sqrt(V.loc[k, k]))} for k in cols}
    c19 = A.acs_cells(c, inp, [2019] + POST, persons=p)
    base19 = strip(A.ppml_fit(c19, ["x"], A.H2_FE, "occ", y="N"))
    save("e3_acs.json", {"event_study_ref2019": es, "baseline2019_pooled": base19})
    print(json.dumps(es, indent=1), json.dumps(base19, indent=1))


def e3qwi() -> None:
    c = cfg()
    inp = qwi_inputs(c)
    pre = L.qrange("2015Q1", "2019Q4")
    post = L.qrange("2020Q1", "2025Q4")
    cells = A.h1_cells(c, inp, pre=pre, post=post, post_from="2020Q1")
    cols = est.event_columns(cells, "year", 2019, exposure="E")
    m = A.ppml_fit(cells, cols, A.H1_FE, "unit")
    V = m["_vcov"]
    es = {k: {"beta": float(m["coef"][k]), "se": float(np.sqrt(V.loc[k, k]))} for k in cols}
    c19 = A.h1_cells(c, inp, pre=L.qrange("2019Q1", "2019Q4"), post=L.qrange("2023Q1", "2025Q4"))
    base19 = strip(A.ppml_fit(c19, ["x"], A.H1_FE, "unit"))
    save("e3_qwi.json", {"event_study_ref2019": es, "baseline2019_pooled": base19,
                         "n_obs_es": int(m["n_obs"])})
    print(json.dumps(es, indent=1), json.dumps(base19, indent=1))


# ---------------------------------------------------------------- E4 (v7, specified 2026-11-12)
def lincomb(m, w: dict) -> dict:
    from scipy import stats
    V = m["_vcov"]
    ks = list(w)
    b = float(sum(w[k] * m["coef"][k] for k in ks))
    var = float(sum(w[a] * w[c] * V.loc[a, c] for a in ks for c in ks))
    se = var ** 0.5
    return {"estimate": b, "se": se, "lo90": b - 1.6449 * se, "hi90": b + 1.6449 * se,
            "lo95": b - 1.96 * se, "hi95": b + 1.96 * se, "p": float(2 * stats.norm.sf(abs(b / se)))}


def e4inc() -> None:
    years = PRE + [2021, 2022] + POST
    c, ex, p = setup(years)
    cells = A.acs_cells(c, {"ex": ex}, years, persons=p)
    cols = est.event_columns(cells, "year", 2019, exposure="e")
    m = A.ppml_fit(cells, cols, A.H2_FE, "occ", y="N")
    res = {"acs": {"mean2324_minus_2022": lincomb(m, {"es_2023": .5, "es_2024": .5, "es_2022": -1}),
                   "2023_minus_2022": lincomb(m, {"es_2023": 1, "es_2022": -1}),
                   "2024_minus_2022": lincomb(m, {"es_2024": 1, "es_2022": -1})}}
    del cells, p
    inp = qwi_inputs(c)
    qc = A.h1_cells(c, inp, pre=L.qrange("2015Q1", "2019Q4"), post=L.qrange("2020Q1", "2025Q4"),
                    post_from="2020Q1")
    qcols = est.event_columns(qc, "year", 2019, exposure="E")
    mq = A.ppml_fit(qc, qcols, A.H1_FE, "unit")
    res["qwi"] = {"mean232425_minus_2022": lincomb(mq, {"es_2023": 1/3, "es_2024": 1/3, "es_2025": 1/3, "es_2022": -1}),
                  **{f"{y}_minus_2022": lincomb(mq, {f"es_{y}": 1, "es_2022": -1}) for y in (2023, 2024, 2025)}}
    save("e4_increment.json", res)
    print(json.dumps(res, indent=1))


def e4bal() -> None:
    c = cfg()
    inp = qwi_inputs(c)
    cells = A.h1_cells(c, inp)
    st = np.asarray(cells.attrs["states"], dtype=object)[cells.state.to_numpy()]
    res = {}
    a = cells[~np.isin(st, ["ak", "mi"])]
    res["drop_ak_mi"] = strip(A.ppml_fit(a, ["x"], A.H1_FE, "unit"))
    ok = a[a.y.notna()]
    g = ok.groupby(["state", "unit", "age", "post"]).size().unstack(["age", "post"], fill_value=0)
    full = g[(g > 0).all(axis=1)].index
    key = pd.MultiIndex.from_frame(a[["state", "unit"]])
    b = a[key.isin(full)]
    res["balanced_support"] = strip(A.ppml_fit(b, ["x"], A.H1_FE, "unit"))
    res["balanced_support"]["n_state_unit_pairs"] = int(len(full))
    res["n_state_unit_pairs_total"] = int(a.groupby(["state", "unit"]).ngroups)
    save("e4_balanced.json", res)
    print(json.dumps(res, indent=1))


def e4acscov() -> None:
    c, ex, p = setup(PRE + POST)
    cells = A.acs_cells(c, {"ex": ex}, PRE + POST, persons=p)
    keep = iterative_drop(cells, "N", A.H2_FE)
    bins = quintile_bins(ex.e.to_numpy(), ex.w.to_numpy())
    t = pd.DataFrame({"band": np.where(cells.age == 1, "22-25", "35-54"), "quintile": bins[cells.occ.to_numpy()],
                      "period": np.where(cells.post == 1, "post", "pre"), "zero": (cells.N == 0).to_numpy(),
                      "dropped": ~keep})
    tab = t.groupby(["band", "quintile", "period"]).agg(cells=("zero", "size"), zero=("zero", "sum"),
                                                        dropped=("dropped", "sum")).reset_index()
    tab.to_csv(OUT / "e4_acs_coverage.csv", index=False)
    print(tab)


# ---------------------------------------------------------------- C1-C4 (v8, specified 2026-11-12/14)
def c1() -> None:
    c, ex, p = setup(PRE + POST)
    b = c["bands"]["acs"]
    p["band"] = np.where(p.AGEP.between(*b["junior"]), "J", np.where(p.AGEP.between(*b["senior"]), "S", ""))
    q = p[p.band != ""].groupby(["occ", "band", "year"]).PWGTP.sum()
    q = q.reindex(pd.MultiIndex.from_product([range(len(ex)), ["J", "S"], PRE + POST]), fill_value=0.0)
    pre = q[q.index.get_level_values(2).isin(PRE)].groupby(level=[0, 1]).mean().unstack()
    post = q[q.index.get_level_values(2).isin(POST)].groupby(level=[0, 1]).mean().unstack()
    keep = np.flatnonzero(((pre > 0).all(axis=1) & (post > 0).all(axis=1)).to_numpy())
    g = np.log(post.iloc[keep]) - np.log(pre.iloc[keep])
    gJ, gS, ek = g.J.to_numpy(), g.S.to_numpy(), ex.e.to_numpy()[keep]
    wC = pre.J.to_numpy()[keep] + pre.S.to_numpy()[keep]
    bJ, bS = wls(gJ, ek, wC), wls(gS, ek, wC)
    rng = np.random.default_rng(SEED)
    n = len(ek)
    dr = []
    for _ in range(B):
        ix = rng.integers(0, n, n)
        dr.append([wls(gJ[ix], ek[ix], wC[ix]), wls(gS[ix], ek[ix], wC[ix])])
    dr = np.array(dr)
    pd.DataFrame({"draw": np.arange(1, B + 1), "b_junior": dr[:, 0], "b_midcareer": dr[:, 1]}).to_csv(
        OUT / "e5_draws.csv", index=False)
    D = -dr[:, 1] - dr[:, 0]
    qq = lambda v, a, b_: [float(np.quantile(v, a)), float(np.quantile(v, b_))]
    old = json.load(open(OUT / "e1.json"))
    brel = dr[:, 0] - dr[:, 1]
    share = -dr[:, 1] / brel
    repro = {"junior_95": qq(dr[:, 0], .025, .975), "midcareer_95": qq(-dr[:, 1], .025, .975),
             "share_pct95": qq(share, .025, .975)}
    ok = (np.allclose(repro["junior_95"], old["junior_95"], atol=1e-12)
          and np.allclose(repro["midcareer_95"], old["midcareer_95"], atol=1e-12)
          and np.allclose(repro["share_pct95"], old["ratio"]["share_pct95"], atol=1e-12))
    res = {"definition": "D = (-b_S) - b_J; D < 0: mid-career contribution more negative than junior slope",
           "n_occupations": int(n), "B": B, "seed": SEED, "b_junior": bJ, "b_midcareer": bS,
           "D": -bS - bJ, "D_90": qq(D, .05, .95), "D_95": qq(D, .025, .975),
           "frac_D_lt_0": float(np.mean(D < 0)), "D_median": float(np.median(D)),
           "corr_bJ_bS": float(np.corrcoef(dr[:, 0], dr[:, 1])[0, 1]),
           "reproduces_e1_draws": bool(ok), "repro": repro}
    save("c1_dominance.json", res)
    print(json.dumps(res, indent=1))


def c2() -> None:
    c = cfg()
    d = L.cps_monthly(c, real=True)
    ex = L.exposure_occ(c)
    inp = {"cps": d, "ex": ex}
    res = {"frozen_reproduced": A._strip(A.s3(c, inp)["employment"]["pooled"])}
    b = c["bands"]["acs"]
    occ_ix = pd.Series(np.arange(len(ex)), index=ex.occ2010.to_numpy())
    d = d.assign(occ=d.OCC2010.map(occ_ix), m=12 * d.YEAR + d.MONTH - 1, emp=d.EMPSTAT.isin([10, 12]))
    d["age"] = np.where(d.AGE.between(*b["junior"]), 1, np.where(d.AGE.between(*b["senior"]), 0, -1))
    d = d[d.age >= 0]
    d["t"] = 4 * d.YEAR + (d.MONTH - 1) // 3
    win = sorted(set(L.qrange(*c["windows"]["qwi_pre"])) | set(L.qrange("2023Q1", "2026Q3")))
    months = d[d.t.isin(win)].groupby("t").MONTH.nunique()
    lab = lambda t: f"{t // 4}Q{t % 4 + 1}"
    res["months_per_quarter"] = {lab(int(t)): int(v) for t, v in months.items()}
    res["quarters_not_3_months"] = {k: v for k, v in res["months_per_quarter"].items() if v != 3}
    res["frozen_divisor"] = 3.0
    e_ = d[d.emp & d.occ.notna() & d.t.isin(win)]
    s = e_.groupby(["occ", "age", "t"]).WTFINL.sum()
    q4 = L.qparse("2025Q4")
    fit = lambda cells, es=False: A._strip(A._cps_ppml(c, cells, ex, "t", es=es)["pooled"])
    res["employment_frozen_div3"] = fit(s / 3.0)
    res["employment_exclude_2025Q4"] = fit((s / 3.0)[s.index.get_level_values("t") != q4])
    res["employment_observed_months"] = fit(s / months.reindex(s.index.get_level_values("t")).to_numpy())
    k = d[["CPSIDP", "m", "emp"]].rename(columns={"emp": "emp_prev"})
    k["m"] = k.m + 1
    j = d[d.CPSIDP > 0].merge(k[k.CPSIDP > 0], on=["CPSIDP", "m"], how="inner")
    ent = j[(~j.emp_prev) & j.emp & j.occ.notna() & j.t.isin(win)]
    cnt = ent.groupby(["YEAR", "MONTH"]).agg(n=("WTFINL", "size"), w=("WTFINL", "sum")).reset_index()
    cnt = cnt[cnt.YEAR >= 2025]
    res["entries_by_month_2025on"] = cnt.to_dict(orient="records")
    eq = ent.groupby("t").agg(n=("WTFINL", "size"), w=("WTFINL", "sum"))
    res["entries_by_quarter"] = {lab(int(t)): {"n": int(r.n), "weighted": float(r.w)} for t, r in eq.iterrows()}
    s2 = ent.groupby(["occ", "age", "t"]).WTFINL.sum()
    res["entries_frozen"] = fit(s2)
    res["entries_exclude_2025Q4"] = fit(s2[s2.index.get_level_values("t") != q4])
    res["entries_months_linked_2025Q4"] = sorted(int(m) for m in ent[ent.t == q4].MONTH.unique())
    dv = {k_: res[k_]["beta"] - res["employment_frozen_div3"]["beta"]
          for k_ in ("employment_exclude_2025Q4", "employment_observed_months")}
    res["employment_shift_vs_frozen"] = dv
    res["deviation3_triggered"] = bool(max(abs(v) for v in dv.values()) > 0.001)
    save("c2_cps.json", res)
    print(json.dumps(res, indent=1, default=float))


def c3() -> None:
    c, ex, p = setup([2022, 2023, 2024])
    out = {}
    for key, yrs in (("c3_avg", [2022, 2023, 2024]), ("c3_2024", [2022, 2024])):
        cells = A.acs_cells(c, {"ex": ex}, yrs, persons=p, post_from=2023)
        main = A._strip(A.ppml_fit(cells, ["x"], A.H2_FE, "occ", y="N"))
        rec = A.wild_record(c, cells, "N", A.H2_FE, "occ", main, c["inference"]["B_wild"], key)
        out[key] = {"years": yrs, "cr1": strip(main), "record": rec}
        print(key, json.dumps(out[key], indent=1, default=float), flush=True)
    out["event_study_cr1"] = json.load(open(OUT / "e4_increment.json"))["acs"]
    save("c3_timing_record.json", out)


def c4() -> None:
    c, ex, p = setup(PRE + POST, ftfy=True)
    b = c["bands"]["acs"]
    p["band"] = np.where(p.AGEP.between(*b["junior"]), "22-25", np.where(p.AGEP.between(*b["senior"]), "35-54", ""))
    p = p[p.band != ""].copy()
    p["quintile"] = quintile_bins(ex.e.to_numpy(), ex.w.to_numpy())[p.occ.to_numpy()]
    p["window"] = np.where(p.year.isin(PRE), "2015-2019", "2023-2024")
    cols = ["r_hours", "r_fullyear", "r_cow", "r_earn", "r_notenrolled", "ftfy"]
    rows = []
    for (bd, qn, wd), s in p.groupby(["band", "quintile", "window"]):
        w = s.PWGTP.to_numpy(float)
        rows.append({"band": bd, "quintile": int(qn), "window": wd, "n": len(s),
                     **{k: float(np.average(s[k].to_numpy(float), weights=w)) for k in cols}})
    for (bd, wd), s in p.groupby(["band", "window"]):
        w = s.PWGTP.to_numpy(float)
        rows.append({"band": bd, "quintile": 0, "window": wd, "n": len(s),
                     **{k: float(np.average(s[k].to_numpy(float), weights=w)) for k in cols}})
    t = pd.DataFrame(rows)
    t.to_csv(OUT / "c4_restrictions.csv", index=False)
    print(t.round(3).to_string())


if __name__ == "__main__":
    {"e1": e1, "e2acs": e2acs, "e2qwi": e2qwi, "e3acs": e3acs, "e3qwi": e3qwi,
     "e4inc": e4inc, "e4bal": e4bal, "e4acscov": e4acscov, "c1": c1, "c2": c2, "c3": c3, "c4": c4}[sys.argv[1]]()
