"""Paper 4 v9.4 post-result checks V94-1 to V94-6 (docs/decisions.md 2026-11-18, logged before
computing). Exploratory: no label, no test of record changes; frozen code is called unchanged.

  cd ~/ai-labor-wt-p4v2 && PYTHONPATH=src nice -n 10 taskset -c <free core in 15-19> \
      python ~/ai-labor-wt-p4v8/papers/p4_missing_juniors/analysis/exploratory_v94.py STAGE
STAGE in {m1, m2, m3, m4, m5, m6}. Outputs in exploratory_v94/ next to this file.
"""
from __future__ import annotations

import json
import os
import sys
import zipfile
from pathlib import Path

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ[_k] = "1"

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exploratory_v6 as X6  # noqa: E402
import exploratory_v9 as X9  # noqa: E402

from ailabor.analysis import p4_analysis as A  # noqa: E402
from ailabor.analysis import p4_estimators as est  # noqa: E402
from ailabor.analysis import p4_load as L  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "exploratory_v94"
PRE, POST = X6.PRE, X6.POST
ALL_YEARS = PRE + [2021, 2022] + POST
SEED = 20261118
B_MG = 99_999
MAJOR_TITLES = {
    "11": "Management", "13": "Business and financial operations", "15": "Computer and mathematical",
    "17": "Architecture and engineering", "19": "Life, physical and social science",
    "21": "Community and social service", "23": "Legal", "25": "Educational instruction and library",
    "27": "Arts, design, entertainment, sports and media", "29": "Healthcare practitioners and technical",
    "31": "Healthcare support", "33": "Protective service", "35": "Food preparation and serving",
    "37": "Building and grounds cleaning and maintenance", "39": "Personal care and service",
    "41": "Sales and related", "43": "Office and administrative support", "45": "Farming, fishing and forestry",
    "47": "Construction and extraction", "49": "Installation, maintenance and repair", "51": "Production",
    "53": "Transportation and material moving"}


def save(name: str, obj) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump(obj, open(OUT / name, "w"), indent=1, default=float)


def with_mg(cells: pd.DataFrame, ex: pd.DataFrame) -> pd.DataFrame:
    mg = pd.factorize(ex.major.to_numpy())[0]
    cells["mg"] = mg[cells.occ.to_numpy()]
    return cells


def scores_b0(cells: pd.DataFrame, cluster: str) -> np.ndarray:
    """Cluster score contributions S_g at the restricted fit b0 = 0 (the statistic of the test of record)."""
    d = cells.assign(_off_wild=0.0)
    pos, mu0 = est.ppml_restricted(d, "N", A.H2_FE, offset="_off_wild")
    xv = d["x"].to_numpy(float)
    xt = est.partial_out(xv[pos], [d[f].to_numpy()[pos] for f in A.H2_FE], mu0)[:, 0]
    cl = d[cluster].to_numpy()[pos]
    return np.bincount(cl, weights=xt * (d["N"].to_numpy(float)[pos] - mu0), minlength=int(d[cluster].max()) + 1)


def kish(S: np.ndarray) -> float:
    s2 = S * S
    return float(s2.sum() ** 2 / np.sum(s2 * s2))


# ---------------------------------------------------------------- V94-1
def m1() -> None:
    X9.guard()
    c, ex, p = X6.setup(PRE + POST)
    cells = with_mg(A.acs_cells(c, {"ex": ex}, PRE + POST, persons=p), ex)
    del p
    beta = X6.strip(A.ppml_fit(cells, ["x"], A.H2_FE, "occ", y="N"))["beta"]
    S = scores_b0(cells, "mg")
    So = scores_b0(cells, "occ")
    codes = pd.factorize(ex.major.to_numpy())[1]
    n_occ = np.bincount(pd.factorize(ex.major.to_numpy())[0])
    k1 = json.load(open(HERE / "exploratory_v92" / "k1_major_stable.json"))["leave_one_major_out"]["fits"]
    share = S * S / np.sum(S * S)
    rows = []
    for g, code in enumerate(codes):
        b_out = k1[str(code)]["beta"]
        rows.append({"major": str(code), "title": MAJOR_TITLES.get(str(code), ""), "n_occ": int(n_occ[g]),
                     "score": float(S[g]), "score_sq_share": float(share[g]),
                     "beta_without": float(b_out), "change": float(b_out - beta)})
    rows.sort(key=lambda r: -r["score_sq_share"])
    res = {"beta": beta, "groups": rows, "kish_effective_groups": kish(S), "G": int(len(S)),
           "top3_score_sq_share": float(sum(r["score_sq_share"] for r in rows[:3])),
           "sum_scores_sign": float(np.sign(S.sum())),
           "share_of_score_sum_from_negative_groups": float(S[S < 0].sum() / S.sum()) if S.sum() != 0 else None,
           "kish_effective_occupations": kish(So), "n_occupations": int(len(So)),
           "top10_occ_score_sq_share": float(np.sort(So * So)[::-1][:10].sum() / np.sum(So * So))}
    save("m1_influence.json", res)
    pd.DataFrame(rows).to_csv(OUT / "m1_influence.csv", index=False)
    print(json.dumps({k: v for k, v in res.items() if k != "groups"}, indent=1), flush=True)
    for r in rows[:6]:
        print(r)


# ---------------------------------------------------------------- V94-2
def supt(m: dict, cols: list[str], rng: np.random.Generator, n: int = 200_000) -> dict:
    V = m["_vcov"].loc[cols, cols].to_numpy(float)
    b = np.array([m["coef"][k] for k in cols], float)
    se = np.sqrt(np.diag(V))
    Z = rng.multivariate_normal(np.zeros(len(cols)), V, size=n, method="cholesky")
    crit = float(np.quantile(np.max(np.abs(Z / se), axis=1), 0.95))
    return {"crit95": crit, "pointwise_crit95": 1.959964,
            "band": {k: {"beta": float(b[i]), "se": float(se[i]), "lo": float(b[i] - crit * se[i]),
                         "hi": float(b[i] + crit * se[i])} for i, k in enumerate(cols)}}


def m2() -> None:
    X9.guard()
    c, ex, p = X6.setup(ALL_YEARS)
    out = {}
    for key, yrs, pf in (("a_2024_minus_2023", [2023, 2024], 2024),
                         ("b_mean2324_minus_2022", [2022, 2023, 2024], 2023),
                         ("c_2024_minus_2022", [2022, 2024], 2024)):
        cells = with_mg(A.acs_cells(c, {"ex": ex}, yrs, persons=p, post_from=pf), ex)
        mg_cr1 = X6.strip(A.ppml_fit(cells, ["x"], A.H2_FE, "mg", y="N"))
        occ_cr1 = X6.strip(A.ppml_fit(cells, ["x"], A.H2_FE, "occ", y="N"))
        rec = A.wild_record(c, cells, "N", A.H2_FE, "mg", mg_cr1, B_MG, f"v94_mg_{key[0]}")
        pv = rec["p"]
        r = {"years": yrs, "post_from": pf, "cr1_major": mg_cr1, "cr1_occ": occ_cr1,
             "record_major": {**rec, "p_mcse": float(np.sqrt(pv * (1 - pv) / B_MG))}}
        if key.startswith("a_"):
            r["record_occ"] = A.wild_record(c, cells, "N", A.H2_FE, "occ", occ_cr1, c["inference"]["B_wild"],
                                            "v94_occ_a")
        out[key] = r
        print(key, json.dumps(r, indent=1, default=float), flush=True)
    # path-level evidence: sup-t bands for the all-years path
    cells = with_mg(A.acs_cells(c, {"ex": ex}, ALL_YEARS, persons=p), ex)
    cols = est.event_columns(cells, "year", 2019, exposure="e")
    rng = np.random.default_rng(SEED)
    out["supt"] = {}
    for cl in ("occ", "mg"):
        m = A.ppml_fit(cells, cols, A.H2_FE, cl, y="N")
        out["supt"][cl] = supt(m, cols, rng)
        print(cl, out["supt"][cl]["crit95"], flush=True)
    save("m2_timing_major.json", out)


# ---------------------------------------------------------------- V94-3
def _titles(df: pd.DataFrame) -> pd.Series:
    return df.drop_duplicates("census").set_index("census").title


def m3() -> None:
    X9.guard()
    c, ex, p = X6.setup(PRE + POST)
    b = c["bands"]["acs"]
    p = p[p.AGEP.between(*b["junior"]) | p.AGEP.between(*b["senior"])]
    tot = p.groupby(["occ", "year"]).PWGTP.sum().unstack().reindex(range(len(ex))).fillna(0.0)
    w = tot[PRE].mean(axis=1).to_numpy()
    e = ex.e.to_numpy()
    eb = np.average(e, weights=w)
    v = w * (e - eb) ** 2
    vs, ws = v / v.sum(), w / w.sum()
    with np.errstate(divide="ignore", invalid="ignore"):
        d1718 = np.log(tot[2018].to_numpy()) - np.log(tot[2017].to_numpy())
    I = L.io.paths()["interim"] / "p3"
    x10 = pd.read_parquet(I / "census2010_to_occ2010.parquet")
    x18 = pd.read_parquet(I / "census2018_to_occ2010.parquet")
    t10 = _titles(pd.read_parquet(I / "census2010_soc_patterns.parquet"))
    t18 = _titles(pd.read_parquet(I / "census2018_soc_patterns.parquet"))
    x10 = x10.assign(c12=x10.census2012.where(x10.census2012.notna(), x10.census2010))
    order = np.argsort(-vs)
    top = order[:20]
    rows = []
    for o in top:
        occ = int(ex.occ2010.to_numpy()[o])
        a10 = sorted(set(x10.census2010[x10.occ2010 == occ]))
        a12 = sorted(set(x10.c12[x10.occ2010 == occ]))
        a18 = sorted(set(x18.census2018[x18.occ2010 == occ]))
        rows.append({"occ2010": occ, "major": str(ex.major.to_numpy()[o]), "e": float(e[o]),
                     "emp_share": float(ws[o]), "v_share": float(vs[o]),
                     "codes_2010": " ".join(map(str, a10)), "codes_2012": " ".join(map(str, a12)),
                     "codes_2018": " ".join(map(str, a18)),
                     "titles_2012": " | ".join(str(t10.get(k, "")) for k in a12),
                     "titles_2018": " | ".join(str(t18.get(k, "")) for k in a18),
                     "merged": bool(len(a10) > 1 or len(a12) > 1 or len(a18) > 1),
                     "dlog_2017_2018": float(d1718[o])})
    rest = np.setdiff1d(np.arange(len(ex)), top)
    fin = np.isfinite(d1718)
    res = {"top20": rows, "cum_v_share": float(vs[top].sum()), "cum_emp_share": float(ws[top].sum()),
           "median_abs_dlog_other": float(np.median(np.abs(d1718[rest][fin[rest]]))),
           "iqr_dlog_other": [float(np.quantile(d1718[rest][fin[rest]], .25)),
                              float(np.quantile(d1718[rest][fin[rest]], .75))],
           "n_top_merged": int(sum(r["merged"] for r in rows)),
           "weights": "both bands' 2015-2019 mean employment (all 475 occupations)"}
    save("m3_concordance.json", res)
    pd.DataFrame(rows).to_csv(OUT / "m3_concordance_top20.csv", index=False)
    allt = pd.DataFrame({"census": sorted(set(t10.index) | set(t18.index))})
    allt["title_2010"] = allt.census.map(t10)
    allt["title_2018"] = allt.census.map(t18)
    allt.to_csv(OUT / "m3_census_titles.csv", index=False)
    print(json.dumps({k: v for k, v in res.items() if k != "top20"}, indent=1), flush=True)
    for r in rows:
        print(r["occ2010"], round(r["v_share"], 3), r["codes_2012"], "->", r["codes_2018"], r["titles_2018"][:80])


# ---------------------------------------------------------------- V94-4
def _w2019() -> pd.Series:
    z = L.io.latest_pull("p4_oews_2019_ind") / "oesm19in4.zip"
    with zipfile.ZipFile(z) as f:
        d = pd.read_excel(f.open("oesm19in4/national_owner_M2019_dl.xlsx"), dtype=str)
    d = d[(d.o_group == "detailed") & d.own_code.isin(["5", "123"])]
    # Suppressed ("**") is unknown, not zero: left missing, as oews_weights() leaves the May 2021 file, so the
    # frozen builder imputes it (cell mean, else equal weights). A code suppressed in every ownership stays
    # missing (min_count=1). decisions.md 2026-11-20.
    emp = pd.to_numeric(d.tot_emp.str.replace(",", ""), errors="coerce")
    return pd.Series(emp.values, index=d.occ_code.values).groupby(level=0).sum(min_count=1).rename("emp")


def m4() -> None:
    X9.guard()
    from ailabor.build import exposure as BX
    c = X6.cfg()
    ex = L.exposure_occ(c)
    I = L.io.paths()["interim"] / "p3"
    p18 = pd.read_parquet(I / "census2018_soc_patterns.parquet")
    p10 = pd.read_parquet(I / "census2010_soc_patterns.parquet")
    c18 = pd.read_parquet(I / "census2018_to_occ2010.parquet").rename(columns={"census2018": "census"})
    c10 = pd.read_parquet(I / "census2010_to_occ2010.parquet").rename(columns={"census2010": "census"})
    seen = set(pd.read_parquet(I / "cps_occ_to_occ2010.parquet").occ2010) - {9920, 9999}
    elo = BX.eloundou_soc(pd.read_csv(L.io.latest_pull("eloundou_gpts") / "occ_level.csv"))
    w21 = BX.oews_weights(pd.read_csv(L.io.latest_pull("oews_2021_national") / "national_May2021_dl.csv",
                                      dtype=str, encoding="utf-8-sig"))
    w19 = _w2019()

    def score(w):
        o = BX.to_occ2010(elo, [(p18, c18), (p10, c10)], w, seen, "eloundou")
        emp = BX.occ2010_employment(w, p18, c18)
        raw = o.assign(occ2010=o.occ2010.astype(int)).drop_duplicates("occ2010").set_index("occ2010").eloundou_human_beta
        emp.index = emp.index.astype(int)
        z = L._std(raw, emp.reindex(raw.index))
        return z.reindex(ex.occ2010.to_numpy()).to_numpy(), o

    e21, o21 = score(w21)
    e19, o19 = score(w19)
    e = ex.e.to_numpy()
    res = {"rebuild_2021_max_abs_diff": float(np.nanmax(np.abs(e21 - e))),
           "n_missing_2019": int(np.isnan(e19).sum()),
           "corr_2019_2021": float(np.corrcoef(e19[~np.isnan(e19)], e[~np.isnan(e19)])[0, 1]),
           "max_abs_diff": float(np.nanmax(np.abs(e19 - e))),
           "share_abs_diff_gt_0.1": float(np.nanmean(np.abs(e19 - e) > 0.1)),
           "soc_weight_2019_matched_share": float(w19[w19.index.isin(elo.soc)].sum() / w19.sum()),
           "n_soc_suppressed_all_ownerships_2019": int(w19.isna().sum()),
           "suppressed_socs_2019": sorted(w19.index[w19.isna()].tolist()),
           "n_cells_weights_fully_imputed_2019": int((o19.drop_duplicates("occ2010").eloundou_wt_imputed == 1).sum()),
           "n_cells_weights_fully_imputed_2021": int((o21.drop_duplicates("occ2010").eloundou_wt_imputed == 1).sum())}
    top = np.argsort(-np.nan_to_num(np.abs(e19 - e)))[:5]
    res["largest_diffs"] = [{"occ2010": int(ex.occ2010.to_numpy()[i]), "e2021": float(e[i]), "e2019": float(e19[i])}
                            for i in top]
    print(json.dumps(res, indent=1), flush=True)
    e19f = np.where(np.isnan(e19), e, e19)
    res["n_filled_with_2021"] = int(np.isnan(e19).sum())
    _, _, p = X6.setup(PRE + POST)
    cells = with_mg(A.acs_cells(c, {"ex": ex}, PRE + POST, persons=p, exposure=e19f), ex)
    del p
    occ = X6.strip(A.ppml_fit(cells, ["x"], A.H2_FE, "occ", y="N"))
    mg = X6.strip(A.ppml_fit(cells, ["x"], A.H2_FE, "mg", y="N"))
    rec = A.wild_record(c, cells, "N", A.H2_FE, "occ", occ, c["inference"]["B_wild"], "v94_w2019")
    res.update(cr1_occ=occ, cr1_major=mg, record_occ=rec)
    save("m4_weights2019.json", res)
    print(json.dumps({k: res[k] for k in ("cr1_occ", "cr1_major", "record_occ")}, indent=1, default=float))


# ---------------------------------------------------------------- V94-5
def m5() -> None:
    X9.guard()
    c = X6.cfg()
    ex = L.exposure_occ(c)
    s = X9._rep_sums(c, ex, PRE + POST)
    bins = X6.quintile_bins(ex.e.to_numpy(), ex.w.to_numpy())
    s["quintile"] = bins[s.occ.to_numpy()]
    R = c["acs"]["replicates"]
    cols = ["PWGTP"] + [f"PWGTP{r}" for r in range(1, R + 1)]
    g = s.groupby(["band", "quintile", "year"])[cols].sum()
    pre = g[g.index.get_level_values(2).isin(PRE)].groupby(level=[0, 1]).mean()
    post = g[g.index.get_level_values(2).isin(POST)].groupby(level=[0, 1]).mean()
    idx = post / pre * 100
    rows = []
    for q in range(1, 6):
        J, S = idx.loc[("J", q)], idx.loc[("S", q)]
        for nm, v in (("juniors 22-25", J), ("mid-career 35-54", S), ("difference", J - S)):
            th = float(v["PWGTP"])
            se = float(np.sqrt(4 / R * np.sum((v[cols[1:]].to_numpy(float) - th) ** 2)))
            rows.append({"band": nm, "quintile": q, "index": th, "sdr_se": se, "lo95": th - 1.96 * se,
                         "hi95": th + 1.96 * se})
    save("m5_levels_sdr.json", {"rows": rows, "R": R, "note": "survey sampling of the counts only; occupations fixed"})
    pd.DataFrame(rows).to_csv(OUT / "m5_levels_sdr.csv", index=False)
    print(pd.DataFrame(rows).to_string())


# ---------------------------------------------------------------- V94-6
def m6() -> None:
    X9.guard()
    c = X6.cfg()
    d = L.cps_monthly(c, real=True)
    ex = L.exposure_occ(c)
    b = c["bands"]["acs"]
    occ_ix = pd.Series(np.arange(len(ex)), index=ex.occ2010.to_numpy())
    d = d.assign(occ=d.OCC2010.map(occ_ix), emp=d.EMPSTAT.isin([10, 12]))
    d["age"] = np.where(d.AGE.between(*b["junior"]), 1, np.where(d.AGE.between(*b["senior"]), 0, -1))
    d = d[(d.age >= 0) & d.emp & d.occ.notna()].copy()
    d["occ"] = d.occ.astype(int)
    d["t"] = 4 * d.YEAR + (d.MONTH - 1) // 3
    win = sorted(set(L.qrange(*c["windows"]["qwi_pre"])) | set(L.qrange("2023Q1", "2024Q4")))
    s = (d[d.t.isin(win)].groupby(["occ", "age", "t"]).WTFINL.sum() / 3.0)
    mg = pd.factorize(ex.major.to_numpy())[0]
    res = {"cps_2023_24": {}}
    T = sorted(s.index.get_level_values("t").unique())
    full = pd.MultiIndex.from_product([range(len(ex)), [1, 0], T], names=["occ", "age", "t"])
    dd = s.rename("y").reindex(full, fill_value=0.0).reset_index()
    o, a = dd.occ.to_numpy(), dd.age.to_numpy()
    tix = np.searchsorted(np.array(T), dd.t.to_numpy())
    dd["post"] = (dd.t >= L.qparse("2023Q1")).astype(np.int8)
    dd["e"] = ex.e.to_numpy()[o]
    dd["x"] = dd.e * dd.post * dd.age
    dd["fe_oa"], dd["fe_ay"], dd["fe_oy"] = o * 2 + a, a * len(T) + tix, o * len(T) + tix
    dd["mg"] = mg[o]
    for cl in ("occ", "mg"):
        res["cps_2023_24"][cl] = A._strip(A.ppml_fit(dd, ["x"], A.H2_FE, cl))
    assert abs(A._strip(A._cps_ppml(c, s, ex, "t", es=False)["pooled"])["beta"]
               - res["cps_2023_24"]["occ"]["beta"]) < 1e-10
    c_, ex_, p = X6.setup(PRE + POST)
    cells = with_mg(A.acs_cells(c, {"ex": ex}, PRE + POST, persons=p), ex)
    res["acs_2023_24"] = {cl: X6.strip(A.ppml_fit(cells, ["x"], A.H2_FE, cl, y="N")) for cl in ("occ", "mg")}
    res["cps_quarters"] = len(T)
    save("m6_acs_cps.json", res)
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    {"m1": m1, "m2": m2, "m3": m3, "m4": m4, "m5": m5, "m6": m6}[sys.argv[1]]()
