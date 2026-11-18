"""Paper 4 v9.2 post-freeze checks V92-1, V92-3, V92-4 (docs/decisions.md 2026-11-17, fixed before
running; V92-2 is sims_v92.py). No label, no test of record changes; frozen code is called unchanged.

  cd ~/ai-labor-wt-p4v2 && PYTHONPATH=src nice -n 10 taskset -c 1 python <this file> STAGE
STAGE in {k1, k3, k4}. Outputs in exploratory_v92/ next to this file.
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
import exploratory_v9 as X9  # noqa: E402

from ailabor.analysis import p4_analysis as A  # noqa: E402
from ailabor.analysis import p4_estimators as est  # noqa: E402
from ailabor.analysis import p4_load as L  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "exploratory_v92"
PRE, POST = X6.PRE, X6.POST
SEED = 20261117
B_STABLE = 99_999


def save(name: str, obj) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump(obj, open(OUT / name, "w"), indent=1, default=float)


def qq(v, a, b):
    return [float(np.quantile(v, a)), float(np.quantile(v, b))]


# ---------------------------------------------------------------- V92-1
def k1() -> None:
    X9.guard()
    c, ex, p = X6.setup(PRE + POST)
    cells = A.acs_cells(c, {"ex": ex}, PRE + POST, persons=p)
    mg = pd.factorize(ex.major.to_numpy())[0]
    cells["mg"] = mg[cells.occ.to_numpy()]
    m = X6.strip(A.ppml_fit(cells, ["x"], A.H2_FE, "mg", y="N"))
    r = A.wild_record(c, cells, "N", A.H2_FE, "mg", m, B_STABLE, "v92_major_B99999")
    pv = r["p"]
    res = {"beta": m["beta"], "major_cr1": m,
           "record_B99999": {**r, "p_mcse": float(np.sqrt(pv * (1 - pv) / B_STABLE)),
                             "p_mc95": [float(pv - 1.96 * np.sqrt(pv * (1 - pv) / B_STABLE)),
                                        float(pv + 1.96 * np.sqrt(pv * (1 - pv) / B_STABLE))]},
           "record_B999_v91": {"p": 0.04904904904904905, "p_mcse": float(np.sqrt(0.049049 * 0.950951 / 999)),
                               "source": "exploratory_v9/c9_major_clusters.json"}}
    print(json.dumps(res["record_B99999"], indent=1, default=float), flush=True)
    # leave one major group out (frozen PPML, CR1 by occupation)
    logo = {}
    for g in range(mg.max() + 1):
        keep = cells.mg.to_numpy() != g
        sub = cells[keep]
        logo[str(ex.major.to_numpy()[np.flatnonzero(mg == g)[0]])] = X6.strip(
            A.ppml_fit(sub, ["x"], A.H2_FE, "occ", y="N"))
    b = np.array([v["beta"] for v in logo.values()])
    res["leave_one_major_out"] = {"range": [float(b.min()), float(b.max())],
                                  "argmin": list(logo)[int(b.argmin())], "argmax": list(logo)[int(b.argmax())],
                                  "fits": {k: {kk: v[kk] for kk in ("beta", "se", "lo95", "hi95")} for k, v in logo.items()}}
    res["group_sizes"] = {"n_occ": np.bincount(mg).tolist()}
    save("k1_major_stable.json", res)
    print(json.dumps({k: v for k, v in res.items() if k != "leave_one_major_out"}, indent=1, default=float))
    print(res["leave_one_major_out"]["range"], res["leave_one_major_out"]["argmin"], res["leave_one_major_out"]["argmax"])


# ---------------------------------------------------------------- V92-3
def persons_x(c: dict, y: int, occ_ix: pd.Series) -> tuple[pd.DataFrame, dict]:
    """X6.persons (frozen H2 person rules) plus SCHL and NATIVITY; also the weighted share of
    employed civilians whose OCCP has no OCC2010 map (unmatched mass)."""
    a = c["acs"]
    pth = L.acs_extract(c, y)
    names = pq.read_schema(pth).names
    rel = "RELP" if y < 2019 else "RELSHIPP"
    want = ["AGEP", "ESR", "PWGTP", "OCCP", rel, "SCHL", "NATIVITY"]
    d = L.numeric_outcomes(pq.read_table(pth, columns=[k for k in want if k in names]).to_pandas())
    gqv = a["group_quarters"]["relp_before_2019" if y < 2019 else "relshipp_from_2019"]
    d = d[~d[rel].isin(gqv)]
    d["occp"] = L.occp_code(d.OCCP)
    d["occ2010"] = L.map_occ2010(d.OCCP, y)
    emp = d.ESR.isin(a["employed_esr"])
    mil = d.occp.astype(float).between(*a["military_occp"])
    civ = emp & ~mil & d.occp.notna()
    um = {"year": y, "unmatched_share_w": float(d.PWGTP[civ & d.occ2010.isna()].sum() / d.PWGTP[civ].sum()),
          "unmatched_codes": sorted(map(str, d.occp[civ & d.occ2010.isna()].unique()))[:50]}
    d = d[d.occ2010.notna()].copy()
    d["occ"] = d.occ2010.astype(int).map(occ_ix)
    emp = d.ESR.isin(a["employed_esr"])
    mil = d.occp.astype(float).between(*a["military_occp"])
    no_exp = float(d.PWGTP[emp & ~mil & d.occ.isna()].sum() / d.PWGTP[emp & ~mil].sum())
    um["mapped_no_exposure_share_w"] = no_exp
    d = d[emp & ~mil & d.occ.notna()].copy()
    d["occ"] = d.occ.astype(int)
    d["year"] = y
    d["ba"] = (pd.to_numeric(d.SCHL, errors="coerce") >= 21).astype(int)
    d["native"] = (pd.to_numeric(d.NATIVITY, errors="coerce") == 1).astype(int)
    return d[["AGEP", "PWGTP", "occ", "year", "ba", "native"]], um


def es_fit(c, ex, p, years, cl: str = "occ", mg=None) -> dict:
    cells = A.acs_cells(c, {"ex": ex}, years, persons=p)
    if mg is not None:
        cells["mg"] = mg[cells.occ.to_numpy()]
    cols = est.event_columns(cells, "year", 2019, exposure="e")
    m = A.ppml_fit(cells, cols, A.H2_FE, cl, y="N")
    es = {k: {"beta": float(m["coef"][k]), "se": float(np.sqrt(m["_vcov"].loc[k, k]))} for k in cols}
    inc = X6.lincomb(m, {"es_2024": 1, "es_2023": -1})
    return {"es": es, "inc_2024_minus_2023": inc, "n_obs": int(m["n_obs"])}


def pooled(c, ex, p) -> dict:
    cells = A.acs_cells(c, {"ex": ex}, PRE + POST, persons=p)
    return X6.strip(A.ppml_fit(cells, ["x"], A.H2_FE, "occ", y="N"))


def k3() -> None:
    X9.guard()
    c = X6.cfg()
    ex = L.exposure_occ(c)
    occ_ix = pd.Series(np.arange(len(ex)), index=ex.occ2010.to_numpy())
    years_all = PRE + [2021, 2022] + POST
    parts, um = [], []
    for y in years_all:
        d, u = persons_x(c, y, occ_ix)
        parts.append(d)
        um.append(u)
        print(y, u["unmatched_share_w"], flush=True)
    p = pd.concat(parts, ignore_index=True)
    del parts
    mg = pd.factorize(ex.major.to_numpy())[0]
    res = {"unmatched_mass": um}
    # (i) the 2024 - 2023 increment, all years, CR1 by occupation and by major group
    res["all_years_occ"] = es_fit(c, ex, p, years_all)
    res["all_years_major"] = es_fit(c, ex, p, years_all, cl="mg", mg=mg)
    print("inc", res["all_years_occ"]["inc_2024_minus_2023"], res["all_years_major"]["inc_2024_minus_2023"], flush=True)
    # (ii) subgroups on the frozen years
    fy = PRE + POST
    q = p[p.year.isin(fy)]
    b = c["bands"]["acs"]
    groups = {"all": q, "native": q[q.native == 1], "foreign_born": q[q.native == 0],
              "ba_plus": q[q.ba == 1], "less_than_ba": q[q.ba == 0]}
    res["subgroups"] = {}
    for nm, g in groups.items():
        res["subgroups"][nm] = {"pooled": pooled(c, ex, g), **es_fit(c, ex, g, fy)}
        r = res["subgroups"][nm]
        print(nm, r["pooled"]["beta"], r["inc_2024_minus_2023"]["estimate"], flush=True)
    for age in (22, 23, 24, 25):
        g = q[(q.AGEP == age) | q.AGEP.between(*b["senior"])]
        res["subgroups"][f"age_{age}"] = {"pooled": pooled(c, ex, g), **es_fit(c, ex, g, fy)}
        r = res["subgroups"][f"age_{age}"]
        print(age, r["pooled"]["beta"], r["inc_2024_minus_2023"]["estimate"], flush=True)
    # (iii) standardization: band x (single age x BA+ x native) held at the 2015-2019 mix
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
    s["PWGTP"] = s.PWGTP * s.pi_pre / pi_y
    res["standardized"] = {"pooled": pooled(c, ex, s), **es_fit(c, ex, s, fy),
                           "n_k": int(s.k.nunique()),
                           "weight_share_k_absent_pre": float(s.PWGTP.eq(0).mean())}
    r = res["standardized"]
    print("std", r["pooled"]["beta"], r["inc_2024_minus_2023"]["estimate"], flush=True)
    save("k3_composition.json", res)
    # (iv) feeding codes per vintage (from the crosswalk files)
    x10 = pd.read_parquet(L.P3 / "census2010_to_occ2010.parquet")
    x18 = pd.read_parquet(L.P3 / "census2018_to_occ2010.parquet")
    x10 = x10.assign(c12=x10.census2012.where(x10.census2012.notna(), x10.census2010))
    f = pd.DataFrame({
        "codes_2010": x10.groupby("occ2010").census2010.agg(lambda v: " ".join(sorted(set(v)))),
        "codes_2012": x10.groupby("occ2010").c12.agg(lambda v: " ".join(sorted(set(v)))),
        "codes_2018": x18.groupby("occ2010").census2018.agg(lambda v: " ".join(sorted(set(v))))})
    f = f.reindex(ex.occ2010.to_numpy())
    f.index.name = "occ2010"
    f.to_csv(OUT / "k3_crosswalk_vintages.csv")


# ---------------------------------------------------------------- V92-4
def _growth(s, ex, keep=None):
    q = s.set_index(["occ", "band", "year"]).PWGTP
    q = q.reindex(pd.MultiIndex.from_product([range(len(ex)), ["J", "S"], PRE + POST]), fill_value=0.0)
    pre = q[q.index.get_level_values(2).isin(PRE)].groupby(level=[0, 1]).mean().unstack()
    post = q[q.index.get_level_values(2).isin(POST)].groupby(level=[0, 1]).mean().unstack()
    keep = np.flatnonzero(((pre > 0).all(axis=1) & (post > 0).all(axis=1)).to_numpy())
    pre, post = pre.iloc[keep], post.iloc[keep]
    g = np.log(post) - np.log(pre)
    return keep, g.J.to_numpy(), g.S.to_numpy(), pre.J.to_numpy(), pre.S.to_numpy()


def _summ(D: np.ndarray) -> dict:
    bj, bs = D[:, 0], D[:, 1]
    rel = bj - bs
    return {"junior_95": qq(bj, .025, .975), "junior_90": qq(bj, .05, .95),
            "midcareer_slope_95": qq(bs, .025, .975), "midcareer_contrib_95": qq(-bs, .025, .975),
            "relative_95": qq(rel, .025, .975), "relative_90": qq(rel, .05, .95),
            "maj_95": qq(bs + bj, .025, .975), "maj_90": qq(bs + bj, .05, .95),
            "frac_maj_pos": float(np.mean(bs + bj > 0)), "frac_rel_nonneg": float(np.mean(rel >= 0)),
            "frac_rel_abs_lt_0.01": float(np.mean(np.abs(rel) < 0.01)),
            "share_95": qq(-bs / rel, .025, .975), "corr_bJ_bS": float(np.corrcoef(bj, bs)[0, 1]),
            "sd": {"bJ": float(bj.std(ddof=1)), "bS": float(bs.std(ddof=1)), "brel": float(rel.std(ddof=1)),
                   "maj": float((bj + bs).std(ddof=1))}}


def k4() -> None:
    X9.guard()
    c = X6.cfg()
    ex = L.exposure_occ(c)
    e = ex.e.to_numpy()
    _, _, pp = X6.setup(PRE + POST)
    b = c["bands"]["acs"]
    pp["band"] = np.where(pp.AGEP.between(*b["junior"]), "J", np.where(pp.AGEP.between(*b["senior"]), "S", ""))
    s = pp[pp.band != ""].groupby(["occ", "band", "year"]).PWGTP.sum().reset_index()
    del pp
    keep, gJ, gS, pJ, pS = _growth(s, ex)
    ek = e[keep]
    major = pd.factorize(ex.major.to_numpy()[keep])[0]
    M = major.max() + 1
    members = [np.flatnonzero(major == m) for m in range(M)]
    n = len(keep)
    res = {"n_occ": int(n)}
    D_draws = {}
    for wname, w in (("common", pJ + pS), ("junior", pJ)):
        pt = {"bJ": X6.wls(gJ, ek, w), "bS": X6.wls(gS, ek, w)}
        pt.update(brel=pt["bJ"] - pt["bS"], maj=pt["bJ"] + pt["bS"], share=-pt["bS"] / (pt["bJ"] - pt["bS"]))
        r = {"point": pt}
        # major-group bootstrap (common: V9-C5's seed, to reproduce; junior: the V92 seed)
        rng = np.random.default_rng(X9.SEED if wname == "common" else SEED)
        D = []
        for _ in range(999):
            ix = np.concatenate([members[k] for k in rng.integers(0, M, M)])
            D.append([X6.wls(gJ[ix], ek[ix], w[ix]), X6.wls(gS[ix], ek[ix], w[ix])])
        D = np.array(D)
        r["major_bootstrap"] = {"B": 999, "seed": X9.SEED if wname == "common" else SEED, **_summ(D)}
        D_draws[f"{wname}_major"] = D
        if wname == "junior":   # occupation pairs bootstrap
            rng = np.random.default_rng([SEED, 1])
            D = []
            for _ in range(999):
                ix = rng.integers(0, n, n)
                D.append([X6.wls(gJ[ix], ek[ix], w[ix]), X6.wls(gS[ix], ek[ix], w[ix])])
            D = np.array(D)
            r["occ_bootstrap"] = {"B": 999, "seed": [SEED, 1], **_summ(D)}
            D_draws[f"{wname}_occ"] = D
        res[wname] = r
        print(wname, json.dumps(r, indent=1, default=float), flush=True)
    old = json.load(open(HERE / "exploratory_v9" / "c5_decomp_inference.json"))["major_bootstrap"]
    new = res["common"]["major_bootstrap"]
    res["common_major_reproduces_v9_c5"] = bool(all(np.allclose(old[k], new[k], rtol=1e-9, atol=1e-12)
                                                    for k in ("junior_95", "maj_95", "relative_95", "share_95")))
    # occupation bootstrap of the common weights: the stored V5 draws
    dd = pd.read_csv(HERE / "exploratory_v6" / "e5_draws.csv")
    res["common"]["occ_bootstrap_stored"] = {"source": "exploratory_v6/e5_draws.csv",
                                             **_summ(dd[["b_junior", "b_midcareer"]].to_numpy())}
    save("k4_decomp_weights.json", res)
    rows = []
    for k, D in D_draws.items():
        rows.append(pd.DataFrame({"set": k, "draw": np.arange(1, len(D) + 1), "b_junior": D[:, 0], "b_midcareer": D[:, 1]}))
    pd.concat(rows).to_csv(OUT / "k4_draws.csv", index=False)
    print("reproduces V9-C5:", res["common_major_reproduces_v9_c5"])


if __name__ == "__main__":
    {"k1": k1, "k3": k3, "k4": k4}[sys.argv[1]]()
