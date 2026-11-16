"""Paper 4: tidy inputs for the figures of preregistration section 14, read from the frozen record.

Post-freeze presentation code (written 2026-11-09, after the frozen real run). No estimation and no
data read: every number comes from `papers/p4_missing_juniors/analysis/findings.yaml` as stored by
`python -m ailabor.analysis.p4_run` (tag prereg-p4-v1 plus the logged deviation 1). The only values
computed here are interval endpoints that the record does not store:

- 50%, 90% and 95% intervals for rows stored with an estimate and a standard error only (event
  studies, binned and S6 level effects, leave-one-sector-out): beta ± q · se with q the normal
  quantile, the method of the stored H1 and H2 intervals, or the t(G − 1) quantile for H3, the
  method of the stored H3 intervals. Before writing anything the script checks that the method
  chosen for each hypothesis reproduces the stored 90% and 95% endpoints of that hypothesis's main
  estimate (to 1e-9).
- 50% intervals for rows that store 90% and 95% endpoints and an se (robustness rows): from the
  same method, after the same check on that row's stored endpoints (subsample fits of H3 and S5
  store t(G − 1) with their own G, which is found by the same check); a row whose stored
  endpoints no normal or t quantile reproduces gets no 50% interval.
- Rows of record whose intervals invert a test (H1 and H2 of record: wild score bootstrap; S1:
  matched randomization test) and the M1 bands have no 50% interval; they are drawn with their
  stored 90% and 95% intervals only.

Usage (repo root): python papers/p4_missing_juniors/analysis/figures/make_inputs.py [out_dir]
Writes CSVs (log points per sd of occupation exposure unless stated) to
papers/p4_missing_juniors/figures/data/ by default.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy import stats

ROOT = Path(__file__).resolve().parents[4]
PAPER = ROOT / "papers" / "p4_missing_juniors"
FINDINGS = PAPER / "analysis" / "findings.yaml"
DELTA = {"H1": 0.045, "H2": 0.045, "H3": 0.03, "S1": 0.10, "S2": 0.045}   # prereg section 2
LEVELS = (0.5, 0.9, 0.95)
H3_DF = 473          # t(G - 1), G = 474 occupation clusters (findings h3.main.G)
MAJOR = {"11": "Management", "13": "Business and financial", "15": "Computer and mathematical",
         "17": "Architecture and engineering", "19": "Life, physical, social science",
         "21": "Community and social service", "23": "Legal", "25": "Education and library",
         "27": "Arts, design, media", "29": "Healthcare practitioners", "31": "Healthcare support",
         "33": "Protective service", "35": "Food preparation and serving",
         "37": "Building and grounds", "39": "Personal care and service", "41": "Sales",
         "43": "Office and administrative", "45": "Farming, fishing, forestry",
         "47": "Construction and extraction", "49": "Installation and repair", "51": "Production",
         "53": "Transportation and moving"}


def q(level: float, df: int | None) -> float:
    p = 1 - (1 - level) / 2
    return float(stats.norm.ppf(p) if df is None else stats.t.ppf(p, df))


def with_levels(beta: float, se: float, df: int | None, levels=LEVELS) -> dict:
    out = {"estimate": beta, "se": se}
    for lv in levels:
        out[f"lower_{lv}"] = beta - q(lv, df) * se
        out[f"upper_{lv}"] = beta + q(lv, df) * se
    return out


def reproduces(r: dict, df: int | None, tol: float = 1e-9) -> bool:
    return all(abs(r[f"{s}{lv}"] - (r["beta"] + sg * q(lv / 100, df) * r["se"])) < tol
               for s, sg in (("lo", -1), ("hi", 1)) for lv in (90, 95))


def stored(r: dict, df: int | None) -> dict:
    """A stored row with its 90/95% endpoints and, if the method reproduces them, a 50% interval."""
    out = {"estimate": r["beta"], "se": r.get("se", np.nan),
           "lower_0.9": r["lo90"], "upper_0.9": r["hi90"],
           "lower_0.95": r["lo95"], "upper_0.95": r["hi95"]}
    found = None
    if "se" in r and np.isfinite(r["se"]):
        # the hypothesis's method first; subsample fits (H3, S5) store t(G - 1) with their own G
        for d in [df, None, *range(480, 20, -1)]:
            if reproduces(r, d):
                found = (d,)
                break
    if found:
        out["lower_0.5"] = r["beta"] - q(0.5, found[0]) * r["se"]
        out["upper_0.5"] = r["beta"] + q(0.5, found[0]) * r["se"]
        out["method"] = "normal" if found[0] is None else f"t({found[0]})"
    else:
        out["lower_0.5"] = out["upper_0.5"] = np.nan
        out["method"] = "stored 90/95 only"
    return out


def quarter_date(t: int) -> pd.Timestamp:
    y, k = divmod(t, 4)
    return pd.Timestamp(year=y, month=3 * k + 2, day=15)       # mid-quarter


def main(out: Path) -> None:
    f = yaml.safe_load(FINDINGS.read_text())
    out.mkdir(parents=True, exist_ok=True)
    # the interval methods, checked on each hypothesis's main estimate
    checks = {"H1 main (normal)": reproduces(f["h1"]["main"], None),
              "H2 main (normal)": reproduces(f["h2"]["main"], None),
              "H3 main (t, G - 1)": reproduces(f["h3"]["main"], H3_DF)}
    if not all(checks.values()):
        raise SystemExit(f"interval method does not reproduce the record: {checks}")
    DF = {"H1": None, "H2": None, "H3": H3_DF}

    # ---- 1-2 event studies ---------------------------------------------------------------
    rows = []
    es = f["h1"]["event_study"]
    for k, b in es["coef"].items():
        t = int(k[3:])
        rows.append({"hyp": "H1", "t": t, "date": quarter_date(t), "reference": False,
                     **with_levels(b, es["se"][k], None)})
    for t in range(4 * 2019, 4 * 2019 + 4):
        rows.append({"hyp": "H1", "t": t, "date": quarter_date(t), "reference": True,
                     "estimate": 0.0, "se": 0.0})
    pd.DataFrame(rows).to_csv(out / "es_h1.csv", index=False)
    meta = [{"hyp": "H1", "pretest_p_boot": es["pretest_p_boot"],
             "wald_pre_p_asymptotic": es["wald_pre_p_asymptotic"], "gate": f["h1"]["gate"],
             **{f"rm{m}_{e}": es["rm"][f"Mbar{m}"][e] for m in ("0.5", "1", "2")
                for e in ("lb", "ub")}}]
    rows = []
    for h, key in (("H2", "h2"), ("H3", "h3")):
        es = f[key]["event_study"]
        for k, b in es["coef"].items():
            y = int(k[3:])
            y = y + 2000 if y < 100 else y
            rows.append({"hyp": h, "year": y, "reference": False,
                         **with_levels(b, es["se"][k], DF[h])})
        rows.append({"hyp": h, "year": 2019, "reference": True, "estimate": 0.0, "se": 0.0})
        meta.append({"hyp": h, "pretest_p_boot": es["pretest_p_boot"],
                     "wald_pre_p_asymptotic": es["wald_pre_p_asymptotic"], "gate": f[key]["gate"],
                     **{f"rm{m}_{e}": es["rm"][f"Mbar{m}"][e] for m in ("0.5", "1", "2")
                        for e in ("lb", "ub")}})
    pd.DataFrame(rows).to_csv(out / "es_acs.csv", index=False)
    pd.DataFrame(meta).to_csv(out / "es_meta.csv", index=False)

    # ---- 3 levels by exposure quintile (S6), with the triple-difference bins beside them ----
    rows = []
    for src, key in (("QWI new hires (H1 cells)", "qwi_hires"),
                     ("ACS employment (H2 cells)", "acs_employment")):
        for band in ("junior", "senior"):
            rows.append({"source": src, "series": band, "quintile": 1, "reference": True,
                         "estimate": 0.0, "se": 0.0})
            for k, v in f["s6"][key][band].items():
                rows.append({"source": src, "series": band, "quintile": int(k[3:]) + 1,
                             "reference": False, **with_levels(v["beta"], v["se"], None)})
    for src, key in (("QWI new hires (H1 cells)", "h1"), ("ACS employment (H2 cells)", "h2")):
        rows.append({"source": src, "series": "junior − senior (triple difference)",
                     "quintile": 1, "reference": True, "estimate": 0.0, "se": 0.0})
        for k, v in f[key]["binned"].items():
            rows.append({"source": src, "series": "junior − senior (triple difference)",
                         "quintile": int(k[3:]) + 1, "reference": False,
                         **with_levels(v["beta"], v["se"], None)})
    pd.DataFrame(rows).to_csv(out / "levels_quintiles.csv", index=False)

    # ---- 4 all estimates ---------------------------------------------------------------------
    fam = f["families"]
    rec1, rec2, h3 = f["h1"]["record"], f["h2"]["record"], f["h3"]["main"]

    def iv(r):        # 90/95 only (inverted tests and matched randomization intervals)
        return {"estimate": r["beta"], "lower_0.9": r["lo90"], "upper_0.9": r["hi90"],
                "lower_0.95": r["lo95"], "upper_0.95": r["hi95"],
                "lower_0.5": np.nan, "upper_0.5": np.nan}
    s2 = f["s2"]
    est = [
        {"panel": "Confirmatory (Holm over H2, H3)", "hyp": "H2", "name": "H2 junior employment (ACS)",
         "delta": DELTA["H2"], "p": rec2["p"], "p_adj": fam["H2"]["p_holm"], "adj": "Holm",
         "label": fam["H2"]["label"], "inference": "wild score bootstrap, inverted", **iv(rec2)},
        {"panel": "Confirmatory (Holm over H2, H3)", "hyp": "H3",
         "name": "H3 junior–mid-career pay gap (ACS)", "delta": DELTA["H3"], "p": h3["p"],
         "p_adj": fam["H3"]["p_holm"], "adj": "Holm", "label": fam["H3"]["label"] + "; smaller than Δ",
         "inference": "CR3, t(473)", **stored(h3, H3_DF)},
        {"panel": "Secondary (BH at 10%)", "hyp": "H1",
         "name": "H1 junior new hires (QWI), replication of Tucker 2026", "delta": DELTA["H1"],
         "p": rec1["p"], "p_adj": fam["H1"]["q_bh"], "adj": "BH q", "label": fam["H1"]["label"],
         "inference": "wild score bootstrap, inverted", **iv(rec1)},
        {"panel": "Secondary (BH at 10%)", "hyp": "S1",
         "name": "S1 software, ACS employment", "delta": DELTA["S1"],
         "p": f["h2"]["s1_acs_employment"]["p"], "p_adj": fam["S1_acs_employment"]["q_bh"],
         "adj": "BH q", "label": fam["S1_acs_employment"]["label"],
         "inference": "matched randomization, inverted", **iv(f["h2"]["s1_acs_employment"])},
        {"panel": "Secondary (BH at 10%)", "hyp": "S2",
         "name": "S2 job-to-job hires 25–34 (J2J)", "delta": DELTA["S2"], "p": s2["p_wild"],
         "p_adj": fam["S2"]["q_bh"], "adj": "BH q", "label": fam["S2"]["label"],
         "inference": "wild p; CR1 interval", **stored(s2, None)},
        {"panel": "Secondary, outside the family (no label)", "hyp": "S1",
         "name": "S1 software, QWI new hires (descriptive, method decision P4-b)", "delta": DELTA["S1"],
         "p": f["h1"]["s1_qwi"]["p"], "p_adj": np.nan, "adj": "", "label": "descriptive",
         "inference": "matched randomization, inverted", **iv(f["h1"]["s1_qwi"])},
        {"panel": "Secondary, outside the family (no label)", "hyp": "S1",
         "name": "S1 software, ACS pay", "delta": DELTA["S1"], "p": f["h3"]["s1_acs_pay"]["p"],
         "p_adj": np.nan, "adj": "", "label": "no label", "inference":
         "matched randomization, inverted", **iv(f["h3"]["s1_acs_pay"])},
    ]
    pd.DataFrame(est).to_csv(out / "estimates.csv", index=False)

    # ---- 5 robustness ladder -----------------------------------------------------------------
    names = {"r1_hira": "1 HirA in place of HirN", "r2_balanced": "2 balanced panel",
             "r3_national": "3 national sums", "r4_rung_25_34": "4 next rung 25–34",
             "r4_wide_junior_22_29": "4 juniors 22–29", "r4_rung_26_34": "4 next rung 26–34",
             "r5a_seniors_35_44": "5a mid-career 35–44", "r5b_nonjuniors_25_54": "5b non-juniors 25–54",
             "r5b_nonjuniors_26_54": "5b non-juniors 26–54",
             "r6_potential_experience": "6 potential experience ≤ 3",
             "r7a_pre_from_2012": "7a pre from 2012", "r7b_pre_with_2022q1_q3": "7b pre + 2022Q1–Q3",
             "r7b_pre_with_2021_2022": "7b pre + 2021–2022", "r8_post_from_2023q3":
             "8 post from 2023Q3", "r10_telework": "10 + teleworkability × Post × J",
             "r11_acs_staffing": "11 ACS 2019 staffing", "r12_without_2024": "12 without ACS 2024",
             "r13a_median_rif": "13 median gap (RIF)", "r13b_hourly": "13 hourly wage",
             "r14_unweighted": "14 unweighted", "r17_hirns": "17 stable new hires (HirNS)",
             "placebo_date": "placebo date (2015–17 vs 2010–13)",   # ACS (prereg §8); QWI below
             "placebo_age_55_64": "older-age contrast 55–64 vs 35–54"}
    measures = {"gpt4_beta": "Eloundou GPT-4 β", "pre2022": "pre-2022 tasks, human β",
                "aioe": "AIOE", "sml": "SML", "webb_ai": "Webb AI",
                "webb_robot": "Webb robots (placebo)", "rti": "RTI (placebo)"}
    rows = []
    mains = {"H1": ("main of record", iv(rec1)), "H2": ("main of record", iv(rec2)),
             "H3": ("main (CR3)", stored(h3, H3_DF))}
    for h, key in (("H1", "h1_robustness"), ("H2", "h2_robustness"), ("H3", "h3_robustness")):
        df = DF[h]
        lab, m = mains[h]
        rows.append({"hyp": h, "group": "main", "name": lab, "delta": DELTA[h], **m})
        r = f[key]
        extra = {}
        if h == "H3":
            extra = {"r14_unweighted": f["h3"]["r14_unweighted"],
                     "r13a_median_rif": f["h3"]["r13a_median_rif"]}
        for k, v in {**extra, **r}.items():
            if k in ("r15_measures", "r16_leave_one_sector_out", "r9_rate_descriptive",
                     "r18_wu_split"):
                continue
            nm = names[k]
            if k == "placebo_date" and h == "H1":   # QWI placebo window (config qwi_placebo)
                nm = "placebo date (2015Q1–17Q4 vs 2010Q1–14Q4)"
            rows.append({"hyp": h, "group": "placebo" if k.startswith("placebo") else "check",
                         "name": nm, "delta": DELTA[h], **stored(v, df)})
        if "r9_rate_descriptive" in r:
            r9 = r["r9_rate_descriptive"]
            for k, lab9 in (("rho_hat", "9 rate control, ρ̂ (descriptive)"),
                            ("rho_tilde_split", "9 rate control, ρ̃ (descriptive)")):
                v = r9[k]
                se = v.get("se_boot", v.get("se"))
                rows.append({"hyp": h, "group": "descriptive", "name": lab9, "delta": DELTA[h],
                             **stored({**v, "se": se}, df if h != "H1" else None)})
        if "r18_wu_split" in r:
            for k, lab18 in (("hire_rate", "18 Wu split: hire rate"),
                             ("employment_base", "18 Wu split: employment base")):
                rows.append({"hyp": h, "group": "check", "name": lab18, "delta": DELTA[h],
                             **stored(r["r18_wu_split"][k], df)})
        if "r16_leave_one_sector_out" in r:
            loo = pd.DataFrame(r["r16_leave_one_sector_out"])
            for i in (loo.beta.idxmin(), loo.beta.idxmax()):
                v = loo.loc[i]
                rows.append({"hyp": h, "group": "check",
                             "name": f"16 without sector {v.left_out} ({'lowest' if i == loo.beta.idxmin() else 'highest'} of 19)",
                             "delta": DELTA[h], **with_levels(v.beta, v.se, df)})
        for k, v in r["r15_measures"].items():
            rows.append({"hyp": h, "group": "placebo" if k in ("webb_robot", "rti") else "measure",
                         "name": f"15 {measures[k]}", "delta": DELTA[h], **stored(v, df)})
    rb = pd.DataFrame(rows)
    rb["has_50"] = rb["lower_0.5"].notna()
    rb.to_csv(out / "robustness.csv", index=False)

    # ---- 6 software group against its placebo groups --------------------------------------
    rows = []
    for name, r in (("QWI new hires (descriptive, method decision P4-b)", f["h1"]["s1_qwi"]),
                    ("ACS employment (secondary family)", f["h2"]["s1_acs_employment"]),
                    ("ACS pay (no label)", f["h3"]["s1_acs_pay"])):
        qs = r["placebo_quantiles"]
        rows.append({"test": name, "statistic": r["beta"], "p": r["p"],
                     "placebo_q025": qs[0], "placebo_q05": qs[1], "placebo_q50": qs[2],
                     "placebo_q95": qs[3], "placebo_q975": qs[4],
                     "lo90": r["lo90"], "hi90": r["hi90"], "lo95": r["lo95"], "hi95": r["hi95"]})
    pd.DataFrame(rows).to_csv(out / "s1_placebo.csv", index=False)

    # ---- 7 who loses (S5) ------------------------------------------------------------------
    glab = {"educ_less_ba": ("Education", "less than BA"), "educ_ba": ("Education", "BA"),
            "educ_graduate": ("Education", "graduate degree"), "SEX_male": ("Sex", "men"),
            "SEX_female": ("Sex", "women"), "race_hispanic": ("Race and origin", "Hispanic"),
            "race_white_nh": ("Race and origin", "white, non-Hispanic"),
            "race_black_nh": ("Race and origin", "Black, non-Hispanic"),
            "race_asian_nh": ("Race and origin", "Asian, non-Hispanic"),
            "race_other_nh": ("Race and origin", "other, non-Hispanic"),
            "nativity_native": ("Nativity", "US-born"),
            "nativity_foreign_born": ("Nativity", "foreign-born")}
    rows = []
    for k, (dim, g) in glab.items():
        for h in ("h2", "h3"):
            v = f["s5"][k][h]
            H = h.upper()
            rows.append({"dimension": dim, "group": g, "hyp": H, "delta": DELTA[H],
                         "q_bh": f["secondary_bh"]["s5"][f"{k}_{h}"], **stored(v, DF[H])})
    pd.DataFrame(rows).to_csv(out / "s5_groups.csv", index=False)

    # ---- 8 M1 pipeline projection -----------------------------------------------------------
    m1 = f["magnitudes"]["m1"]
    rows = []
    for y in (2032, 2033):
        p = m1[f"projected_{y}"]
        for g, c in p["central"].items():
            rows.append({"year": y, "major": g, "group": MAJOR[g], "pi": m1["pi_by_major"][g],
                         "central": c, "lower_0.9": p["band_90"][g]["lo"],
                         "upper_0.9": p["band_90"][g]["hi"], "lower_0.95": p["band_95"][g]["lo"],
                         "upper_0.95": p["band_95"][g]["hi"]})
    pd.DataFrame(rows).to_csv(out / "m1_projection.csv", index=False)
    print(f"interval checks: {checks}; wrote {len(list(out.glob('*.csv')))} CSVs to {out}")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else PAPER / "figures" / "data")
