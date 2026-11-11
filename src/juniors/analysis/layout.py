"""Paper 4 layout check (preregistration/p4_missing_juniors.md section 0.1 step 2).

Reads and records ONLY what step 2 allows: file names, column names, codes and code vintages,
row counts, date ranges, QWI and J2J status-flag counts (share of suppressed or unavailable cells
by age band, window and exposure quintile), ACS sample persons aged 22-25 and 35-54 per occupation
and year (summarised over occupation-years; the full table goes to data/interim/p4, gitignored,
for the dry run's cell sizes), and the OEWS May 2019 industry-occupation coverage. It never reads
a QWI or J2J value column (pyarrow include_columns lists keys and flags only) and never reads the
ACS employment status, earnings, hours or weeks (p4_load drops them before the tag): no hires,
employment, separations or earnings value, growth rate, junior-senior ratio or regression is
computed. Exposure and staffing are treatment, not outcome.

Run: python -m ailabor.analysis.p4_layout   (writes papers/p4_missing_juniors/analysis/layout/)
"""
from __future__ import annotations

import gzip
import hashlib
import json
import re

import numpy as np
import pandas as pd

from ailabor.analysis import p4_load as L
from ailabor.utils import io

OUT = io.ROOT / "papers" / "p4_missing_juniors" / "analysis" / "layout"


def _q(t: int) -> str:
    return f"{t // 4}Q{t % 4 + 1}"


def _flag_table(d: pd.DataFrame, flag: str, bands: dict, windows: dict) -> dict:
    band = {a: k for k, v in bands.items() for a in v}
    d = d.assign(band=d.agegrp.map(band), t=4 * d.year + d.quarter - 1)
    out = {}
    for w, qs in windows.items():
        s = d[d.t.isin(qs)]
        out[w] = {b: {str(int(k)) if pd.notna(k) else "NA": int(v) for k, v in
                      g[flag].value_counts(dropna=False).sort_index().items()}
                  for b, g in s.groupby("band")}
    return out


def md5_gz(path) -> str:
    h = hashlib.md5()
    with gzip.open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def qwi_section(c: dict, st: dict, ex: pd.DataFrame) -> dict:
    src = L.raw("p4_qwi")
    rec: dict = {"release": c["pins"]["qwi_release"], "files": {}, "md5_ok": {}}
    vers = {}
    for s in c["states"] + ["us"]:
        v = (src / f"version_qwi_{s}.txt").read_text().splitlines()
        vers[s] = [line.split() for line in v if line.strip()]
    rec["version_lines"] = {s: [" ".join(x) for x in v] for s, v in vers.items()}
    rec["f_ranges"] = {s: next(x[3] for x in v if x[0] == "QWI_F") for s, v in vers.items()}
    for s in c["states"]:
        f = f"qwi_{s}_sa_f_gs_n4_op_u.csv"
        m = dict(line.split()[::-1] for line in (src / f"qwi_{s}.md5sum").read_text().splitlines()
                 if line.strip())
        rec["md5_ok"][s] = md5_gz(src / (f + ".gz")) == m.get(f)
    with gzip.open(src / "qwi_ca_sa_f_gs_n4_op_u.csv.gz", "rt") as fh:
        rec["columns"] = fh.readline().strip().split(",")
    d = L.qwi_frame(c, "f", sexes=(0, 1, 2))
    rec["rows_by_state"] = d.groupby("state").size().to_dict()
    rec["codes"] = {"sex": sorted(map(int, d.sex.unique())), "agegrp": sorted(d.agegrp.unique()),
                    "ownercode": c["qwi"]["ownercode"], "ind_level": c["qwi"]["ind_level"]}
    d0 = d[d.sex == 0]
    inds = sorted(d0.industry.unique())
    rec["industries"] = {"n": len(inds), "codes": inds}
    marker = {"2017_only": ["5111", "5112", "5151", "5152", "5173", "5179", "5191", "4541",
                            "4542", "4543"],
              "2022_only": ["5131", "5132", "5161", "5162", "5178", "5192", "4551", "4552"]}
    rec["naics_vintage_markers"] = {k: [x for x in v if x in inds] for k, v in marker.items()}
    unit = {i: L.unit_of(i, "22") for i in inds}
    E = pd.Series(st["E"], index=st["units"])
    rec["industries"]["unit_none"] = [i for i, u in unit.items() if u is None]
    rec["industries"]["no_exposure"] = [i for i, u in unit.items() if u is not None
                                        and u not in E.index]
    units = sorted({u for u in unit.values() if u in E.index})
    rec["units"] = {"n": len(units), "multi_code": [u for u in units if "_" in u]}
    # last quarter with HirN available (flag not in the missing set), by state
    ok = d0[~d0.sHirN.isin(c["qwi"]["missing_flags"]) & d0.sHirN.notna()]
    t = 4 * ok.year + ok.quarter - 1
    rec["hirn_available"] = {s: [_q(int(g.min())), _q(int(g.max()))]
                             for s, g in t.groupby(ok.state)}
    win = {"pre": L.qrange(*c["windows"]["qwi_pre"]), "post": L.qrange(*c["windows"]["qwi_post"]),
           "rate_2005_2014": L.qrange("2005Q1", "2014Q4"),
           "excluded_2020_2022": L.qrange("2020Q1", "2022Q4")}
    rec["flags_HirN"] = _flag_table(d0, "sHirN", c["bands"]["qwi"], win)
    rec["flags_HirNS"] = _flag_table(d0, "sHirNS", c["bands"]["qwi"], win)
    rec["flags_HirA"] = _flag_table(d0, "sHirA", c["bands"]["qwi"], win)
    rec["flags_EmpS"] = _flag_table(d0, "sEmpS", c["bands"]["qwi"], win)
    # missing H1 cells after bands and the bridge, by exposure quintile (structure only)
    qs = win["pre"] + win["post"]
    cells = L.panel_cells(c, d0, "HirN", lambda i: unit.get(i), E, c["bands"]["qwi"], "junior",
                          "senior", qs)
    w_u = pd.Series(st["emp"], index=st["units"]).reindex(cells.attrs["units"]).to_numpy()
    from ailabor.analysis.p4_estimators import weighted_quantile_bins
    Eu = E.reindex(cells.attrs["units"]).to_numpy()
    qb = weighted_quantile_bins(Eu, w_u, c["exposure"]["quintiles"])
    cells["quintile"] = qb[cells.unit]
    miss = cells.y.isna()
    rec["h1_cells"] = {"n_cells": len(cells), "n_states": len(cells.attrs["states"]),
                       "n_units": len(cells.attrs["units"]), "n_quarters": len(qs),
                       "missing_share": {b: float(miss[cells.age == a].mean())
                                         for b, a in (("junior", 1), ("senior", 0))},
                       "missing_share_junior_by_quintile": {
                           str(k + 1): float(miss[(cells.age == 1) & (cells.quintile == k)].mean())
                           for k in range(c["exposure"]["quintiles"])},
                       "never_missing_units_share": float(
                           cells.assign(m=miss).groupby(["state", "unit", "age"]).m.sum()
                           .eq(0).mean())}
    rec["exposure_units"] = {"sd_E": float(np.std(Eu)),
                             "sd_E_weighted": float(np.sqrt(np.cov(Eu, aweights=w_u))),
                             "quintile_cut_note": "employment-weighted (OEWS May 2019)"}
    return rec


def firm_section(c: dict) -> dict:
    """S4 firm age / size files: rows, categories and the HirN flags of the post window."""
    win = {"post": L.qrange(*c["windows"]["qwi_post"])}
    out = {}
    for kind in ("fa", "fs"):
        f = L.qwi_frame(c, kind, values=["HirN"], ages=["A03", "A05", "A06"])
        col = "firmage" if kind == "fa" else "firmsize"
        out[kind] = {"rows": len(f), "categories": sorted(map(str, f[col].unique())),
                     "flags_HirN_post": _flag_table(f, "sHirN", c["bands"]["qwi"], win)["post"]}
    return out


def j2j_section(c: dict, st: dict) -> dict:
    src = L.raw("p4_j2j")
    rec = {"release": c["pins"]["j2j_release"]}
    rec["version_lines"] = {s: (src / f"version_j2j_{s}.txt").read_text().strip()
                            for s in c["states"]}
    with gzip.open(src / "j2j_ca_sa_f_gs_ns_oslp_u.csv.gz", "rt") as fh:
        rec["columns"] = fh.readline().strip().split(",")
    d = L.j2j_frame(c)
    rec["rows"] = len(d)
    rec["ownercode"] = sorted(d.ownercode.unique())
    rec["sectors"] = sorted(d.industry.unique())
    sec = L.sector_exposure(c, st)
    rec["sector_exposure"] = {"n_with_E": int(sec.notna().sum()), "sd_E": float(sec.std(ddof=0)),
                              "missing": [s for s in rec["sectors"] if s not in sec.index]}
    win = {"pre": L.qrange(*c["windows"]["qwi_pre"]), "post": L.qrange("2023Q1", "2025Q3")}
    rec["flags_J2JHire"] = _flag_table(d, "sJ2JHire", c["bands"]["j2j"], win)
    t = 4 * d.year + d.quarter - 1
    rec["date_range"] = [_q(int(t.min())), _q(int(t.max()))]
    return rec


def acs_section(c: dict, ex: pd.DataFrame) -> dict:
    import pyarrow.parquet as pq
    rec = {"years": {}}
    occ_set = set(ex.occ2010)
    counts = []
    maps = L._occ_maps()
    for y in c["pins"]["acs_years"]:
        p = L.acs_extract(c, y)
        names = pq.read_schema(p).names
        d = L.acs_persons(c, y)                    # no outcome columns before the tag
        codes = set(d.occp.dropna())
        r = {"columns_present": [k for k in L.ACS_COLS if k in names],
             "replicate_weights": sum(n.startswith("PWGTP") and n != "PWGTP" for n in names),
             "persons_22_64_not_gq": len(d),
             "occp_codes": len(codes),
             "occp_in_list": {k: round(len(codes & set(m)) / max(len(codes), 1), 3)
                              for k, m in maps.items()},
             "vintage_used": L._occ_vintage(y),
             "persons_with_occp_unmapped_share": float(d.occ2010.isna()[d.occp.notna()].mean()),
             "unmapped_codes": sorted(codes - set(maps[L._occ_vintage(y)])),
             "persons_occ2010_without_exposure_share": float(
                 (~d.occ2010.dropna().isin(occ_set)).mean()),
             "adjinc_distinct": int(d.ADJINC.nunique()),
             "software_codes_present": sorted(codes & {"1010", "1020", "1021", "1022", "1005",
                                                        "1220", "1240"})}
        rec["years"][str(y)] = r
        s = d[d.band.isin(["junior", "senior"]) & d.occ2010.isin(occ_set)]
        counts.append(s.groupby(["occ2010", "band"]).size().rename("n").reset_index()
                      .assign(year=y))
    cnt = pd.concat(counts)
    (L.INTERIM).mkdir(parents=True, exist_ok=True)
    cnt.to_parquet(L.INTERIM / "acs_sample_counts.parquet")   # gitignored; dry-run cell sizes
    q = {}
    for b, g in cnt.groupby("band"):
        q[b] = {"occupation_years": len(g), "p10": float(g.n.quantile(0.1)),
                "median": float(g.n.median()), "p90": float(g.n.quantile(0.9)),
                "occupation_years_below_20": int((g.n < 20).sum())}
    rec["sample_persons_with_occupation_code_per_occupation_year"] = {
        "note": "persons aged 22-25 / 35-54 not in group quarters with an OCC2010 code that has "
                "exposure, all employment statuses (status is not read before the tag); pooled "
                "over the 12 years; per-year counts are not printed", **q}
    return rec


def oews_section(st: dict, ex: pd.DataFrame) -> dict:
    from ailabor.analysis.p4_estimators import shock_effective_n
    cv = st["coverage"]
    E = st["E"]
    return {"industries_4digit": int(len(cv)), "units_with_staffing": len(st["units"]),
            "detailed_employment_published_share": float(cv.detailed_published.sum()
                                                         / cv.total.sum()),
            "mapped_share": float(cv.mapped.sum() / cv.total.sum()),
            "broad_fallback_share": float(cv.broad.sum() / cv.total.sum()),
            "industries_without_unit": cv[cv.units == ""].naics.tolist(),
            "aggregate_codes": {r.naics: r.members for r in cv.itertuples()
                                if "A" in r.naics or r.naics.endswith("000")},
            "suppressed_detailed_rows": int(cv.n_suppressed.sum()),
            "sd_E": float(np.std(E)), "sd_E_weighted": float(np.sqrt(np.cov(E,
                                                                            aweights=st["emp"]))),
            "shock_effective_n_occupations": shock_effective_n(st["shares"], st["emp"]),
            "major_groups": int(ex.major.nunique())}


def exposure_section(c: dict, ex: pd.DataFrame) -> dict:
    sw = c["software"]
    return {"n_occ2010": len(ex), "measures": [k for k in ex.columns if k.startswith("e")],
            "telework_missing": int(ex.telework.isna().sum()),
            "software_main_occ2010_present": [o for o in sw["acs_main_occ2010"]
                                              if o in set(ex.occ2010)],
            "software_main_percentiles": {
                str(o): float((ex.w[ex.e <= ex.e[ex.occ2010 == o].iloc[0]].sum()) / ex.w.sum())
                for o in sw["acs_main_occ2010"]},
            "crosswalk_note": "Census 2018 1021 (15-1252) and 1022 (15-1253) both map to OCC2010 "
                              "1020; 1010 (15-1251) to 1010; 1240 (15-20XX incl. 15-2051) to "
                              "OCC2010 1240; 1220 is operations research analysts (15-2031)"}


def other_section(c: dict) -> dict:
    dgs = pd.read_csv(L.raw("fred_dgs2") / "DGS2.csv")
    ff = pd.read_csv(L.raw("p4_fred") / "FEDFUNDS.csv")
    import json as _j
    ext = _j.loads((L.raw("ipums_cps_monthly") / "extract.json").read_text())
    return {"DGS2_range": [str(dgs.iloc[0, 0]), str(dgs.iloc[-1, 0])],
            "FEDFUNDS_range": [str(ff.iloc[0, 0]), str(ff.iloc[-1, 0])],
            "cps": {"samples": [ext["samples"][0], ext["samples"][-1]],
                    "n_months": len(ext["samples"]), "variables": ext["variables"],
                    "missing_months": [m for m in pd.period_range("2015-01", "2026-09", freq="M")
                                       .strftime("%Y_%m") if f"cps{m}s" not in ext["samples"]
                                       and f"cps{m}b" not in ext["samples"]]}}


def main() -> None:
    import sys
    c = L.cfg()
    if sys.argv[1:] in (["firm"], ["other"], ["acs"]):   # sections added or redone on their own
        rec = json.loads((OUT / "layout.json").read_text())
        if sys.argv[1] == "firm":                # once the firm age / size pulls are complete
            rec["qwi_firm"] = firm_section(c)
        elif sys.argv[1] == "acs":
            rec["acs"] = acs_section(c, L.exposure_occ(c))
        else:
            rec["other"] = other_section(c)
        (OUT / "layout.json").write_text(json.dumps(rec, indent=1, default=str) + "\n")
        print(f"updated {sys.argv[1]} in {OUT / 'layout.json'}")
        return
    ex = L.exposure_occ(c)
    st = L.oews_staffing(c, ex)
    rec = {"read_on": pd.Timestamp.now().isoformat(timespec="seconds"),
           "exposure": exposure_section(c, ex), "oews_2019": oews_section(st, ex),
           "qwi": qwi_section(c, st, ex), "j2j": j2j_section(c, st), "acs": acs_section(c, ex),
           "other": other_section(c)}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "layout.json").write_text(json.dumps(rec, indent=1, default=str) + "\n")
    print(f"wrote {OUT / 'layout.json'}")


if __name__ == "__main__":
    main()
