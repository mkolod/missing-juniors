"""Post-freeze descriptive decomposition (Paper 4 v5), specified in docs/decisions.md on 2026-11-12
before this script was run. Not a frozen result; no label, no test.

Common-weight decomposition of the relative junior/mid-career employment gradient into a junior and a
mid-career component, with an occupation pairs bootstrap for joint uncertainty, plus normalised
employment levels by exposure quintile.

Run from the main checkout so the data paths resolve:
  cd ~/ai-labor-program && PYTHONPATH=src python <worktree>/papers/p4_missing_juniors/analysis/decomposition_v5.py OUTDIR
Writes OUTDIR/decomposition_v5.json, OUTDIR/decomposition_levels.csv, OUTDIR/decomposition_components.csv.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import yaml

from ailabor.analysis import p4_estimators as est
from ailabor.analysis import p4_load as L

PRE = [2015, 2016, 2017, 2018, 2019]
POST = [2023, 2024]
B = 999
SEED = 20261112


def persons(c: dict, y: int, occ_ix: pd.Series) -> pd.DataFrame:
    a = c["acs"]
    p = L.acs_extract(c, y)
    names = pq.read_schema(p).names
    rel = "RELP" if y < 2019 else "RELSHIPP"
    cols = [k for k in ("AGEP", "ESR", "PWGTP", "OCCP", rel) if k in names]
    d = L.numeric_outcomes(pq.read_table(p, columns=cols).to_pandas())
    gqv = a["group_quarters"]["relp_before_2019" if y < 2019 else "relshipp_from_2019"]
    d = d[~d[rel].isin(gqv)]
    d["occp"] = L.occp_code(d.OCCP)
    d["occ2010"] = L.map_occ2010(d.OCCP, y)
    d = d[d.occ2010.notna()]
    d["occ"] = d.occ2010.astype(int).map(occ_ix)
    emp = d.ESR.isin(a["employed_esr"])
    mil = d.occp.astype(float).between(*a["military_occp"])
    d = d[emp & ~mil & d.occ.notna()].copy()
    b = c["bands"]["acs"]
    d["band"] = np.where(d.AGEP.between(*b["junior"]), "J",
                         np.where(d.AGEP.between(*b["senior"]), "S", ""))
    d = d[d.band != ""]
    d["occ"] = d.occ.astype(int)
    return d.groupby(["occ", "band"]).PWGTP.sum().rename(y)


def wls_slope(y: np.ndarray, x: np.ndarray, w: np.ndarray) -> float:
    xm = np.average(x, weights=w)
    ym = np.average(y, weights=w)
    return float(np.sum(w * (x - xm) * (y - ym)) / np.sum(w * (x - xm) ** 2))


def main(outdir: str) -> None:
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    c = yaml.safe_load(open(L.io.ROOT / "config" / "p4_prereg.yaml"))
    ex = L.exposure_occ(c)
    occ_ix = pd.Series(np.arange(len(ex)), index=ex.occ2010.to_numpy())
    counts = pd.concat([persons(c, y, occ_ix) for y in PRE + POST], axis=1).fillna(0.0)
    counts = counts.reindex(pd.MultiIndex.from_product([range(len(ex)), ["J", "S"]],
                                                       names=["occ", "band"]), fill_value=0.0)
    pre = counts[PRE].mean(axis=1).unstack("band")
    post = counts[POST].mean(axis=1).unstack("band")
    ok = (pre > 0).all(axis=1) & (post > 0).all(axis=1)
    g = np.log(post[ok]) - np.log(pre[ok])
    e = ex.e.to_numpy()[ok.to_numpy()]
    w = (pre.J + pre.S)[ok].to_numpy()
    gJ, gS = g.J.to_numpy(), g.S.to_numpy()

    def slopes(ix):
        bJ = wls_slope(gJ[ix], e[ix], w[ix])
        bS = wls_slope(gS[ix], e[ix], w[ix])
        bR = wls_slope(gJ[ix] - gS[ix], e[ix], w[ix])
        return bJ, bS, bR

    n = len(e)
    bJ, bS, bR = slopes(np.arange(n))
    rng = np.random.default_rng(SEED)
    draws = np.array([slopes(rng.integers(0, n, n)) for _ in range(B)])
    q = lambda v, lo, hi: [float(np.quantile(v, lo)), float(np.quantile(v, hi))]
    res = {
        "spec": "docs/decisions.md 2026-11-12 (specified before running); post-freeze descriptive",
        "n_occupations_total": int(len(ex)), "n_occupations_used": int(n),
        "n_excluded_zero_count": int((~ok).sum()), "B": B, "seed": SEED,
        "b_junior": bJ, "b_midcareer": bS, "b_relative": bR,
        "check_identity": bJ - bS - bR,
        "junior_component": bJ, "midcareer_component": -bS,
        "corr_bJ_bS": float(np.corrcoef(draws[:, 0], draws[:, 1])[0, 1]),
    }
    for name, col, sign in (("junior_component", 0, 1), ("midcareer_component", 1, -1),
                            ("b_relative", 2, 1)):
        v = sign * draws[:, col]
        res[name + "_90"] = q(v, 0.05, 0.95)
        res[name + "_95"] = q(v, 0.025, 0.975)
    rel90 = res["b_relative_90"]
    if rel90[0] > 0 or rel90[1] < 0:
        share = -draws[:, 1] / draws[:, 2]
        res["midcareer_share"] = -bS / bR
        res["midcareer_share_90"] = q(share, 0.05, 0.95)
        res["midcareer_share_95"] = q(share, 0.025, 0.975)
    else:
        res["midcareer_share"] = None
        res["midcareer_share_note"] = "b_relative 90% interval includes zero; share not meaningful"
    json.dump(res, open(out / "decomposition_v5.json", "w"), indent=1)
    pd.DataFrame({"component": ["junior", "mid-career", "relative (junior minus mid-career)"],
                  "estimate": [bJ, -bS, bR],
                  "lower_0.9": [res["junior_component_90"][0], res["midcareer_component_90"][0], rel90[0]],
                  "upper_0.9": [res["junior_component_90"][1], res["midcareer_component_90"][1], rel90[1]],
                  "lower_0.95": [res["junior_component_95"][0], res["midcareer_component_95"][0],
                                 res["b_relative_95"][0]],
                  "upper_0.95": [res["junior_component_95"][1], res["midcareer_component_95"][1],
                                 res["b_relative_95"][1]]}).to_csv(out / "decomposition_components.csv",
                                                                    index=False)
    # normalised levels by employment-weighted exposure quintile (S6 bins, OEWS weights)
    bins = est.weighted_quantile_bins(ex.e.to_numpy(), np.nan_to_num(ex.w.to_numpy()) + 1e-12, 5)  # as S6
    cl = counts.reset_index()
    cl["quintile"] = bins[cl.occ.to_numpy()] + (1 if bins.min() == 0 else 0)
    lv = cl.groupby(["band", "quintile"])[PRE + POST].sum()
    idx = lv.div(lv[PRE].mean(axis=1), axis=0) * 100
    rows = []
    for (band, qq), r in idx.iterrows():
        for y in PRE + POST:
            rows.append({"band": {"J": "juniors 22-25", "S": "mid-career 35-54"}[band],
                         "quintile": int(qq), "year": y, "index": float(r[y]),
                         "count": float(lv.loc[(band, qq), y])})
    pd.DataFrame(rows).to_csv(out / "decomposition_levels.csv", index=False)
    print(json.dumps({k: v for k, v in res.items() if not isinstance(v, list)}, indent=1))
    for k in ("junior_component_90", "midcareer_component_90", "b_relative_90",
              "midcareer_share_90"):
        print(k, res.get(k))


if __name__ == "__main__":
    main(sys.argv[1])
