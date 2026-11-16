"""Paper 4 manuscript tables and number macros, written from the frozen record only.

Reads ../analysis/findings.yaml (frozen real run of 2026-11-09, tag prereg-p4-v1 plus logged
deviation 1; sha256 ec776f52...28b1) and writes tables/*.tex. No estimation, no new number: every
value is a stored estimate, or arithmetic on one stated where it is used (percent = 100(e^b - 1);
effective se = 95% width / 3.92; MDE = 2.80 x effective se, as in RESULTS.md).

Usage (from this directory): python make_tables.py
"""
from __future__ import annotations

import hashlib
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REC = HERE.parent / "analysis" / "findings.yaml"
OUT = HERE / "tables"
SHA = "ec776f521754a432632bff5d6a44acd65dd934bdcf08e23868602f3e1aae28b1"


def load() -> dict:
    raw = REC.read_bytes()
    got = hashlib.sha256(raw).hexdigest()
    if got != SHA:
        raise SystemExit(f"findings.yaml sha256 {got} differs from the frozen record {SHA}")
    return yaml.safe_load(raw)


def f(x: float, d: int = 3, plus: bool = False) -> str:
    s = f"{x:.{d}f}"
    if s.startswith("-"):
        if float(s) == 0:
            s = s[1:]
        else:
            return "$-$" + s[1:]
    return ("$+$" + s) if plus and float(s) != 0 else s


def pval(p: float) -> str:
    if p < 1e-3:
        e = int(math.floor(math.log10(p))) if p > 0 else -16
        m = p / 10**e if p > 0 else 0
        return f"\\ensuremath{{{m:.1f}\\times10^{{{e}}}}}" if p > 0 else "\\ensuremath{<10^{-15}}"
    return f"{p:.3f}"


def ci(lo: float, hi: float, d: int = 3) -> str:
    # an endpoint that rounds to zero is shown with one more significant digit, so whether the
    # interval includes zero is visible (v5 review: median-pay endpoint)
    fl = f(lo, d + 1) if lo != 0 and abs(lo) < 0.5 * 10 ** -d else f(lo, d)
    fh = f(hi, d + 1) if hi != 0 and abs(hi) < 0.5 * 10 ** -d else f(hi, d)
    return f"[{fl}, {fh}]"


def pct(b: float) -> str:
    return f(100 * (math.exp(b) - 1), 1)


def thousands(x: float) -> str:
    return f"{x/1000:,.0f},000".replace("-", "$-$") if abs(x) >= 1000 else f"{x:.0f}"


def write(name: str, body: str) -> None:
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text("% Written by make_tables.py from ../analysis/findings.yaml; do not edit.\n" + body)


def main() -> None:
    d = load()
    h1, h2, h3 = d["h1"], d["h2"], d["h3"]
    fam = d["families"]
    mag = d["magnitudes"]
    r2, r3, r1 = d["h2_robustness"], d["h3_robustness"], d["h1_robustness"]
    M: dict[str, str] = {}

    # ---- headline numbers -----------------------------------------------------------------------
    H2r, H1r, H3m = h2["record"], h1["record"], h3["main"]
    M.update(
        HtwoB=f(H2r["beta"]), HtwoPct=pct(H2r["beta"]), HtwoNinety=ci(H2r["lo90"], H2r["hi90"]),
        HtwoNinetyFive=ci(H2r["lo95"], H2r["hi95"]), HtwoP=pval(H2r["p"]), HtwoHolm=pval(fam["H2"]["p_holm"]),
        HtwoCRse=f(h2["main"]["se"], 4), HtwoCRp=pval(h2["main"]["p"]), HtwoCRninetyfive=ci(h2["main"]["lo95"], h2["main"]["hi95"]),
        HtwoRI=pval(h2["ri"]["p_ri"]), HtwoSDR=f(h2["se_sdr"], 4), HtwoCells=f"{h2['n_cells']:,}",
        HtwoUsed=f"{h2['main']['n_obs']:,}", HtwoZero=str(h2["n_zero"]), HtwoG=str(H2r["G"]),
        HthreeB=f(H3m["beta"], 3, plus=True), HthreePct=pct(H3m["beta"]), HthreeNinety=ci(H3m["lo90"], H3m["hi90"]),
        HthreeNinetyFive=ci(H3m["lo95"], H3m["hi95"]), HthreeP=pval(H3m["p"]), HthreeHolm=pval(fam["H3"]["p_holm"]),
        HthreeSE=f(H3m["se"], 4), HthreeRI=pval(h3["ri"]["p_ri"]), HthreeSDR=f(h3["se_sdr"], 4),
        HthreeN=f"{H3m['n_obs']:,}", HthreeG=str(H3m["G"]),
        HthreeUnw=f(h3["r14_unweighted"]["beta"], 3, True), HthreeUnwNinety=ci(h3["r14_unweighted"]["lo90"], h3["r14_unweighted"]["hi90"]),
        HthreeMed=f(h3["r13a_median_rif"]["beta"], 3, True), HthreeMedNinety="[" + f(h3["r13a_median_rif"]["lo90"], 4) + ", " + f(h3["r13a_median_rif"]["hi90"]) + "]",
        HthreeMedP=pval(h3["r13a_median_rif"]["p"]),
        HoneB=f(H1r["beta"], 3, True), HoneNinety=ci(H1r["lo90"], H1r["hi90"]), HoneNinetyFive=ci(H1r["lo95"], H1r["hi95"]),
        HoneP=pval(H1r["p"]), HoneQ=pval(fam["H1"]["q_bh"]), HoneCRse=f(h1["main"]["se"], 3), HoneRI=pval(h1["ri"]["p_ri"]),
        HoneCells=f"{h1['n_cells']:,}", HoneMissing=f"{h1['n_missing']:,}", HoneUsed=f"{h1['main']['n_obs']:,}",
    )
    # percent versions of the headline intervals (100(e^b - 1) of the stored endpoints)
    for key, rec in (("Htwo", H2r), ("Hthree", H3m), ("Hone", H1r), ("PAtwo", r2["placebo_age_55_64"]),
                     ("PAone", r1["placebo_age_55_64"])):
        M[key + "PctNinety"] = f"{pct(rec['lo90'])} to {pct(rec['hi90'])}"
        M[key + "PctNinetyFive"] = f"{pct(rec['lo95'])} to {pct(rec['hi95'])}"
    M["HonePct"] = pct(H1r["beta"])
    M["PAonePct"] = pct(r1["placebo_age_55_64"]["beta"])
    # precision achieved (arithmetic on the reported 95% intervals, as RESULTS.md)
    for key, rec in (("Htwo", H2r), ("Hthree", H3m), ("Hone", H1r)):
        se = (rec["hi95"] - rec["lo95"]) / 3.92
        M[key + "EffSE"] = f(se, 4)
        M[key + "MDE"] = f(2.80 * round(se, 4), 3)  # from the rounded se, as RESULTS.md
    M["HtwoMDEdelta"] = f(2.80 * (H2r["hi95"] - H2r["lo95"]) / 3.92 / 0.045, 2)
    M["HthreeMDEdelta"] = f(2.80 * (H3m["hi95"] - H3m["lo95"]) / 3.92 / 0.03, 2)
    M["HoneMDEdelta"] = f(2.80 * (H1r["hi95"] - H1r["lo95"]) / 3.92 / 0.045, 1)

    # magnitudes
    M.update(
        Jobs=f"{mag['jobs']:,.0f}", JobsK=f"{round(mag['jobs'], -3):,.0f}",
        JobsNinety=f"{mag['jobs_90'][0]:,.0f} to {mag['jobs_90'][1]:,.0f}",
        JobsNinetyFive=f"{mag['jobs_95'][0]:,.0f} to {mag['jobs_95'][1]:,.0f}",
        Bill=f"{mag['wage_bill']/1e9:.2f}", BillNinety=f"{mag['wage_bill_90'][0]/1e9:.2f} to {mag['wage_bill_90'][1]/1e9:.2f}",
        BillNinetyFive=f"{mag['wage_bill_95'][0]/1e9:.2f} to {mag['wage_bill_95'][1]/1e9:.2f}",
        Hires=f"$-${-mag['hires_per_year']:,.0f}",
        HiresNinety=f"$-${-mag['hires_per_year_90'][0]:,.0f} to $+${mag['hires_per_year_90'][1]:,.0f}",
        Earn=f"{mag['lifetime_illustration']['annual_earnings_2019_2021usd']:,.0f}",
        LifeFive=f"{mag['lifetime_illustration']['loss_0.05']:,.0f}", LifeNine=f"{mag['lifetime_illustration']['loss_0.09']:,.0f}",
    )
    er = mag["employment_rate_22_25"]
    M.update(ErTwentyNineteen=f"{100*er['2019']:.1f}", ErTwentyTwentyThree=f"{100*er['2023']:.1f}",
             ErTwentyTwentyFour=f"{100*er['2024']:.1f}", ErTwentyTen=f"{100*er['2010']:.1f}")

    # placebo age, rungs, telework
    pa2, pa1, pa3 = r2["placebo_age_55_64"], r1["placebo_age_55_64"], r3["placebo_age_55_64"]
    M.update(
        PAtwo=f(pa2["beta"]), PAtwoNinety=ci(pa2["lo90"], pa2["hi90"]), PAtwoP=pval(pa2["p"]), PAtwoPct=pct(pa2["beta"]),
        PAone=f(pa1["beta"]), PAoneNinety=ci(pa1["lo90"], pa1["hi90"]),
        PAthree=f(pa3["beta"], 3, True), PAthreeNinety=ci(pa3["lo90"], pa3["hi90"]),
        RungTwo=f(r2["r4_rung_26_34"]["beta"]), RungTwoNinety=ci(r2["r4_rung_26_34"]["lo90"], r2["r4_rung_26_34"]["hi90"]),
        WideTwo=f(r2["r4_wide_junior_22_29"]["beta"]),
        SenTwo=f(r2["r5a_seniors_35_44"]["beta"]), NonjTwo=f(r2["r5b_nonjuniors_26_54"]["beta"]),
        TeleTwo=f(r2["r10_telework"]["beta"]), TeleThree=f(r3["r10_telework"]["beta"], 3, True),
        TeleOne=f(r1["r10_telework"]["beta"]), TeleThreeNinety=ci(r3["r10_telework"]["lo90"], r3["r10_telework"]["hi90"]),
        NoTwentyFourTwo=f(r2["r12_without_2024"]["beta"]), UnwTwo=f(r2["r14_unweighted"]["beta"]),
        PDtwo=f(r2["placebo_date"]["beta"], 3, True), PDthree=f(r3["placebo_date"]["beta"]),
        PDone=f(r1["placebo_date"]["beta"], 3, True),
    )
    # event studies
    for key, h in (("Htwo", h2), ("Hthree", h3), ("Hone", h1)):
        es = h["event_study"]
        M[key + "PreBoot"] = pval(es["pretest_p_boot"])
        M[key + "PreAsy"] = pval(es["wald_pre_p_asymptotic"])
        for m, nm in (("Mbar0.5", "Half"), ("Mbar1", "One"), ("Mbar2", "Two")):
            M[key + "RM" + nm] = ci(es["rm"][m]["lb"], es["rm"][m]["ub"])
    M["HtwoESa"] = f(h2["event_study"]["coef"]["es_2023"])
    M["HtwoESb"] = f(h2["event_study"]["coef"]["es_2024"])
    M["HthreeESa"] = f(h3["event_study"]["coef"]["es_23"], 3, True)
    M["HthreeESb"] = f(h3["event_study"]["coef"]["es_24"], 3, True)
    ss = h1["shift_share"]
    M.update(SSeff=f"{ss['effective_n_occupations']:.1f}", SSlin=f(ss["linear_form_beta"]), SSakm=f(ss["se_akm"]),
             SSmaj=f"{ss['eff_n_major_groups']:.1f}")

    # S1, S2, S3
    s1e, s1q, s1p, s2 = h2["s1_acs_employment"], h1["s1_qwi"], h3["s1_acs_pay"], d["s2"]
    M.update(
        SoneE=f(s1e["beta"], 3, True), SoneENinety=ci(s1e["lo90"], s1e["hi90"]), SoneEP=pval(s1e["p"]),
        SoneEQ=pval(fam["S1_acs_employment"]["q_bh"]),
        SoneQ=f(s1q["beta"]), SoneQNinety=ci(s1q["lo90"], s1q["hi90"]), SoneQP=pval(s1q["p"]),
        SoneP=f(s1p["beta"], 3, True), SonePNinety=ci(s1p["lo90"], s1p["hi90"]), SonePP=pval(s1p["p"]),
        Stwo=f(s2["beta"], 3, True), StwoNinety=ci(s2["lo90"], s2["hi90"]), StwoP=pval(s2["p_wild"]),
        StwoQ=pval(fam["S2"]["q_bh"]),
    )
    s3e, s3n = d["s3"]["employment"]["pooled"], d["s3"]["entries"]["pooled"]
    M.update(SthreeE=f(s3e["beta"]), SthreeENinety=ci(s3e["lo90"], s3e["hi90"]), SthreeEQ=pval(d["secondary_bh"]["s3"]["employment"]),
             SthreeN=f(s3n["beta"]), SthreeNNinety=ci(s3n["lo90"], s3n["hi90"]), SthreeNQ=pval(d["secondary_bh"]["s3"]["entries"]))
    s6 = d["s6"]["acs_employment"]
    M.update(SsixSenQthree=f(s6["senior"]["bin2"]["beta"], 2), SsixSenQfour=f(s6["senior"]["bin3"]["beta"], 2),
             SsixSenQfive=f(s6["senior"]["bin4"]["beta"], 2), SsixJunQfive=f(s6["junior"]["bin4"]["beta"], 2, True),
             SsixJunQtwo=f(s6["junior"]["bin1"]["beta"], 2, True))
    # M1 totals
    m1 = mag["m1"]
    tot32 = sum(v for v in m1["projected_2032"]["central"].values())
    tot33 = sum(v for v in m1["projected_2033"]["central"].values())
    M.update(MoneThirtyTwo=f"{round(-tot32, -3):,.0f}", MoneThirtyThree=f"{round(-tot33, -3):,.0f}")

    # measures
    def meas(h: str, r: dict) -> dict:
        return {k: r["r15_measures"][k] for k in ("gpt4_beta", "pre2022", "aioe", "sml", "webb_ai", "webb_robot", "rti")}
    M.update(GptOne=f(r1["r15_measures"]["gpt4_beta"]["beta"], 3, True),
             GptOneNinety=ci(r1["r15_measures"]["gpt4_beta"]["lo90"], r1["r15_measures"]["gpt4_beta"]["hi90"]),
             GptTwo=f(r2["r15_measures"]["gpt4_beta"]["beta"]), WebbTwo=f(r2["r15_measures"]["webb_ai"]["beta"], 3, True),
             HireRate=f(r1["r18_wu_split"]["hire_rate"]["beta"], 3, True),
             HireRateNinety=ci(r1["r18_wu_split"]["hire_rate"]["lo90"], r1["r18_wu_split"]["hire_rate"]["hi90"]),
             EmpBase=f(r1["r18_wu_split"]["employment_base"]["beta"]),
             EmpBaseNinety=ci(r1["r18_wu_split"]["employment_base"]["lo90"], r1["r18_wu_split"]["employment_base"]["hi90"]),
             Hirns=f(r1["r17_hirns"]["beta"]), HirnsNinety=ci(r1["r17_hirns"]["lo90"], r1["r17_hirns"]["hi90"]),
             RateOneHat=f(r1["r9_rate_descriptive"]["rho_hat"]["beta"]),
             RateOneTilde=f(r1["r9_rate_descriptive"]["rho_tilde_split"]["beta"]),
             RateOneWithout=f(r1["r9_rate_descriptive"]["without_control"]["beta"], 3, True),
             RateTwoHat=f(r2["r9_rate_descriptive"]["rho_hat"]["beta"]),
             RateTwoTilde=f(r2["r9_rate_descriptive"]["rho_tilde_split"]["beta"]))

    # post-freeze audit (2026-11-11, logged deviation 2): the 22-25 employment rate with the
    # preregistered denominator (all non-group-quarters persons 22-25), beside the frozen value
    aud = HERE.parent / "analysis" / "audit_employment_rate.json"
    if aud.exists():
        import json
        A = json.loads(aud.read_text())
        for y, nm in (("2019", "Nineteen"), ("2023", "TwentyThree"), ("2024", "TwentyFour"), ("2010", "Ten")):
            M["ErCorr" + nm] = f"{100*A[y]['corrected_all_nongq']:.1f}"
            M["ErOccShare" + nm] = f"{100*A[y]['share_nongq_with_occ_code']:.1f}"
    # post-freeze descriptive decomposition (docs/decisions.md 2026-11-12, specified before running)
    dec = HERE.parent / "analysis" / "decomposition_v5" / "decomposition_v5.json"
    if dec.exists():
        import json
        D = json.loads(dec.read_text())
        M.update(DecJ=f(D["junior_component"], 3, True), DecJNinety=ci(*D["junior_component_90"]),
                 DecM=f(D["midcareer_component"], 3, True), DecMNinety=ci(*D["midcareer_component_90"]),
                 DecR=f(D["b_relative"], 3, True), DecRNinety=ci(*D["b_relative_90"]),
                 DecShare=f"{D['midcareer_share']:.2f}",
                 DecShareNinety=f"{D['midcareer_share_90'][0]:.2f} to {D['midcareer_share_90'][1]:.2f}",
                 DecCorr=f"{D['corr_bJ_bS']:.2f}", DecN=str(D["n_occupations_used"]),
                 DecExcl=str(D["n_excluded_zero_count"]))
        import csv
        rows = list(csv.DictReader(open(dec.parent / "decomposition_levels.csv")))
        piv: dict = {}
        for r in rows:
            piv.setdefault((r["band"], int(r["quintile"])), {})[int(r["year"])] = float(r["index"])
        yrs = [2015, 2016, 2017, 2018, 2019, 2023, 2024]
        write("supp_decomp_levels.tex", "\n".join(
            f"{b} & Q{q} & " + " & ".join(f"{v[y]:.1f}" for y in yrs) + " \\\\"
            for (b, q), v in sorted(piv.items())) + "\n")
    # v6 post-freeze exploratory analyses (docs/decisions.md 2026-11-12, specified before running)
    xd = HERE.parent / "analysis" / "exploratory_v6"
    if (xd / "e1.json").exists():
        import json
        E1 = json.loads((xd / "e1.json").read_text())
        M.update(RecAll=f(E1["ppml_all"]["beta"], 4), RecAllSE=f(E1["ppml_all"]["se"], 4),
                 RecSub=f(E1["ppml_455"]["beta"], 4), RecSubN=f"{E1['ppml_455']['n_obs']:,}",
                 ExclShare=f"{100*E1['excluded']['base_employment_share']:.2f}",
                 ExclMed=f(E1["excluded"]["exposure_quantiles"][2], 2),
                 InclMed=f(E1["included_exposure_quantiles"][2], 2) if "included_exposure_quantiles" in E1 else
                 f(E1["excluded"]["included_exposure_quantiles"][2], 2),
                 DecJNinetyFive=ci(*E1["junior_95"]), DecMNinetyFive=ci(*E1["midcareer_95"]),
                 DecRNinetyFive=ci(*E1["relative_95"]),
                 DecShareNinetyFive=f"{E1['ratio']['share_pct95'][0]:.2f} to {E1['ratio']['share_pct95'][1]:.2f}",
                 DecShareMed=f"{E1['ratio']['share_median']:.2f}",
                 FracCross=f"{100*E1['ratio']['frac_brel_ge0']:.1f}",
                 FracNear=f"{100*E1['ratio']['frac_abs_brel_lt_0.01']:.1f}",
                 LooRelLo=f(E1["loo_relative_range"][0]), LooRelHi=f(E1["loo_relative_range"][1]),
                 LooMidLo=f(E1["loo_midcareer_range"][0]), LooMidHi=f(E1["loo_midcareer_range"][1]),
                 LooJunLo=f(E1["loo_junior_range"][0], 4, True), LooJunHi=f(E1["loo_junior_range"][1], 3, True),
                 TopJ=f(E1["components_drop_top5"]["junior"], 3, True), TopM=f(E1["components_drop_top5"]["midcareer"]),
                 TopR=f(E1["components_drop_top5"]["relative"]))
        for key, nm in (("components_junior_weights", "Jw"), ("components_midcareer_weights", "Mw"),
                        ("components_equal_weights", "Ew")):
            cc = E1[key]
            M["Dec" + nm + "J"] = f(cc["junior"], 3, True)
            M["Dec" + nm + "M"] = f(cc["midcareer"], 3, True)
            M["Dec" + nm + "R"] = f(cc["relative"], 3, True)
            M["Dec" + nm + "Share"] = f"{cc['midcareer'] / cc['relative']:.2f}"
        Q = json.loads((xd / "e2_qwi.json").read_text())
        M.update(QAllZero=f"{Q['dropped_allzero_fe_group']:,}", QSep=f"{Q['dropped_other_separation']:,}",
                 QSepHiresPct=f"{100*Q['hires_in_separation_drops']/Q['hires_total_nonmissing']:.1f}",
                 QAkUsed=f"{Q['state_ak']['used']:,}", QMiUsed=f"{Q['state_mi']['used']:,}")
        A2 = json.loads((xd / "e2_acs.json").read_text())
        M.update(AZeroRet=str(A2["zero_retained"]))
        E3a = json.loads((xd / "e3_acs.json").read_text())
        E3q = json.loads((xd / "e3_qwi.json").read_text())
        for yy in ("2021", "2022", "2023", "2024"):
            M["TacsY" + {"2021": "a", "2022": "b", "2023": "c", "2024": "d"}[yy]] = f(E3a["event_study_ref2019"][f"es_{yy}"]["beta"])
        for yy, l in (("2015", "a"), ("2018", "b"), ("2020", "c"), ("2022", "d"), ("2023", "e"), ("2025", "f")):
            M["TqwiY" + l] = f(E3q["event_study_ref2019"][f"es_{yy}"]["beta"])
        b19a, b19q = E3a["baseline2019_pooled"], E3q["baseline2019_pooled"]
        M.update(BaseAcs=f(b19a["beta"]), BaseAcsNinety=ci(b19a["lo90"], b19a["hi90"]),
                 BaseQwi=f(b19q["beta"]), BaseQwiNinety=ci(b19q["lo90"], b19q["hi90"]))
        import csv
        ft = list(csv.DictReader(open(xd / "e2_ftfy.csv")))
        jr = [float(r["weighted"]) for r in ft if r["band"] == "22-25"]
        mr = [float(r["weighted"]) for r in ft if r["band"] == "35-54"]
        M.update(FtJlo=f"{100*min(jr):.0f}", FtJhi=f"{100*max(jr):.0f}",
                 FtMlo=f"{100*min(mr):.0f}", FtMhi=f"{100*max(mr):.0f}")
        rows = []
        for r in ft:
            rows.append(r)
        piv: dict = {}
        for r in ft:
            piv.setdefault((r["band"], int(r["quintile"])), {})[int(r["year"])] = (float(r["weighted"]), float(r["unweighted"]))
        write("supp_ftfy.tex", "\n".join(
            f"{b} & Q{q} & " + " & ".join(f"{v[y][0]:.3f} ({v[y][1]:.3f})" for y in (2015, 2017, 2019, 2023, 2024)) + " \\\\"
            for (b, q), v in sorted(piv.items())) + "\n")
        fl = list(csv.DictReader(open(xd / "e2_qwi_flow.csv")))
        agg: dict = {}
        for r in fl:
            k = (r["band"], int(r["quintile"]), r["period"])
            agg.setdefault(k, {})[r["status"]] = (int(r["cells"]), float(r["hires"]))
        lines = []
        for (b, q, per), v in sorted(agg.items()):
            tot = sum(c for c, _ in v.values())
            hn = sum(h for st, (c, h) in v.items() if st != "missing")
            used = v.get("used", (0, 0.0))
            lines.append(f"{b} & Q{q} & {per} & {tot:,} & {v.get('missing', (0, 0))[0]:,} & "
                         f"{v.get('all-zero FE group', (0, 0))[0]:,} & {v.get('separation or other', (0, 0))[0]:,} & "
                         f"{used[0]:,} & {100*used[1]/hn:.1f} \\\\")
        write("supp_qwi_flow.tex", "\n".join(lines) + "\n")
        lv = list(csv.DictReader(open(xd / "e1_levels.csv")))
        write("supp_decomp_levels455.tex", "\n".join(
            f"{r['band'].replace('J','juniors 22--25').replace('S','mid-career 35--54')} & Q{r['quintile']} & "
            + " & ".join(f"{float(r[str(y)]):.1f}" for y in (2015, 2016, 2017, 2018, 2019, 2023, 2024)) + " \\\\"
            for r in lv if r["sample"] == "455") + "\n")
    if (xd / "e4_increment.json").exists():
        import json
        I4 = json.loads((xd / "e4_increment.json").read_text())
        B4 = json.loads((xd / "e4_balanced.json").read_text())
        for key, nm in (("mean2324_minus_2022", "IncAcs"), ("2023_minus_2022", "IncAcsA"), ("2024_minus_2022", "IncAcsB")):
            r = I4["acs"][key]
            M[nm] = f(r["estimate"]); M[nm + "NinetyFive"] = ci(r["lo95"], r["hi95"]); M[nm + "P"] = pval(r["p"])
        for key, nm in (("mean232425_minus_2022", "IncQwi"), ("2025_minus_2022", "IncQwiC")):
            r = I4["qwi"][key]
            M[nm] = f(r["estimate"]); M[nm + "NinetyFive"] = ci(r["lo95"], r["hi95"]); M[nm + "P"] = pval(r["p"])
        bs = B4["balanced_support"]
        M.update(BalB=f(bs["beta"], 4, True), BalNinety=ci(bs["lo90"], bs["hi90"]), BalNinetyFive=ci(bs["lo95"], bs["hi95"]),
                 BalPairs=f"{bs['n_state_unit_pairs']:,}", BalPairsTot=f"{B4['n_state_unit_pairs_total']:,}",
                 BalN=f"{bs['n_obs']:,}")
        e3q = json.loads((xd / "e3_qwi.json").read_text())["baseline2019_pooled"]
        M["BaseQwiNinetyFive"] = ci(e3q["lo95"], e3q["hi95"])
        ft = list(csv.DictReader(open(xd / "e2_ftfy.csv")))
        sel = {(r["band"], int(r["quintile"]), int(r["year"])): float(r["weighted"]) for r in ft}
        pre_ = lambda b, q: sum(sel[(b, q, y)] for y in (2015, 2016, 2017, 2018, 2019)) / 5
        post_ = lambda b, q: sum(sel[(b, q, y)] for y in (2023, 2024)) / 2
        write("main_ftfy.tex", "\n".join(
            f"{b} & Q{q} & {100*pre_(b, q):.1f} & {100*post_(b, q):.1f} & "
            + f"{100*(post_(b, q) - pre_(b, q)):+.1f}".replace("-", "$-$") + " \\\\"
            for b in ("22-25", "35-54") for q in (1, 2, 3, 4, 5)) + "\n")
    # v8 checks C1-C4 (docs/decisions.md 2026-11-12/14; post-freeze, exploratory, no labels)
    if (xd / "c1_dominance.json").exists():
        import json
        C1 = json.loads((xd / "c1_dominance.json").read_text())
        M.update(DomD=f(C1["D"], 3), DomDNinety=ci(*C1["D_90"]), DomDNinetyFive=ci(*C1["D_95"]),
                 DomFrac=f"{100*C1['frac_D_lt_0']:.1f}",
                 # the same contrast written as b_S + b_J (= -D): positive when the mid-career share
                 # of a negative relative slope exceeds one-half
                 MajC=f(-C1["D"], 3, True), MajCNinety=ci(-C1["D_90"][1], -C1["D_90"][0]),
                 MajCNinetyFive=ci(-C1["D_95"][1], -C1["D_95"][0]), MajFrac=f"{100*C1['frac_D_lt_0']:.1f}")
    if (xd / "c3_timing_record.json").exists():
        import json
        C3 = json.loads((xd / "c3_timing_record.json").read_text())
        for key, nm in (("c3_avg", "TrIncAcs"), ("c3_2024", "TrIncAcsB")):
            r = C3[key]["record"]
            M[nm] = f(r["beta"]); M[nm + "NinetyFive"] = ci(r["lo95"], r["hi95"])
            M[nm + "Ninety"] = ci(r["lo90"], r["hi90"]); M[nm + "P"] = pval(r["p"])
            c = C3[key]["cr1"]
            M[nm + "CrNinetyFive"] = ci(c["lo95"], c["hi95"])
    aud = HERE.parent / "analysis" / "audit_employment_rate.json"
    if aud.exists():
        import json
        A_ = json.loads(aud.read_text())
        M.update(ErCivNineteen=f"{100*A_['2019']['civilian_nongq']:.1f}", ErCivTwentyFour=f"{100*A_['2024']['civilian_nongq']:.1f}")
    M["HoneDropped"] = f"{h1['n_cells'] - h1['n_missing'] - h1['main']['n_obs']:,}"
    M["HoneNonMissing"] = f"{h1['n_cells'] - h1['n_missing']:,}"
    M["HtwoDropped"] = f"{h2['n_cells'] - h2['main']['n_obs']:,}"
    write("macros.tex", "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in sorted(M.items())))

    # ---- Table: the preregistered hypotheses --------------------------------------------------------
    rows = []
    def hrow(name, b, rec, p, adj, delta, pos, lab):
        rows.append(f"{name} & {f(b, 3, True)} & {pct(b)} & {ci(rec['lo90'], rec['hi90'])} & {ci(rec['lo95'], rec['hi95'])} & "
                    f"{pval(p)} & {adj} & {delta} & {pos} & {lab} \\\\")
    rows.append(r"\multicolumn{10}{@{}l}{\emph{Confirmatory family (Holm over two)}}\\")
    hrow("Junior employment, ACS (H2)", H2r["beta"], H2r, H2r["p"], pval(fam["H2"]["p_holm"]), "0.045", "excludes 0; crosses $-\\Delta$", "detected")
    hrow("Junior--mid-career pay gap, ACS (H3)", H3m["beta"], H3m, H3m["p"], pval(fam["H3"]["p_holm"]), "0.03", "excludes 0; inside $\\pm\\Delta$", "detected; smaller than $\\Delta$")
    rows.append(r"\addlinespace\multicolumn{10}{@{}l}{\emph{Secondary family (Benjamini--Hochberg at 10\%)}}\\")
    hrow("Junior new hires, QWI (H1)", H1r["beta"], H1r, H1r["p"], pval(fam["H1"]["q_bh"]), "0.045", "includes 0; beyond $\\pm\\Delta$", "inconclusive")
    hrow("Software group, ACS employment (S1)", s1e["beta"], s1e, s1e["p"], pval(fam["S1_acs_employment"]["q_bh"]), "0.10", "includes 0; beyond $\\pm\\Delta$", "inconclusive")
    hrow("Job-to-job hires 25--34, J2J (S2)", s2["beta"], s2, s2["p_wild"], pval(fam["S2"]["q_bh"]), "0.045", "includes 0; beyond $\\pm\\Delta$", "inconclusive")
    write("hypotheses.tex", "\n".join(rows) + "\n")

    # ---- Table: H2 and H3 robustness side by side -------------------------------------------------------
    pairs = [
        ("Main estimate", h2["main"], H3m),
        ("Juniors 22--29", r2["r4_wide_junior_22_29"], r3["r4_wide_junior_22_29"]),
        ("Next rung 26--34 in place of 22--25", r2["r4_rung_26_34"], r3["r4_rung_26_34"]),
        ("Mid-career 35--44 only", r2["r5a_seniors_35_44"], r3["r5a_seniors_35_44"]),
        ("All non-juniors 26--54", r2["r5b_nonjuniors_26_54"], r3["r5b_nonjuniors_26_54"]),
        ("Potential experience $\\le 3$ in place of age", r2["r6_potential_experience"], r3["r6_potential_experience"]),
        ("Pre window from 2012", r2["r7a_pre_from_2012"], r3["r7a_pre_from_2012"]),
        ("Pre window with 2021--2022", r2["r7b_pre_with_2021_2022"], r3["r7b_pre_with_2021_2022"]),
        ("Without ACS 2024", r2["r12_without_2024"], r3["r12_without_2024"]),
        ("Unweighted", r2["r14_unweighted"], h3["r14_unweighted"]),
        ("$+$ teleworkability $\\times$ Post $\\times$ junior", r2["r10_telework"], r3["r10_telework"]),
        ("Rate control, $\\hat\\rho$ (descriptive)", r2["r9_rate_descriptive"]["rho_hat"], None),
        ("Rate control, $\\tilde\\rho$ split-half (descriptive)", r2["r9_rate_descriptive"]["rho_tilde_split"], None),
        ("Median gap (RIF)", None, h3["r13a_median_rif"]),
        ("Hourly wage", None, r3["r13b_hourly"]),
        ("\\addlinespace Placebo date (2015--17 vs 2010--13)", r2["placebo_date"], r3["placebo_date"]),
        ("\\textbf{Older-age contrast (55--64 vs 35--54)}", pa2, pa3),
    ]
    def cell(r):
        if r is None:
            return " & & "
        return f"{f(r['beta'], 3, True)} & {ci(r['lo90'], r['hi90'])} & {pval(r['p'])}"
    write("robustness.tex", "\n".join(f"{n} & {cell(a)} & {cell(b)} \\\\" for n, a, b in pairs) + "\n")

    # ---- Table: exposure measures --------------------------------------------------------------------
    bh = d["secondary_bh"]["measures"]
    names = [("gpt4_beta", "Eloundou GPT-4 $\\beta$"), ("pre2022", "Pre-2022 tasks, human $\\beta$"), ("aioe", "AIOE (Felten et al.)"),
             ("sml", "SML (Brynjolfsson et al.)"), ("webb_ai", "Webb AI$^{\\dagger}$"), ("webb_robot", "Placebo: Webb robots$^{\\dagger}$"),
             ("rti", "Placebo: routine task intensity")]
    rows = []
    for k, nm in names:
        cells = []
        for h, r in (("h1", r1), ("h2", r2), ("h3", r3)):
            x = r["r15_measures"][k]
            cells.append(f"{f(x['beta'], 3, True)} {ci(x['lo90'], x['hi90'])} & {pval(bh[h + '_' + k])}")
        rows.append(f"{nm} & " + " & ".join(cells) + " \\\\")
    write("measures.tex", "\n".join(rows) + "\n")

    # ---- Table: event studies -------------------------------------------------------------------------
    rows = []
    for nm, h in (("H2 employment", h2), ("H3 pay gap", h3)):
        es = h["event_study"]
        ys = [k for k in es["coef"]]  # H2 keys es_2015..., H3 keys es_15... (as stored)
        cs = " & ".join(f"{f(es['coef'][y], 3, True)} ({f(es['se'][y], 3)})" for y in ys)
        rows.append(f"{nm} & {cs} & {pval(es['pretest_p_boot'])} & {ci(es['rm']['Mbar1']['lb'], es['rm']['Mbar1']['ub'])} \\\\")
    write("event_acs.tex", "\n".join(rows) + "\n")

    # ---- Table: H1 against Tucker and Wu (numbers ours from the record; theirs as in prereg §0.2) ----------
    # written in the .tex by hand with macros; nothing here.

    # ---- Supplement: H1 robustness -----------------------------------------------------------------
    labs = [("r1_hira", "All hires (HirA) in place of new hires"), ("r2_balanced", "Balanced panel (never-suppressed series)"),
            ("r3_national", "National sums of state cells"), ("r4_rung_25_34", "Next rung 25--34 in place of 22--24"),
            ("r5a_seniors_35_44", "Mid-career 35--44 only"), ("r5b_nonjuniors_25_54", "All non-juniors 25--54"),
            ("r7a_pre_from_2012", "Pre window from 2012"), ("r7b_pre_with_2022q1_q3", "Pre window with 2022Q1--Q3"),
            ("r8_post_from_2023q3", "Post window from 2023Q3"), ("r10_telework", "$+$ teleworkability $\\times$ Post $\\times$ junior"),
            ("r11_acs_staffing", "Industry exposure from ACS 2019 staffing"), ("r17_hirns", "Stable new hires (HirNS)"),
            ("placebo_date", "Placebo date (2015--17 vs 2010--14)"), ("placebo_age_55_64", "Older-age contrast (55--64 vs 35--54)")]
    rows = [f"Main estimate (test of record) & {f(H1r['beta'], 3, True)} & & {ci(H1r['lo90'], H1r['hi90'])} & {ci(H1r['lo95'], H1r['hi95'])} & {pval(H1r['p'])} \\\\"]
    for k, nm in labs:
        x = r1[k]
        rows.append(f"{nm} & {f(x['beta'], 3, True)} & {f(x['se'], 3)} & {ci(x['lo90'], x['hi90'])} & {ci(x['lo95'], x['hi95'])} & {pval(x['p'])} \\\\")
    for k, nm in (("hire_rate", "Hire rate: new hires with log EmpS offset (separate fit)"), ("employment_base", "Employment base: EmpS (separate fit)")):
        x = r1["r18_wu_split"][k]
        rows.append(f"{nm} & {f(x['beta'], 3, True)} & {f(x['se'], 3)} & {ci(x['lo90'], x['hi90'])} & {ci(x['lo95'], x['hi95'])} & {pval(x['p'])} \\\\")
    for k, nm in (("rho_hat", "Rate control, $\\hat\\rho$ (descriptive)"), ("rho_tilde_split", "Rate control, $\\tilde\\rho$ (descriptive)")):
        x = r1["r9_rate_descriptive"][k]
        rows.append(f"{nm} & {f(x['beta'], 3, True)} & {f(x['se_boot'], 3)} & {ci(x['lo90'], x['hi90'])} & {ci(x['lo95'], x['hi95'])} & \\\\")
    write("supp_h1_robustness.tex", "\n".join(rows) + "\n")

    lo = r1["r16_leave_one_sector_out"]
    write("supp_loso.tex", ", ".join(f"{x['left_out']}: {f(x['beta'], 3, True)} ({f(x['se'], 3)})" for x in lo) + ".\n")

    # H1 quarterly event study
    es = h1["event_study"]
    keys = list(es["coef"].keys())
    def yq(k):  # es_8060 -> quarters since 0 AD
        q = int(k.split("_")[1]); return q // 4, q % 4 + 1
    byyear: dict[int, list[str]] = {}
    for k in keys:
        y, q = yq(k)
        byyear.setdefault(y, ["", "", "", ""])[q - 1] = f"{f(es['coef'][k], 3, True)} ({f(es['se'][k], 3)})"
    write("supp_h1_es.tex", "\n".join(f"{y} & " + " & ".join(v) + " \\\\" for y, v in sorted(byyear.items())) + "\n")

    # S5
    grp = [("educ_less_ba", "Less than BA"), ("educ_ba", "BA"), ("educ_graduate", "Graduate degree"), ("SEX_male", "Men"),
           ("SEX_female", "Women"), ("race_hispanic", "Hispanic"), ("race_white_nh", "White, non-Hispanic"),
           ("race_black_nh", "Black, non-Hispanic"), ("race_asian_nh", "Asian, non-Hispanic"), ("race_other_nh", "Other, non-Hispanic"),
           ("nativity_native", "US-born"), ("nativity_foreign_born", "Foreign-born")]
    s5, q5 = d["s5"], d["secondary_bh"]["s5"]
    rows = []
    for k, nm in grp:
        a, b = s5[k]["h2"], s5[k]["h3"]
        rows.append(f"{nm} & {f(a['beta'], 3, True)} & {ci(a['lo90'], a['hi90'])} & {pval(q5[k + '_h2'])} & "
                    f"{f(b['beta'], 3, True)} & {ci(b['lo90'], b['hi90'])} & {pval(q5[k + '_h3'])} \\\\")
    write("supp_s5.tex", "\n".join(rows) + "\n")

    # S4
    s4q, s4a, q4 = d["s4_qwi"], d["s4_acs"], d["secondary_bh"]["s4"]
    rows = []
    fa = ["0--1 years", "2--3 years", "4--5 years", "6--10 years", "11+ years"]   # LEHD label_firmage
    fs = ["0--19 employees", "20--49", "50--249", "250--499", "500+"]           # LEHD label_firmsize
    for k, nm in [("firmage_%d" % i, "QWI firm age " + fa[i - 1]) for i in range(1, 6)] + [("firmsize_%d" % i, "QWI firm size " + fs[i - 1]) for i in range(1, 6)] + \
            [("sex_1", "QWI men"), ("sex_2", "QWI women"), ("region_northeast", "QWI Northeast"), ("region_midwest", "QWI Midwest"),
             ("region_south", "QWI South"), ("region_west", "QWI West")]:
        x = s4q[k]
        rows.append(f"{nm} & {f(x['beta'], 3, True)} & {ci(x['lo90'], x['hi90'])} & {pval(q4['qwi_' + k])} \\\\")
    for k, nm in [("sex_1", "ACS men"), ("sex_2", "ACS women"), ("region_northeast", "ACS Northeast"), ("region_midwest", "ACS Midwest"),
                  ("region_south", "ACS South"), ("region_west", "ACS West")]:
        x = s4a[k]
        rows.append(f"{nm} & {f(x['beta'], 3, True)} & {ci(x['lo90'], x['hi90'])} & {pval(q4['acs_' + k])} \\\\")
    write("supp_s4.tex", "\n".join(rows) + "\n")

    # M1 by major group
    names = {"15": "Computer and mathematical", "13": "Business and financial", "11": "Management", "43": "Office and administrative support",
             "41": "Sales", "17": "Architecture and engineering", "19": "Life, physical and social science", "27": "Arts, design, media",
             "29": "Healthcare practitioners", "23": "Legal", "25": "Education and library", "21": "Community and social service",
             "39": "Personal care and service", "33": "Protective service", "31": "Healthcare support"}
    c32, b32, b9532, c33, b33 = (m1["projected_2032"]["central"], m1["projected_2032"]["band_90"], m1["projected_2032"]["band_95"],
                                  m1["projected_2033"]["central"], m1["projected_2033"]["band_90"])
    rows = []
    for g in sorted(names, key=lambda g: c32[g]):
        rows.append(f"{g} {names[g]} & {m1['pi_by_major'][g]:.2f} & {f(c32[g]/1000, 1)} & {ci(b32[g]['lo']/1000, b32[g]['hi']/1000, 1)} & "
                    f"{ci(b9532[g]['lo']/1000, b9532[g]['hi']/1000, 1)} & {f(c33[g]/1000, 1)} & {ci(b33[g]['lo']/1000, b33[g]['hi']/1000, 1)} \\\\")
    write("supp_m1.tex", "\n".join(rows) + "\n")

    # S1 extras
    rows = [
        f"QWI new hires, matched test (descriptive) & {f(s1q['beta'], 3, True)} & {ci(s1q['lo90'], s1q['hi90'])} & {pval(s1q['p'])} \\\\",
        f"ACS pay, matched test (no family) & {f(s1p['beta'], 3, True)} & {ci(s1p['lo90'], s1p['hi90'])} & {pval(s1p['p'])} \\\\",
        f"QWI, CR1 (not of record) & {f(h1['s1_qwi_cr']['beta'], 3, True)} & {ci(h1['s1_qwi_cr']['lo90'], h1['s1_qwi_cr']['hi90'])} & {pval(h1['s1_qwi_cr']['p'])} \\\\",
        f"ACS employment, CR1 (not of record) & {f(h2['s1_acs_employment_cr']['beta'], 3, True)} & {ci(h2['s1_acs_employment_cr']['lo90'], h2['s1_acs_employment_cr']['hi90'])} & {pval(h2['s1_acs_employment_cr']['p'])} \\\\",
        f"NAICS 518, CR1 & {f(h1['s1_qwi_related_518_cr']['beta'], 3, True)} & {ci(h1['s1_qwi_related_518_cr']['lo90'], h1['s1_qwi_related_518_cr']['hi90'])} & {pval(h1['s1_qwi_related_518_cr']['p'])} \\\\",
        f"Computer and information research scientists, CR1 & {f(h2['s1_acs_comp_research_15_1221_cr']['beta'], 3, True)} & {ci(h2['s1_acs_comp_research_15_1221_cr']['lo90'], h2['s1_acs_comp_research_15_1221_cr']['hi90'])} & {pval(h2['s1_acs_comp_research_15_1221_cr']['p'])} (stored as 0, numerical underflow) \\\\",
        f"Data scientists (mixed cell), CR1 & {f(h2['s1_acs_data_scientists_mixed_15_2051_cr']['beta'], 3, True)} & {ci(h2['s1_acs_data_scientists_mixed_15_2051_cr']['lo90'], h2['s1_acs_data_scientists_mixed_15_2051_cr']['hi90'])} & {pval(h2['s1_acs_data_scientists_mixed_15_2051_cr']['p'])} \\\\",
    ]
    write("supp_s1.tex", "\n".join(rows) + "\n")
    popsci_inputs(d)
    print(f"wrote {len(M)} macros and tables to {OUT}")


def popsci_inputs(d: dict) -> None:
    """Tidy CSVs for the plain-language figures (presentation only; percent = 100(e^b - 1)).

    Intervals: the stored ones where the record has them (H2's inverted wild intervals; the CR1
    intervals of the robustness rows); for the S6 levels, normal intervals from the stored se, as
    in make_figures.R.
    """
    import csv
    out = HERE.parent / "popsci" / "figures" / "data"
    out.mkdir(parents=True, exist_ok=True)
    P = lambda b: 100 * (math.exp(b) - 1)
    rows = []
    h2r = d["h2"]["record"]
    r2 = d["h2_robustness"]
    for band, r, src in (("22–25", h2r, "test of record"), ("26–34", r2["r4_rung_26_34"], "CR1"),
                         ("55–64", r2["placebo_age_55_64"], "CR1")):
        rows.append(dict(band=band, estimate=P(r["beta"]), **{"lower_0.9": P(r["lo90"]), "upper_0.9": P(r["hi90"]),
                    "lower_0.95": P(r["lo95"]), "upper_0.95": P(r["hi95"])}, interval=src))
    with open(out / "popsci_ages.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    # v6: the levels chart is absolute (index 2015-19 = 100, mean of 2023 and 2024, all occupations),
    # from the post-freeze decomposition output (docs/decisions.md 2026-11-12)
    lvf = HERE.parent / "analysis" / "decomposition_v5" / "decomposition_levels.csv"
    if lvf.exists():
        L = list(csv.DictReader(open(lvf)))
        agg: dict = {}
        for r in L:
            if int(r["year"]) in (2023, 2024):
                agg.setdefault((r["band"], int(r["quintile"])), []).append(float(r["index"]))
        with open(out / "popsci_levels_index.csv", "w", newline="") as fh:
            w = csv.writer(fh); w.writerow(["band", "quintile", "index"])
            for (band, q), v in sorted(agg.items()):
                w.writerow([band, q, sum(v) / len(v)])
    rows = []
    s6 = d["s6"]["acs_employment"]
    for series in ("junior", "senior"):
        for i in range(1, 5):
            b, se = s6[series][f"bin{i}"]["beta"], s6[series][f"bin{i}"]["se"]
            rows.append(dict(series=series, quintile=i + 1, estimate=P(b),
                             **{"lower_0.9": P(b - 1.6449 * se), "upper_0.9": P(b + 1.6449 * se),
                                "lower_0.95": P(b - 1.96 * se), "upper_0.95": P(b + 1.96 * se)}))
    with open(out / "popsci_levels.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


if __name__ == "__main__":
    main()
