"""Paper 4 v9 post-freeze exploratory checks V9-C1, C3-C8, specified in docs/decisions.md on
2026-11-16 before this script was run (V9-C2, the simulations, is sims_v9.py). No label, no test of
record changes; frozen code is called unchanged.

Run from the pinned raw view (the p4-v2 worktree, whose data/raw is the view of the frozen run):
  cd ~/ai-labor-wt-p4v2 && PYTHONPATH=src taskset -c 7 python <this file> STAGE
STAGE in {c1, c3, c4a, c4c, c5, c6, c7, c8}. Outputs in exploratory_v9/ next to this file.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ[_k] = "1"

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exploratory_v6 as X6  # noqa: E402

from ailabor.analysis import p4_analysis as A  # noqa: E402
from ailabor.analysis import p4_dryrun as dr  # noqa: E402
from ailabor.analysis import p4_estimators as est  # noqa: E402
from ailabor.analysis import p4_load as L  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "exploratory_v9"
PRE, POST = X6.PRE, X6.POST
SEED = 20261116


def save(name: str, obj) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump(obj, open(OUT / name, "w"), indent=1, default=float)


def guard() -> None:
    if dr.mem_available_gb() < dr.MIN_MEM_GB:
        raise SystemExit("MemAvailable below 40 GB")
    dr.start_mem_watchdog()


def strip(m: dict) -> dict:
    return X6.strip(m)


def qq(v, a, b):
    return [float(np.quantile(v, a)), float(np.quantile(v, b))]


def wald(b: np.ndarray, V: np.ndarray, R: np.ndarray, df2: int) -> dict:
    from scipy import stats
    r = R @ b
    W = float(r @ np.linalg.pinv(R @ V @ R.T) @ r)
    k = R.shape[0]
    return {"F": W / k, "df1": k, "df2": df2, "p": float(stats.f.sf(W / k, k, df2))}


def lin(b: np.ndarray, V: np.ndarray, w: np.ndarray) -> dict:
    from scipy import stats
    est_ = float(w @ b)
    se = float(np.sqrt(w @ V @ w))
    return {"estimate": est_, "se": se, "lo95": est_ - 1.96 * se, "hi95": est_ + 1.96 * se,
            "lo90": est_ - 1.6449 * se, "hi90": est_ + 1.6449 * se,
            "p": float(2 * stats.norm.sf(abs(est_ / se)))}


# ---------------------------------------------------------------- V9-C1
def c1() -> None:
    d = pd.read_csv(HERE / "exploratory_v6" / "e5_draws.csv")
    old = json.load(open(HERE / "exploratory_v6" / "c1_dominance.json"))
    C = d.b_midcareer.to_numpy() + d.b_junior.to_numpy()
    point = old["b_midcareer"] + old["b_junior"]
    res = {"definition": "b_S + b_J (b_S mid-career growth slope, b_J junior slope); > 0 iff the "
                         "mid-career share of a negative relative slope exceeds one-half",
           "source": "exploratory_v6/e5_draws.csv (999 draws, seed 20261112, regenerated 2026-11-14)",
           "point": point, "ci90": qq(C, .05, .95), "ci95": qq(C, .025, .975),
           "frac_positive": float(np.mean(C > 0)), "B": int(len(C)),
           "equals_minus_D": bool(np.isclose(point, -old["D"]) and np.isclose(np.mean(C > 0), old["frac_D_lt_0"]))}
    save("c1_majority.json", res)
    print(json.dumps(res, indent=1))


# ---------------------------------------------------------------- V9-C3
def c3() -> None:
    guard()
    c = X6.cfg()
    d = L.cps_monthly(c, real=True)
    ex = L.exposure_occ(c)
    occ_ix = pd.Series(np.arange(len(ex)), index=ex.occ2010.to_numpy())
    bins = X6.quintile_bins(ex.e.to_numpy(), ex.w.to_numpy())
    d = d.assign(occ=d.OCC2010.map(occ_ix), m=12 * d.YEAR + d.MONTH - 1, emp=d.EMPSTAT.isin([10, 12]))
    d["t"] = 4 * d.YEAR + (d.MONTH - 1) // 3
    win = sorted(set(L.qrange(*c["windows"]["qwi_pre"])) | set(L.qrange("2023Q1", "2026Q3")))
    collected = set(d.m.unique())
    nxt = d[["CPSIDP", "m"]][d.CPSIDP > 0].assign(m=lambda z: z.m - 1, found=True).drop_duplicates(["CPSIDP", "m"])
    s = d[d.t.isin(win) & d.MISH.isin([1, 2, 3, 5, 6, 7]) & (d.m + 1).isin(collected) & (d.CPSIDP > 0)]
    s = s.assign(band=np.where(s.AGE.between(22, 25), "22-25", np.where(s.AGE.between(35, 53), "35-53", "")))
    s = s[s.band != ""]
    s = s.merge(nxt, on=["CPSIDP", "m"], how="left")
    s["found"] = s.found.fillna(False).astype(bool)
    s["quintile"] = np.where(s.occ.notna(), bins[s.occ.fillna(0).astype(int).to_numpy()], 0)
    s["period"] = np.where(s.t >= L.qparse("2023Q1"), "post", "pre")
    rows = []
    for keys, g in s.groupby(["band", "quintile", "period"]):
        rows.append({"band": keys[0], "quintile": int(keys[1]), "period": keys[2], "n": len(g),
                     "rate_w": float(np.average(g.found, weights=g.WTFINL)), "rate_u": float(g.found.mean())})
    for keys, g in s.groupby(["band", "period"]):
        rows.append({"band": keys[0], "quintile": -1, "period": keys[1], "n": len(g),
                     "rate_w": float(np.average(g.found, weights=g.WTFINL)), "rate_u": float(g.found.mean())})
    t = pd.DataFrame(rows)
    t.to_csv(OUT / "c3_linkage.csv", index=False)
    mish = s.groupby(["band", "period", "MISH"]).apply(
        lambda g: pd.Series({"n": len(g), "rate_w": np.average(g.found, weights=g.WTFINL)}), include_groups=False).reset_index()
    mish.to_csv(OUT / "c3_linkage_mish.csv", index=False)
    # entries re-fitted with inverse linkage-rate weights (band x quintile x period of the month-m record)
    b = c["bands"]["acs"]
    d["age"] = np.where(d.AGE.between(*b["junior"]), 1, np.where(d.AGE.between(*b["senior"]), 0, -1))
    d = d[d.age >= 0]
    k = d[["CPSIDP", "m", "emp", "occ", "AGE"]].rename(columns={"emp": "emp_prev", "occ": "occ_prev", "AGE": "age_prev"})
    k["m"] = k.m + 1
    j = d[d.CPSIDP > 0].merge(k[k.CPSIDP > 0], on=["CPSIDP", "m"], how="inner")
    ent = j[(~j.emp_prev) & j.emp & j.occ.notna() & j.t.isin(win)].copy()
    fit = lambda cells: A._strip(A._cps_ppml(c, cells, ex, "t", es=False)["pooled"])
    res = {"entries_frozen": fit(ent.groupby(["occ", "age", "t"]).WTFINL.sum())}
    # backward linkage rate of the entry's own month-m record: among month-m records whose
    # rotation had them in sample at m-1 (MISH 2-4, 6-8) with m-1 collected, the share linked
    # to an m-1 record, by band x quintile of the current occupation x period (fixed before running)
    prv = d[["CPSIDP", "m"]][d.CPSIDP > 0].assign(m=lambda z: z.m + 1, back=True).drop_duplicates(["CPSIDP", "m"])
    sb = d[d.t.isin(win) & d.MISH.isin([2, 3, 4, 6, 7, 8]) & (d.m - 1).isin(collected) & (d.CPSIDP > 0) & d.occ.notna()]
    sb = sb.merge(prv, on=["CPSIDP", "m"], how="left")
    sb["back"] = sb.back.fillna(False).astype(bool)
    sb = sb.assign(band=np.where(sb.age == 1, "22-25", "35-54"), quintile=bins[sb.occ.astype(int).to_numpy()],
                   period=np.where(sb.t >= L.qparse("2023Q1"), "post", "pre"))
    rate = sb.groupby(["band", "quintile", "period"]).apply(lambda g: np.average(g.back, weights=g.WTFINL), include_groups=False)
    rate.rename("rate_back_w").reset_index().to_csv(OUT / "c3_backward_linkage.csv", index=False)
    key = pd.MultiIndex.from_arrays([np.where(ent.age == 1, "22-25", "35-54"), bins[ent.occ.astype(int).to_numpy()],
                                     np.where(ent.t >= L.qparse("2023Q1"), "post", "pre")])
    r = rate.reindex(key).to_numpy()
    ok = np.isfinite(r) & (r > 0)
    ent = ent[ok].assign(wadj=ent.WTFINL.to_numpy()[ok] / r[ok])
    res["entries_inverse_linkage"] = fit(ent.groupby(["occ", "age", "t"]).wadj.sum())
    res["n_entries"] = int(ok.sum())
    res["note"] = ("entries weighted by 1 / backward linkage rate of their month-m record (band x "
                   "quintile of the current occupation x period)")
    save("c3_linkage.json", res)
    print(t.round(4).to_string(), json.dumps(res, indent=1, default=float))


# ---------------------------------------------------------------- V9-C4
def _minor_of_occ2010() -> pd.Series:
    p18, p10 = L._soc_maps()
    a = pd.concat([p18, p10])
    a = a[a.soc.str.match(r"^\d\d-\d")]
    return a.assign(minor=a.soc.str[:4]).groupby("occ2010").minor.agg(lambda s: s.value_counts().index[0])


def _feeders() -> pd.DataFrame:
    x10 = pd.read_parquet(L.P3 / "census2010_to_occ2010.parquet")
    x18 = pd.read_parquet(L.P3 / "census2018_to_occ2010.parquet")
    n10 = x10.groupby("occ2010").census2010.nunique()
    # 2012 vintage: the 2012 code where the row has one, else the unchanged 2010 code (as _occ_maps)
    n12 = x10.assign(c12=x10.census2012.where(x10.census2012.notna(), x10.census2010)).groupby("occ2010").c12.nunique()
    n18 = x18.groupby("occ2010").census2018.nunique()
    f = pd.DataFrame({"n2010": n10, "n2012": n12, "n2018": n18}).fillna(0).astype(int)
    f["stable"] = (f.n2010 == 1) & (f.n2012 == 1) & (f.n2018 == 1)
    return f


def _cells_from(p: pd.DataFrame, grp: np.ndarray, e_grp: np.ndarray, years) -> pd.DataFrame:
    b = X6.cfg()["bands"]["acs"]
    p = p.assign(age=np.where(p.AGEP.between(*b["junior"]), 1, np.where(p.AGEP.between(*b["senior"]), 0, -1)))
    p = p[p.age >= 0]
    p = p.assign(g=grp[p.occ.to_numpy()])
    p = p[p.g >= 0]
    N = p.groupby(["g", "age", "year"]).PWGTP.sum()
    G = len(e_grp)
    full = pd.MultiIndex.from_product([range(G), [1, 0], sorted(years)], names=["occ", "age", "year"])
    N.index = N.index.set_names(["occ", "age", "year"])
    cells = N.rename("N").reindex(full, fill_value=0.0).reset_index()
    cells["occ"] = cells.occ.astype(int)
    return A.finish_acs_cells(cells, None, list(years), 2023, exposure=np.asarray(e_grp, float))


def c4a() -> None:
    guard()
    c, ex, p = X6.setup(PRE + POST)
    res = {}
    # (a) SOC minor groups
    mn = ex.occ2010.map(_minor_of_occ2010())
    codes, labels = pd.factorize(mn)
    w = ex.w.fillna(0).to_numpy()
    e = ex.e.to_numpy()
    e_g = np.array([np.average(e[codes == k], weights=w[codes == k] + 1e-12) for k in range(len(labels))])
    cells = _cells_from(p, codes, e_g, PRE + POST)
    m = strip(A.ppml_fit(cells, ["x"], A.H2_FE, "occ", y="N"))
    m["record"] = A.wild_record(c, cells, "N", A.H2_FE, "occ", m, c["inference"]["B_wild"], "v9c4_minor")
    res["minor_groups"] = {"n_groups": int(len(labels)), "n_unmapped_occ": int((codes < 0).sum()),
                           "sd_exposure_groups_empweighted": float(np.sqrt(np.cov(e_g, aweights=np.bincount(codes[codes >= 0], weights=w[codes >= 0])))),
                           **m}
    print("minor", json.dumps(res["minor_groups"], indent=1, default=float), flush=True)
    # (b) stable OCC2010 cells
    f = _feeders().reindex(ex.occ2010.to_numpy())
    stable = f.stable.fillna(False).to_numpy().astype(bool)
    G = int(stable.sum())
    remap = -np.ones(len(ex), int)
    remap[np.flatnonzero(stable)] = np.arange(G)
    sub = _cells_from(p, remap, e[stable], PRE + POST)   # contiguous codes for the stable cells
    m = strip(A.ppml_fit(sub, ["x"], A.H2_FE, "occ", y="N"))
    m["record"] = A.wild_record(c, sub, "N", A.H2_FE, "occ", m, c["inference"]["B_wild"], "v9c4_stable")
    res["stable"] = {"n_stable": G, "n_merged": int(len(ex) - G), **m}
    # merged cells and their employment shares
    bnd = c["bands"]["acs"]
    p["band"] = np.where(p.AGEP.between(*bnd["junior"]), "22-25", np.where(p.AGEP.between(*bnd["senior"]), "35-54", ""))
    p["window"] = np.where(p.year.isin(PRE), "pre", "post")
    q = p[p.band != ""].groupby(["occ", "band", "window"]).PWGTP.sum() / p[p.band != ""].groupby(["band", "window"]).PWGTP.sum()
    q = q.unstack(["band", "window"]).fillna(0)
    q.columns = [f"{a}_{b}" for a, b in q.columns]
    lst = pd.DataFrame({"occ2010": ex.occ2010.to_numpy(), "n2010": f.n2010.to_numpy(), "n2012": f.n2012.to_numpy(),
                        "n2018": f.n2018.to_numpy(), "stable": stable, "e": e}).join(q, how="left")
    lst.to_csv(OUT / "c4_crosswalk_cells.csv", index=False)
    res["merged_share"] = {k: float(lst.loc[~lst.stable, k].sum()) for k in q.columns}
    # 2017 -> 2018 coding change: log change of employment (both bands) by stable vs merged
    n17 = p[p.year == 2017].groupby("occ").PWGTP.sum()
    n18 = p[p.year == 2018].groupby("occ").PWGTP.sum()
    dl = np.log(n18.reindex(range(len(ex)))) - np.log(n17.reindex(range(len(ex))))
    for nm, mk in (("stable", stable), ("merged", ~stable)):
        v = dl[mk].replace([np.inf, -np.inf], np.nan).dropna()
        res[f"dlog_2017_2018_{nm}"] = {"n": int(len(v)), "quantiles": [float(v.quantile(x)) for x in (.05, .25, .5, .75, .95)],
                                        "share_abs_gt_0.5": float((v.abs() > 0.5).mean())}
    save("c4_crosswalk.json", res)
    print(json.dumps({k: v for k, v in res.items()}, indent=1, default=float))


def c4c() -> None:
    guard()
    c = X6.cfg()
    inp = X6.qwi_inputs(c)
    st = inp["st"]
    cov = st["coverage"].copy()
    rows = []
    for r in cov.itertuples():
        ms = [m for m in str(r.members).split(",") if m and m != "nan"]
        for m in ms:     # as oews_staffing: each member's unit gets total / len(members)
            u = L.unit_of(m, "17")
            if u is None:
                continue
            n = len(ms)
            rows.append({"unit": u, "total": r.total / n, "mapped": r.mapped / n, "broad": r.broad / n,
                         "detailed_published": r.detailed_published / n})
    cu = pd.DataFrame(rows).groupby("unit").sum()
    cu["cov_direct"] = cu.mapped / cu.total
    cu["cov_fallback"] = cu.broad / cu.total
    cu["cov_any"] = (cu.mapped + cu.broad) / cu.total
    cu = cu.reindex(st["units"])
    cu.to_csv(OUT / "c4_industry_coverage.csv")
    w = cu.total.to_numpy()
    res = {"n_units": int(len(cu)),
           "cov_any_quantiles_empweighted": [float(est.weighted_quantile(cu.cov_any.to_numpy(), w, x)) for x in (.05, .1, .25, .5)],
           "units_below_0.9": int((cu.cov_any < 0.9).sum()), "units_below_0.8": int((cu.cov_any < 0.8).sum()),
           "fallback_share_empweighted": float(np.average(cu.cov_fallback, weights=w))}
    cells = A.h1_cells(c, inp)
    units = cells.attrs["units"]
    cv = cu.cov_any.reindex(units).to_numpy()
    res["all_units"] = strip(A.ppml_fit(cells, ["x"], A.H1_FE, "unit"))
    for th in (0.9, 0.8):
        keep = np.flatnonzero(cv >= th)
        sub = cells[np.isin(cells.unit.to_numpy(), keep)]
        res[f"drop_below_{th}"] = {**strip(A.ppml_fit(sub, ["x"], A.H1_FE, "unit")), "n_units": int(len(keep))}
        print(th, res[f"drop_below_{th}"], flush=True)
    # hires in industries without staffing weights (published cells, both windows, both bands)
    f = inp["qwi"]
    f = f[f.sex == 0] if "sex" in f.columns else f
    f = f.assign(t=4 * f.year + f.quarter - 1)
    qs = set(L.qrange(*c["windows"]["qwi_pre"])) | set(L.qrange(*c["windows"]["qwi_post"]))
    bands = c["bands"]["qwi"]
    ages = set(bands["junior"]) | set(bands["senior"])
    f = f[f.t.isin(qs) & f.agegrp.isin(ages)]
    u = f.industry.map(lambda i: L.unit_of(i, "22"))
    has = u.notna() & u.isin(inp["E_unit"].index)
    h = pd.to_numeric(f.HirN, errors="coerce")
    res["hires_share_no_staffing"] = float(h[~has].sum() / h.sum())
    res["n_industries_no_staffing"] = int(f.industry[~has].nunique())
    res["hires_share_no_staffing_junior"] = float(h[~has & f.agegrp.isin(set(bands["junior"]))].sum()
                                                  / h[f.agegrp.isin(set(bands["junior"]))].sum())
    res["industries_no_staffing"] = sorted(map(str, f.industry[~has].unique()))
    save("c4_coverage.json", res)
    print(json.dumps(res, indent=1, default=float))


# ---------------------------------------------------------------- V9-C5
def _rep_sums(c: dict, ex: pd.DataFrame, years) -> pd.DataFrame:
    """Weighted employment of juniors and mid-career workers by occupation and year under PWGTP and
    the 80 replicate weights (frozen H2 person rules of exploratory_v6.persons)."""
    a = c["acs"]
    occ_ix = pd.Series(np.arange(len(ex)), index=ex.occ2010.to_numpy())
    reps = [f"PWGTP{r}" for r in range(1, c["acs"]["replicates"] + 1)]
    b = c["bands"]["acs"]
    out = []
    for y in years:
        pth = L.acs_extract(c, y)
        names = pq.read_schema(pth).names
        rel = "RELP" if y < 2019 else "RELSHIPP"
        d = L.numeric_outcomes(pq.read_table(pth, columns=[k for k in ["AGEP", "ESR", "PWGTP", "OCCP", rel] + reps if k in names]).to_pandas())
        gqv = a["group_quarters"]["relp_before_2019" if y < 2019 else "relshipp_from_2019"]
        d = d[~d[rel].isin(gqv)]
        d["occp"] = L.occp_code(d.OCCP)
        d["occ2010"] = L.map_occ2010(d.OCCP, y)
        d = d[d.occ2010.notna()].copy()
        d["occ"] = d.occ2010.astype(int).map(occ_ix)
        emp = d.ESR.isin(a["employed_esr"])
        mil = d.occp.astype(float).between(*a["military_occp"])
        d = d[emp & ~mil & d.occ.notna()].copy()
        d["occ"] = d.occ.astype(int)  # as X6.persons: .map() leaves float64 until unmatched rows are dropped
        d = d.assign(band=np.where(d.AGEP.between(*b["junior"]), "J", np.where(d.AGEP.between(*b["senior"]), "S", "")))
        d = d[d.band != ""]
        s = d.groupby(["occ", "band"])[["PWGTP"] + reps].sum()
        s["year"] = y
        out.append(s.reset_index())
        del d
    return pd.concat(out, ignore_index=True)


def _decomp(s: pd.DataFrame, wcol: str, n_occ: int, e: np.ndarray, keep: np.ndarray | None = None):
    q = s.set_index(["occ", "band", "year"])[wcol]
    q = q.reindex(pd.MultiIndex.from_product([range(n_occ), ["J", "S"], PRE + POST]), fill_value=0.0)
    pre = q[q.index.get_level_values(2).isin(PRE)].groupby(level=[0, 1]).mean().unstack()
    post = q[q.index.get_level_values(2).isin(POST)].groupby(level=[0, 1]).mean().unstack()
    if keep is None:
        keep = np.flatnonzero(((pre > 0).all(axis=1) & (post > 0).all(axis=1)).to_numpy())
    pr, po = pre.iloc[keep], post.iloc[keep]
    ok = ((pr > 0).all(axis=1) & (po > 0).all(axis=1)).to_numpy()
    g = np.log(po[ok]) - np.log(pr[ok])
    ek = e[keep][ok]
    wC = (pr.J + pr.S).to_numpy()[ok]
    bJ, bS = X6.wls(g.J.to_numpy(), ek, wC), X6.wls(g.S.to_numpy(), ek, wC)
    return {"bJ": bJ, "bS": bS, "brel": bJ - bS, "maj": bS + bJ, "share": -bS / (bJ - bS),
            "n": int(ok.sum())}, keep


def c5() -> None:
    guard()
    c = X6.cfg()
    ex = L.exposure_occ(c)
    e = ex.e.to_numpy()
    s = _rep_sums(c, ex, PRE + POST)
    base, keep = _decomp(s, "PWGTP", len(ex), e)
    reps = [_decomp(s, f"PWGTP{r}", len(ex), e, keep)[0] for r in range(1, c["acs"]["replicates"] + 1)]
    R = len(reps)
    sdr = {k: float(np.sqrt(4 / R * sum((r[k] - base[k]) ** 2 for r in reps))) for k in ("bJ", "bS", "brel", "maj", "share")}
    res = {"base": base, "sdr_se": sdr, "n_rep_with_all_455": int(sum(r["n"] == base["n"] for r in reps))}
    # occupation pairs-bootstrap SEs from the stored draws, for comparison
    dd = pd.read_csv(HERE / "exploratory_v6" / "e5_draws.csv")
    res["occ_bootstrap_sd"] = {"bJ": float(dd.b_junior.std()), "bS": float(dd.b_midcareer.std()),
                               "brel": float((dd.b_junior - dd.b_midcareer).std()),
                               "maj": float((dd.b_junior + dd.b_midcareer).std())}
    # major-group cluster bootstrap on the 455 occupations (common weights, PWGTP)
    q = s.set_index(["occ", "band", "year"]).PWGTP.reindex(pd.MultiIndex.from_product([range(len(ex)), ["J", "S"], PRE + POST]), fill_value=0.0)
    pre = q[q.index.get_level_values(2).isin(PRE)].groupby(level=[0, 1]).mean().unstack().iloc[keep]
    post = q[q.index.get_level_values(2).isin(POST)].groupby(level=[0, 1]).mean().unstack().iloc[keep]
    g = np.log(post) - np.log(pre)
    gJ, gS, ek = g.J.to_numpy(), g.S.to_numpy(), e[keep]
    wC = (pre.J + pre.S).to_numpy()
    major = pd.factorize(ex.major.to_numpy()[keep])[0]
    M = major.max() + 1
    members = [np.flatnonzero(major == m) for m in range(M)]
    rng = np.random.default_rng(SEED)
    D = []
    for _ in range(999):
        ix = np.concatenate([members[k] for k in rng.integers(0, M, M)])
        D.append([X6.wls(gJ[ix], ek[ix], wC[ix]), X6.wls(gS[ix], ek[ix], wC[ix])])
    D = np.array(D)
    bj, bs = D[:, 0], D[:, 1]
    res["major_bootstrap"] = {"n_groups": int(M), "B": 999, "seed": SEED,
                              "junior_95": qq(bj, .025, .975), "midcareer_contrib_95": qq(-bs, .025, .975),
                              "relative_95": qq(bj - bs, .025, .975), "maj_95": qq(bs + bj, .025, .975),
                              "maj_90": qq(bs + bj, .05, .95), "frac_maj_pos": float(np.mean(bs + bj > 0)),
                              "share_95": qq(-bs / (bj - bs), .025, .975),
                              "sd": {"bJ": float(bj.std(ddof=1)), "bS": float(bs.std(ddof=1)),
                                     "brel": float((bj - bs).std(ddof=1)), "maj": float((bj + bs).std(ddof=1))}}
    save("c5_decomp_inference.json", res)
    print(json.dumps(res, indent=1, default=float))


# ---------------------------------------------------------------- V9-C6
def _band_cells(p: pd.DataFrame, n_occ: int, e: np.ndarray, bands: list[tuple], years) -> pd.DataFrame:
    lab = np.full(len(p), -1)
    for k, (lo, hi) in enumerate(bands):
        lab[p.AGEP.between(lo, hi).to_numpy()] = k
    p = p.assign(b=lab)
    p = p[p.b >= 0]
    N = p.groupby(["occ", "b", "year"]).PWGTP.sum()
    full = pd.MultiIndex.from_product([range(n_occ), range(len(bands)), sorted(years)], names=["occ", "b", "year"])
    d = N.rename("N").reindex(full, fill_value=0.0).reset_index()
    yrs = np.array(sorted(years))
    yix = np.searchsorted(yrs, d.year.to_numpy())
    o, b = d.occ.to_numpy(), d.b.to_numpy()
    d["post"] = (d.year >= 2023).astype(np.int8)
    d["fe_oa"] = o * len(bands) + b
    d["fe_ay"] = b * len(yrs) + yix
    d["fe_oy"] = o * len(yrs) + yix
    for k in range(1, len(bands)):
        d[f"x{k}"] = e[o] * d.post * (b == k)
    return d


def c6() -> None:
    guard()
    c, ex, p = X6.setup(PRE + POST)
    e = ex.e.to_numpy()
    res = {}
    specs = {"a": [(35, 54), (22, 25), (26, 34), (55, 64)],
             "b": [(35, 39), (22, 25), (40, 44), (45, 49), (50, 54)]}
    for nm, bands in specs.items():
        d = _band_cells(p, len(ex), e, bands, PRE + POST)
        xs = [f"x{k}" for k in range(1, len(bands))]
        m = A.ppml_fit(d, xs, A.H2_FE, "occ", y="N")
        b = np.array([m["coef"][k] for k in xs])
        V = m["_vcov"].loc[xs, xs].to_numpy()
        G = len(ex)
        lab = [f"{lo}-{hi}" for lo, hi in bands[1:]]
        r = {"reference": f"{bands[0][0]}-{bands[0][1]}", "slopes": {l_: {"beta": float(b[i]), "se": float(np.sqrt(V[i, i]))} for i, l_ in enumerate(lab)},
             "n_obs": int(m["n_obs"])}
        if nm == "a":   # order: 22-25, 26-34, 55-64
            r["contrasts"] = {"22-25 minus 26-34": lin(b, V, np.array([1, -1, 0.])),
                              "22-25 minus 55-64": lin(b, V, np.array([1, 0, -1.])),
                              "26-34 minus 55-64": lin(b, V, np.array([0, 1, -1.]))}
            r["wald_all_zero"] = wald(b, V, np.eye(3), G - 1)
            r["wald_all_equal"] = wald(b, V, np.array([[1, -1, 0.], [1, 0, -1.]]), G - 1)
        else:           # order: 22-25, 40-44, 45-49, 50-54 (reference 35-39)
            r["junior_vs_subband"] = {"35-39": lin(b, V, np.array([1, 0, 0, 0.])),
                                      "40-44": lin(b, V, np.array([1, -1, 0, 0.])),
                                      "45-49": lin(b, V, np.array([1, 0, -1, 0.])),
                                      "50-54": lin(b, V, np.array([1, 0, 0, -1.]))}
            r["wald_subbands_equal"] = wald(b, V, np.array([[0, 1, 0, 0.], [0, 0, 1, 0.], [0, 0, 0, 1.]]), G - 1)
        res[nm] = r
        print(nm, json.dumps(r, indent=1, default=float), flush=True)
    save("c6_bands.json", res)


# ---------------------------------------------------------------- V9-C7
def c7() -> None:
    import pyfixest as pf
    guard()
    c, ex, p = X6.setup(PRE + POST, ftfy=True)
    b = c["bands"]["acs"]
    p = p.assign(age=np.where(p.AGEP.between(*b["junior"]), 1, np.where(p.AGEP.between(*b["senior"]), 0, -1)))
    p = p[p.age >= 0]
    cols = ["ftfy", "r_hours", "r_fullyear", "r_cow", "r_earn", "r_notenrolled"]
    for k in cols:
        p[k + "_w"] = p[k].astype(float) * p.PWGTP
    g = p.groupby(["occ", "age", "year"])
    cells = g[[k + "_w" for k in cols] + ["PWGTP"]].sum().reset_index()
    for k in cols:
        cells[k] = cells[k + "_w"] / cells.PWGTP
    yrs = np.array(PRE + POST)
    yix = np.searchsorted(yrs, cells.year.to_numpy())
    o, a = cells.occ.to_numpy(), cells.age.to_numpy()
    cells["post"] = (cells.year >= 2023).astype(int)
    cells["x"] = ex.e.to_numpy()[o] * cells.post * a
    cells["fe_oa"], cells["fe_ay"], cells["fe_oy"] = o * 2 + a, a * len(yrs) + yix, o * len(yrs) + yix
    res = {}
    for k in cols:
        m = pf.feols(f"{k} ~ x | fe_oa + fe_ay + fe_oy", data=cells, weights="PWGTP", vcov={"CRV1": "occ"})
        ci = m.confint(alpha=0.05)
        res[k] = {"beta": float(m.coef()["x"]), "se": float(m.se()["x"]), "p": float(m.pvalue()["x"]),
                  "lo95": float(ci.loc["x"].iloc[0]), "hi95": float(ci.loc["x"].iloc[1]), "n_cells": int(m._N)}
    res["note"] = "cell-level WLS = person-level weighted LPM with cell regressors; CR1 by occupation"
    save("c7_selection_gradient.json", res)
    print(json.dumps(res, indent=1, default=float))


# ---------------------------------------------------------------- V9-C8
def c8() -> None:
    guard()
    c = X6.cfg()
    inp = X6.qwi_inputs(c)
    cells = A.h1_cells(c, inp, pre=L.qrange("2015Q1", "2019Q4"), post=L.qrange("2020Q1", "2025Q4"),
                       post_from="2020Q1")
    refs = L.qrange(*c["windows"]["qwi_es_refs"])
    cols = est.event_columns(cells, "t", refs, exposure="E")
    m = A.ppml_fit(cells, cols, A.H1_FE, "unit")
    V = m["_vcov"]
    lab = lambda t: f"{t // 4}Q{t % 4 + 1}"
    es = {lab(int(k[3:])): {"beta": float(m["coef"][k]), "se": float(np.sqrt(V.loc[k, k]))} for k in cols}
    save("c8_quarterly_es.json", {"refs": [lab(t) for t in refs], "event_study": es, "n_obs": int(m["n_obs"]),
                                  "inference": "CR1 by bridged industry unit"})
    rows = [{"t": int(k[3:]), "reference": False, "estimate": float(m["coef"][k]), "se": float(np.sqrt(V.loc[k, k]))} for k in cols]
    rows += [{"t": int(t), "reference": True, "estimate": 0.0, "se": 0.0} for t in refs]
    tt = pd.DataFrame(rows).sort_values("t")
    tt["date"] = [f"{t // 4}-{3 * (t % 4) + 2:02d}-15" for t in tt.t]
    for lv, z in (("0.9", 1.6449), ("0.95", 1.96)):
        tt[f"lower_{lv}"], tt[f"upper_{lv}"] = tt.estimate - z * tt.se, tt.estimate + z * tt.se
    tt.to_csv(OUT / "c8_quarterly_es.csv", index=False)
    print(json.dumps({k: v for k, v in es.items() if k.startswith("2022")}, indent=1))


# ---------------------------------------------------------------- v9.1 (c): major-group clusters
def c9() -> None:
    guard()
    c, ex, p = X6.setup(PRE + POST)
    cells = A.acs_cells(c, {"ex": ex}, PRE + POST, persons=p)
    mg = pd.factorize(ex.major.to_numpy())[0]
    cells["mg"] = mg[cells.occ.to_numpy()]
    occ = strip(A.ppml_fit(cells, ["x"], A.H2_FE, "occ", y="N"))
    m = strip(A.ppml_fit(cells, ["x"], A.H2_FE, "mg", y="N"))
    m["record"] = A.wild_record(c, cells, "N", A.H2_FE, "mg", m, c["inference"]["B_wild"], "v91_major")
    m["n_clusters"] = int(mg.max() + 1)
    save("c9_major_clusters.json", {"occupation_cr1": occ, "major_group": m})
    print(json.dumps({"occupation_cr1": occ, "major_group": m}, indent=1, default=float))


if __name__ == "__main__":
    {"c9": c9, "c1": c1, "c3": c3, "c4a": c4a, "c4c": c4c, "c5": c5, "c6": c6, "c7": c7, "c8": c8}[sys.argv[1]]()
