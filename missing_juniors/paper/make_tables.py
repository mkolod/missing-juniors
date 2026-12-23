"""The paper manuscript tables and number macros, written from the frozen record only.

Reads ../analysis/findings.yaml (frozen real run of 2026-11-09, tag prereg-v1 plus logged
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


class _N(str):
    """A formatted number that remembers the values it was formatted from (for the percent macros)."""
    raw: tuple = ()


def _tag(s: str, *raw: float) -> "_N":
    r = _N(s)
    r.raw = raw
    return r


def f(x: float, d: int = 3, plus: bool = False) -> str:
    return _tag(_f(x, d, plus), x)


def _f(x: float, d: int = 3, plus: bool = False) -> str:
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
    return _tag(f"[{fl}, {fh}]", lo, hi)


def pct(b: float) -> str:
    return f(100 * (math.exp(b) - 1), 1)


def _pf(x: float, plus: bool = False) -> str:
    # percent with one decimal; a value that rounds to zero keeps one significant digit, so its sign shows
    d = 1 if x == 0 or abs(x) >= 0.05 else int(-math.floor(math.log10(abs(x))))
    return _f(x, d, plus)


def P(b: float, plus: bool = True) -> str:
    """100(exp(b) - 1) of a log-scale estimate, in percent (author decision 2026-11-22)."""
    return _pf(100 * (math.exp(b) - 1), plus)


def Pci(lo: float, hi: float) -> str:
    """The same transform applied to each interval end separately."""
    return f"[{_pf(100 * (math.exp(lo) - 1))}, {_pf(100 * (math.exp(hi) - 1))}]"


def Pm(v: str) -> str:
    """Percent version of a macro formatted by f() (estimate) or ci() (interval)."""
    raw = getattr(v, "raw", ())
    if len(raw) == 1:
        return P(raw[0])
    if len(raw) == 2:
        return Pci(*raw)
    raise ValueError(f"macro value {v!r} carries no raw value")


def thousands(x: float) -> str:
    return f"{x/1000:,.0f},000".replace("-", "$-$") if abs(x) >= 1000 else f"{x:.0f}"


def write(name: str, body: str) -> None:
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text("% Written by make_tables.py from ../analysis/findings.yaml; do not edit.\n" + body)


# Coefficient macros (log scale) that the tables show in percent, 100(exp(x) - 1) of the estimate and of each
# interval end (author decision 2026-11-22); each gets a twin named <macro>Pc.
PCT_MACROS = ("DecJ", "DecS", "DecR", "MajC", "DecJNinetyFive", "DecSNinetyFive", "DecRNinetyFive", "MajCNinetyFive",
              "VcMgJNinetyFive", "CmMgS", "VcMgRNinetyFive", "VcMgMajNinetyFive",
              "JwJ", "JwS", "JwR", "JwMaj", "JwOccJ", "JwOccS", "JwOccR", "JwOccMaj", "JwMgJ", "JwMgS", "JwMgR", "JwMgMaj",
              "DecMwJ", "DecMwS", "DecMwR", "DecEwJ", "DecEwS", "DecEwR", "LooJunLo", "LooJunHi", "LooRelLo", "LooRelHi",
              "HoneB", "HoneNinetyFive", "BaseQwi", "BaseQwiNinetyFive", "IncQwi", "IncQwiNinetyFive", "BalB", "BalNinetyFive",
              "DecM", "DecJNinety", "DecMNinety", "DecRNinety", "DecMNinetyFive", "HthreeB", "HthreeNinetyFive",
              # v9.5 prose (v9.4 critiques): joint age fit, leave-one-group-out, telework pay, subgroup estimates
              "VsJ", "VsR", "VsO", "VsJR", "VsJRNinetyFive", "VsJO", "VsJONinetyFive", "LogoLo", "LogoHi",
              "TeleThree", "TeleThreeNinety", "CompBa", "CompNoBa", "CompNat", "CompFor", "CompBaInc", "CompNoBaInc",
              "CompNatInc", "CompForInc", "CompStd", "CompStdNinetyFive",
              "CompBaNinetyFive", "CompNoBaNinetyFive", "CompNatNinetyFive", "CompForNinetyFive", "CompNatIncNinetyFive",
              "CompAtwo", "CompAfive", "CompAtwoInc", "CompAthreeInc", "CompAfourInc", "CompAfiveInc", "CompAllInc",
              "CompStdInc", "CompStdIncNinetyFive")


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
        # the same quantities rounded for the text (v9.9), as RESULTS.md
        JobsH=f"{round(mag['jobs'], -2):,.0f}",
        JobsNinetyFiveH=f"{round(mag['jobs_95'][0], -2):,.0f} to {round(mag['jobs_95'][1], -2):,.0f}",
        BillOne=f"{mag['wage_bill']/1e9:.1f}",
        BillNinetyFiveOne=f"{mag['wage_bill_95'][0]/1e9:.1f} to {mag['wage_bill_95'][1]/1e9:.1f}",
        HiresExtraH=f"{round(-mag['hires_per_year'], -2):,.0f}",
        HiresExtraNinetyFiveHi=f"{round(-mag['hires_per_year_95'][0], -2):,.0f}",
        HiresFewerNinetyFiveHi=f"{round(mag['hires_per_year_95'][1], -2):,.0f}",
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
    jb = [s6["junior"][f"bin{i}"]["beta"] for i in range(1, 5)]
    M.update(SsixJunPctLo=pct(min(jb)), SsixJunPctHi=pct(max(jb)))
    M.update(**{f"SsixSenPctQ{w}": pct(s6["senior"][f"bin{i}"]["beta"]) for i, w in ((2, "three"), (3, "four"), (4, "five"))})  # percent, 100(exp(b)-1) (2026-11-22)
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
                 DecS=f(-E1["components_both_weights"]["midcareer"] if "components_both_weights" in E1 else -D["midcareer_component"], 3, True),
                 DecSNinetyFive=ci(-E1["midcareer_95"][1], -E1["midcareer_95"][0]),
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
            M["Dec" + nm + "S"] = f(-cc["midcareer"], 3, True)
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
            f"{b} & Q{q} & " + " & ".join(f"{v[y][0]:.3f} ({v[y][1]:.3f})" for y in (2015, 2016, 2017, 2018, 2019, 2023, 2024)) + " \\\\"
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
    v9_tables(d, M, xd)
    v92_tables(M)
    v94_tables(M)
    v95_tables(M)
    v96_tables(M)
    v97_tables(M)
    aud = HERE.parent / "analysis" / "audit_employment_rate.json"
    if aud.exists():
        import json
        A_ = json.loads(aud.read_text())
        M.update(ErCivNineteen=f"{100*A_['2019']['civilian_nongq']:.1f}", ErCivTwentyFour=f"{100*A_['2024']['civilian_nongq']:.1f}")
    M["HoneDropped"] = f"{h1['n_cells'] - h1['n_missing'] - h1['main']['n_obs']:,}"
    M["HoneNonMissing"] = f"{h1['n_cells'] - h1['n_missing']:,}"
    M["HtwoDropped"] = f"{h2['n_cells'] - h2['main']['n_obs']:,}"
    M.update(HalfUpPct=pct(0.5), HalfDownPct=pct(-0.5).replace("$-$", ""), DeltaEmpPct=pct(0.045), DeltaPayPct=pct(0.03), DeltaSwPct=pct(0.10))  # the frozen margins in percent
    for k in PCT_MACROS:
        if k in M:
            M[k + "Pc"] = Pm(M[k])
    # v9.6.1: "a to b" forms of bracketed intervals for the author's prose (same strings, no new numbers)
    for k in ("PAtwoNinety", "WnRecNinetyFive", "WnMgNinetyFive", "HtwoRMOne", "TeleThreeNinetyPc", "VpSelNinetyFive",
              "SoneENinety", "StwoNinety", "SthreeENinety", "SthreeNNinety", "VsJONinetyFive",
              "VcovNineNinetyFive", "VcovEightNinetyFive", "MgBNinetyFive", "MgBNinety", "WnOccNinetyFive"):
        if k in M:
            M[k + "Text"] = M[k].strip("[]").replace(", ", " to ")
    _w = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten",
          11: "eleven", 12: "twelve", 13: "thirteen", 14: "fourteen", 15: "fifteen", 16: "sixteen", 17: "seventeen",
          18: "eighteen", 19: "nineteen"}
    for k in ("VcovBelowEight", "MgBFits", "CcMerged", "WnSupp", "WnImpTwentyOne"):
        if k in M and int(M[k]) in _w:
            M[k + "Word"] = _w[int(M[k])]
            M[k + "WordCap"] = _w[int(M[k])].capitalize()
    write("macros.tex", "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in sorted(M.items())))

    # ---- Table: the preregistered hypotheses --------------------------------------------------------
    rows, crows = [], []
    def hrow(name, b, rec, p, adj, delta, pos, lab):
        rows.append(f"{name} & {f(b, 3, True)} & {pct(b)} & {ci(rec['lo90'], rec['hi90'])} & {ci(rec['lo95'], rec['hi95'])} & "
                    f"{pval(p)} & {adj} & {delta} & {pos} & {lab} \\\\")
        crows.append(f"{name} & {P(b)} & {Pci(rec['lo90'], rec['hi90'])} & {Pci(rec['lo95'], rec['hi95'])} & "
                     f"{pval(p)} & {adj} & {lab} \\\\")
    rows.append(r"\multicolumn{10}{@{}l}{\emph{Confirmatory family (Holm over two)}}\\")
    crows.append(rows[-1])
    hrow("Junior employment, ACS (H2)", H2r["beta"], H2r, H2r["p"], pval(fam["H2"]["p_holm"]), "0.045", "excludes 0; crosses $-\\Delta$", "detected")
    mgf = HERE.parent / "analysis" / "exploratory_v9" / "c9_major_clusters.json"
    if mgf.exists():
        import json
        MG = json.loads(mgf.read_text())["major_group"]
        R_ = MG["record"]
        rows.append(f"\\quad clustered by 22 SOC major groups, 999 draws (v9.1; post-freeze; no label) & {f(R_['beta'], 3, True)} & {pct(R_['beta'])} & "
                    f"{ci(R_['lo90'], R_['hi90'])} & {ci(R_['lo95'], R_['hi95'], 4)} & {pval(R_['p'])} & & & & \\\\")
        k1 = HERE.parent / "analysis" / "exploratory_v92" / "k1_major_stable.json"
        if k1.exists():
            R2 = json.loads(k1.read_text())["record_B99999"]
            for tgt, pcol in ((rows, True), (crows, False)):
                mid = f" & {pct(R2['beta'])}" if pcol else ""
                tail = " & & & & \\\\" if pcol else " & & \\\\"
                b_ = f(R2['beta'], 3, True) if pcol else P(R2['beta'])
                i_ = f"{ci(R2['lo90'], R2['hi90'])} & {ci(R2['lo95'], R2['hi95'], 4)}" if pcol else f"{Pci(R2['lo90'], R2['hi90'])} & {Pci(R2['lo95'], R2['hi95'])}"
                tgt.append(f"\\quad clustered by 22 SOC major groups, {R2['B']:,} draws (post-freeze; no label) & {b_}{mid} & "
                           f"{i_} & {R2['p']:.3f}{tail}")
    hrow("Junior--mid-career pay gap, ACS (H3)", H3m["beta"], H3m, H3m["p"], pval(fam["H3"]["p_holm"]), "0.03", "excludes 0; inside $\\pm\\Delta$", "detected; smaller than $\\Delta$")
    rows.append(r"\addlinespace\multicolumn{10}{@{}l}{\emph{Secondary family (Benjamini--Hochberg at 10\%)}}\\")
    crows.append(rows[-1])
    hrow("Junior new hires, QWI (H1)", H1r["beta"], H1r, H1r["p"], pval(fam["H1"]["q_bh"]), "0.045", "includes 0; beyond $\\pm\\Delta$", "inconclusive")
    hrow("Software group, ACS employment (S1)", s1e["beta"], s1e, s1e["p"], pval(fam["S1_acs_employment"]["q_bh"]), "0.10", "includes 0; beyond $\\pm\\Delta$", "inconclusive")
    hrow("Job-to-job hires 25--34, J2J (S2)", s2["beta"], s2, s2["p_wild"], pval(fam["S2"]["q_bh"]), "0.045", "includes 0; beyond $\\pm\\Delta$", "inconclusive")
    write("supp_hypotheses_full.tex", "\n".join(rows) + "\n")
    crows = [r.replace("\\multicolumn{10}", "\\multicolumn{7}") for r in crows]
    write("hypotheses.tex", "\n".join(crows) + "\n")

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
             ("sml", "SML (Brynjolfsson et al.)"), ("webb_ai", "Webb AI"), ("webb_robot", "Placebo: Webb robots"),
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
        cs = " & ".join(f"{P(es['coef'][y])} ({_pf(100 * math.exp(es['coef'][y]) * es['se'][y])})" for y in ys)
        rows.append(f"{nm} & {cs} & {pval(es['pretest_p_boot'])} & {Pci(es['rm']['Mbar1']['lb'], es['rm']['Mbar1']['ub'])} \\\\")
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
        f"NAICS 518, CR1 & {f(h1['s1_qwi_related_518_cr']['beta'], 3, True)} & \\multicolumn{{2}}{{l}}{{not valid for inference (one treated cluster)}} \\\\",
        f"Computer and information research scientists, CR1 & {f(h2['s1_acs_comp_research_15_1221_cr']['beta'], 3, True)} & \\multicolumn{{2}}{{l}}{{not valid for inference (one treated cluster)}} \\\\",
        f"Data scientists (mixed cell), CR1 & {f(h2['s1_acs_data_scientists_mixed_15_2051_cr']['beta'], 3, True)} & \\multicolumn{{2}}{{l}}{{not valid for inference (one treated cluster)}} \\\\",
    ]
    write("supp_s1.tex", "\n".join(rows) + "\n")
    popsci_inputs(d)
    print(f"wrote {len(M)} macros and tables to {OUT}")


def v9_tables(d: dict, M: dict, xd: Path) -> None:
    """Macros and tables of the v8 check C2 (CPS) and the post-freeze checks V9-C1 to V9-C8
    (docs/decisions.md 2026-11-16, specified before running). Stored outputs only."""
    import csv
    import json
    v9 = HERE.parent / "analysis" / "exploratory_v9"
    pc = lambda x: f"{100 * x:.1f}"
    # ---- CPS (S3) table: frozen, v8 C2 variants, V9-C3 inverse-link entries, yearly ES means
    c2 = xd / "c2_cps.json"
    if c2.exists():
        C2 = json.loads(c2.read_text())
        M.update(CpsExcl=f(C2["employment_exclude_2025Q4"]["beta"], 4), CpsObs=f(C2["employment_observed_months"]["beta"], 4), CpsFrozen=f(C2["employment_frozen_div3"]["beta"], 4))
        rows = [("Employment, frozen (every quarter $\\div$ 3)", C2["employment_frozen_div3"]),
                ("\\quad excluding 2025Q4", C2["employment_exclude_2025Q4"]),
                ("\\quad each quarter $\\div$ its collected months", C2["employment_observed_months"]),
                ("Entries, frozen", C2["entries_frozen"]), ("\\quad excluding 2025Q4", C2["entries_exclude_2025Q4"])]
        lk = v9 / "c3_linkage.json"
        if lk.exists():
            rows.append(("\\quad weighted by the inverse link rate", json.loads(lk.read_text())["entries_inverse_linkage"]))
        lines = [f"{n} & {P(r['beta'])} & {Pci(r['lo95'], r['hi95'])} \\\\" for n, r in rows]
        es = d["s3"]["employment"]["event_study"]
        yr: dict = {}
        for k, v in es.items():
            t = int(k[3:])
            yr.setdefault(t // 4, []).append(v["beta"])
        lines.append("\\midrule")
        lines.append("Yearly mean of the quarterly coefficients & & \\\\")
        lines += [f"\\quad {y} & {P(sum(v) / len(v))} & ({len(v)} quarters) \\\\" for y, v in sorted(yr.items())]
        write("supp_cps.tex", "\n".join(lines) + "\n")
    if not v9.exists():
        return
    mgf = v9 / "c9_major_clusters.json"
    if mgf.exists():
        MG = json.loads(mgf.read_text())["major_group"]
        R_ = MG["record"]
        M.update(MgRecNinetyFive=ci(R_["lo95"], R_["hi95"], 4), MgRecP=pval(R_["p"]),
                 MgPctNinetyFive=f"{100*(math.exp(R_['lo95'])-1):.1f} to {100*(math.exp(R_['hi95'])-1):.3f}".replace("-", "$-$"),
                 MgCrSe=f(MG["se"], 4), MgCrNinetyFive=ci(MG["lo95"], MG["hi95"]))
    # ---- V9-C3 linkage
    lk = v9 / "c3_linkage.csv"
    if lk.exists():
        L_ = list(csv.DictReader(open(lk)))
        g = {(r["band"], int(r["quintile"]), r["period"]): float(r["rate_w"]) for r in L_}
        n = {(r["band"], int(r["quintile"]), r["period"]): int(r["n"]) for r in L_}
        allr = lambda b: (g[(b, -1, "pre")] * n[(b, -1, "pre")] + g[(b, -1, "post")] * n[(b, -1, "post")]) / (n[(b, -1, "pre")] + n[(b, -1, "post")])
        M.update(VlinkJ=pc(allr("22-25")), VlinkS=pc(allr("35-53")),
                 VlinkEnt=f(json.loads((v9 / "c3_linkage.json").read_text())["entries_inverse_linkage"]["beta"], 4),
                 VlinkJPre=pc(g[("22-25", -1, "pre")]), VlinkJPost=pc(g[("22-25", -1, "post")]),
                 VlinkSPre=pc(g[("35-53", -1, "pre")]), VlinkSPost=pc(g[("35-53", -1, "post")]))
        qn = {0: "no occupation", -1: "all"}
        lines = []
        for q in (1, 2, 3, 4, 5, 0, -1):
            lines.append(f"{qn.get(q, 'Q' + str(q))} & " + " & ".join(pc(g[(b, q, p)]) for b in ("22-25", "35-53") for p in ("pre", "post")) + " \\\\")
        write("supp_v9_link.tex", "\n".join(lines) + "\n")
    # ---- V9-C4 crosswalk and coverage
    cw = v9 / "c4_crosswalk.json"
    if cw.exists():
        X = json.loads(cw.read_text())
        mg, st = X["minor_groups"], X["stable"]
        M.update(VcMerged=str(X["stable"]["n_merged"]), VcStable=str(X["stable"]["n_stable"]),
                 VcMergedPreJ=pc(X["merged_share"]["22-25_pre"]), VcMergedPreS=pc(X["merged_share"]["35-54_pre"]),
                 VcMergedPostJ=pc(X["merged_share"]["22-25_post"]), VcMergedPostS=pc(X["merged_share"]["35-54_post"]),
                 VcMinorN=str(mg["n_groups"]), VcMinor=f(mg["beta"]), VcMinorRec=ci(mg["record"]["lo95"], mg["record"]["hi95"]),
                 VcMinorP=pval(mg["record"]["p"]), VcMinorCr=ci(mg["lo95"], mg["hi95"]),
                 VcStab=f(st["beta"]), VcStabRec=ci(st["record"]["lo95"], st["record"]["hi95"]), VcStabP=pval(st["record"]["p"]),
                 VcStabCr=ci(st["lo95"], st["hi95"]),
                 VcDlStable=f"{100 * X['dlog_2017_2018_stable']['share_abs_gt_0.5']:.1f}",
                 VcDlMerged=f"{100 * X['dlog_2017_2018_merged']['share_abs_gt_0.5']:.1f}",
                 VcDlStableIqr=f"{X['dlog_2017_2018_stable']['quantiles'][1]:+.3f} to {X['dlog_2017_2018_stable']['quantiles'][3]:+.3f}".replace("-", "$-$"),
                 VcDlMergedIqr=f"{X['dlog_2017_2018_merged']['quantiles'][1]:+.3f} to {X['dlog_2017_2018_merged']['quantiles'][3]:+.3f}".replace("-", "$-$"))
        cells = [r for r in csv.DictReader(open(v9 / "c4_crosswalk_cells.csv")) if r["stable"] == "False"]
        cells.sort(key=lambda r: -float(r["35-54_pre"] or 0) - float(r["22-25_pre"] or 0))
        lines = [f"{int(r['occ2010'])} & {r['n2010']}/{r['n2012']}/{r['n2018']} & {f(float(r['e']), 2)} & "
                 f"{100 * float(r['22-25_pre'] or 0):.2f} & {100 * float(r['22-25_post'] or 0):.2f} & "
                 f"{100 * float(r['35-54_pre'] or 0):.2f} & {100 * float(r['35-54_post'] or 0):.2f} \\\\" for r in cells[:20]]
        rest = cells[20:]
        sm = lambda k: sum(100 * float(r[k] or 0) for r in rest)
        lines.append(f"Other {len(rest)} merged cells & & & {sm('22-25_pre'):.2f} & {sm('22-25_post'):.2f} & {sm('35-54_pre'):.2f} & {sm('35-54_post'):.2f} \\\\")
        write("supp_v9_xwalk.tex", "\n".join(lines) + "\n")
    cv = v9 / "c4_coverage.json"
    if cv.exists():
        V = json.loads(cv.read_text())
        q = V["cov_any_quantiles_empweighted"]
        M.update(VcovHire=pc(V["hires_share_no_staffing"]), VcovHireJ=pc(V["hires_share_no_staffing_junior"]),
                 VcovNine=f(V["drop_below_0.9"]["beta"], 4, True), VcovNineNinetyFive=ci(V["drop_below_0.9"]["lo95"], V["drop_below_0.9"]["hi95"]),
                 VcovNineN=str(V["drop_below_0.9"]["n_units"]), VcovEight=f(V["drop_below_0.8"]["beta"], 4, True),
                 VcovEightNinetyFive=ci(V["drop_below_0.8"]["lo95"], V["drop_below_0.8"]["hi95"]),
                 VcovEightN=str(V["drop_below_0.8"]["n_units"]), VcovAll=f(V["all_units"]["beta"], 4, True),
                 VcovBelowNine=str(V["units_below_0.9"]), VcovBelowEight=str(V["units_below_0.8"]),
                 VcovPFive=pc(q[0]), VcovPTen=pc(q[1]), VcovMed=pc(q[3]), VcovFallback=pc(V["fallback_share_empweighted"]))
    # ---- V9-C5 decomposition inference
    c5 = v9 / "c5_decomp_inference.json"
    if c5.exists():
        Q = json.loads(c5.read_text())
        s, o, mg = Q["sdr_se"], Q["occ_bootstrap_sd"], Q["major_bootstrap"]
        M.update(VcSdrJ=f(s["bJ"], 4), VcSdrM=f(s["bS"], 4), VcSdrR=f(s["brel"], 4), VcSdrMaj=f(s["maj"], 4),
                 VcSdrShare=f(s["share"], 2),
                 VcOccJ=f(o["bJ"], 4), VcOccM=f(o["bS"], 4), VcOccR=f(o["brel"], 4), VcOccMaj=f(o["maj"], 4),
                 VcMgJ=f(mg["sd"]["bJ"], 4), VcMgM=f(mg["sd"]["bS"], 4), VcMgR=f(mg["sd"]["brel"], 4), VcMgMaj=f(mg["sd"]["maj"], 4),
                 VcMgMajNinetyFive=ci(*mg["maj_95"]), VcMgMajNinety=ci(*mg["maj_90"]), VcMgFrac=pc(mg["frac_maj_pos"]),
                 VcMgShareNinetyFive=f"{mg['share_95'][0]:.2f} to {mg['share_95'][1]:.2f}".replace("-", "$-$"),
                 VcMgJNinetyFive=ci(*mg["junior_95"]), VcMgMNinetyFive=ci(*mg["midcareer_contrib_95"]),
                 VcMgRNinetyFive=ci(*mg["relative_95"]))
    # ---- V9-C6 bands
    c6 = v9 / "c6_bands.json"
    if c6.exists():
        B6 = json.loads(c6.read_text())
        a, b = B6["a"], B6["b"]
        sub = b["junior_vs_subband"]
        M.update(VsJ=f(a["slopes"]["22-25"]["beta"]), VsR=f(a["slopes"]["26-34"]["beta"]), VsO=f(a["slopes"]["55-64"]["beta"]),
                 VsJR=f(a["contrasts"]["22-25 minus 26-34"]["estimate"]),
                 VsJRNinetyFive=ci(a["contrasts"]["22-25 minus 26-34"]["lo95"], a["contrasts"]["22-25 minus 26-34"]["hi95"]),
                 VsJO=f(a["contrasts"]["22-25 minus 55-64"]["estimate"]),
                 VsJONinetyFive=ci(a["contrasts"]["22-25 minus 55-64"]["lo95"], a["contrasts"]["22-25 minus 55-64"]["hi95"]),
                 VsRO=f(a["contrasts"]["26-34 minus 55-64"]["estimate"]),
                 VsRONinetyFive=ci(a["contrasts"]["26-34 minus 55-64"]["lo95"], a["contrasts"]["26-34 minus 55-64"]["hi95"]),
                 VsEqP=pval(a["wald_all_equal"]["p"]), VsZeroP=pval(a["wald_all_zero"]["p"]),
                 VsSubLo=f(min(v["estimate"] for v in sub.values())), VsSubHi=f(max(v["estimate"] for v in sub.values())),
                 VsSubLoPc=P(min(v["estimate"] for v in sub.values())), VsSubHiPc=P(max(v["estimate"] for v in sub.values())),
                 VsSubP=pval(b["wald_subbands_equal"]["p"]))
        dd = lambda s: s.replace("-", "--")
        lines = [f"{dd(k)} against 35--54 & {P(v['beta'])} & {Pci(v['beta'] - 1.96 * v['se'], v['beta'] + 1.96 * v['se'])} \\\\" for k, v in a["slopes"].items()]
        lines.append("\\midrule")
        lines += [f"{dd(k)} & {P(v['estimate'])} & {Pci(v['lo95'], v['hi95'])} \\\\" for k, v in a["contrasts"].items()]
        lines.append(f"Wald: all three slopes equal & \\multicolumn{{2}}{{l}}{{$F({a['wald_all_equal']['df1']},{a['wald_all_equal']['df2']})={a['wald_all_equal']['F']:.2f}$, $p={pval(a['wald_all_equal']['p'])}$}} \\\\")
        lines.append("\\midrule")
        lines += [f"22--25 against {dd(k)} & {P(v['estimate'])} & {Pci(v['lo95'], v['hi95'])} \\\\" for k, v in sub.items()]
        w = b["wald_subbands_equal"]
        lines.append(f"Wald: four sub-band slopes equal & \\multicolumn{{2}}{{l}}{{$F({w['df1']},{w['df2']})={w['F']:.2f}$, $p={pval(w['p'])}$}} \\\\")
        write("supp_v9_bands.tex", "\n".join(lines) + "\n")
    # ---- V9-C7 selection gradient (+ the v8 C4 pooled shares)
    c7 = v9 / "c7_selection_gradient.json"
    if c7.exists():
        S7 = json.loads(c7.read_text())
        M.update(VpSel=f(S7["ftfy"]["beta"], 4), VpSelNinetyFive=ci(S7["ftfy"]["lo95"], S7["ftfy"]["hi95"], 4),
                 VpSelHours=f(S7["r_hours"]["beta"], 4), VpSelYear=f(S7["r_fullyear"]["beta"], 4),
                 VpSelEnr=f(S7["r_notenrolled"]["beta"], 4), VpSelCow=f(S7["r_cow"]["beta"], 4))
        c4 = {(r["band"], int(r["quintile"]), r["window"]): r for r in csv.DictReader(open(xd / "c4_restrictions.csv"))}
        names = [("r_hours", "35 or more usual hours"), ("r_fullyear", "full year"), ("r_cow", "wage and salary class"),
                 ("r_earn", "earnings above zero"), ("r_notenrolled", "not enrolled"), ("ftfy", "all restrictions (pay sample)")]
        lines = []
        for k, nm in names:
            sh = [float(c4[(b_, 0, w_)][k]) for b_ in ("22-25", "35-54") for w_ in ("2015-2019", "2023-2024")]
            g7 = S7[k]
            lines.append(f"{nm} & " + " & ".join(f"{x:.3f}" for x in sh) + f" & {f(g7['beta'], 4)} & {ci(g7['lo95'], g7['hi95'], 4)} \\\\")
        write("supp_v9_sel.tex", "\n".join(lines) + "\n")
    # ---- V9-C8 quarterly hiring
    c8 = v9 / "c8_quarterly_es.json"
    if c8.exists():
        E8 = json.loads(c8.read_text())["event_study"]
        for q, l in zip(("2022Q1", "2022Q2", "2022Q3", "2022Q4"), "ABCD"):
            M["Vq" + l] = f(E8[q]["beta"])
    # ---- V9-C2 simulations
    sm = v9 / "c2_sims_summary.json"
    if sm.exists():
        C = json.loads(sm.read_text())["cells"]
        lab = {"emp_fresh_null": "Employment, fresh seed, $\\beta=0$", "emp_fresh_plus": "Employment, fresh seed, $\\beta=+\\Delta$",
               "emp_ar06_null": "\\quad AR(1) $\\rho=0.6$ within occupation", "emp_major_null": "\\quad major-group shock (sd 0.04)",
               "emp_sparse_null": "\\quad sparse cells (a quarter of the sample)",
               "emp_trend01_null": "\\quad pre-trend 0.1$\\Delta$ per year", "emp_trend02_null": "\\quad pre-trend 0.2$\\Delta$ per year",
               "pay_fresh_null": "Pay, fresh seed, $\\beta=0$", "pay_fresh_plus": "Pay, fresh seed, $\\beta=+\\Delta$",
               "pay_ar06_null": "\\quad AR(1) $\\rho=0.6$ wage shock", "hire_fresh_null_phi3": "Hiring, fresh seed, $\\beta=0$, $\\varphi=3$"}
        mc = lambda x, iv: f"{x:.3f} [{iv[0]:.3f}, {iv[1]:.3f}]"
        calib = ("emp_fresh_null", "emp_fresh_plus", "pay_fresh_null", "pay_fresh_plus", "hire_fresh_null_phi3")
        lines, slines = [], []
        for k, nm in lab.items():
            if k not in C:
                continue
            c = C[k]
            cr1 = f"{c['cr1_cover90']:.3f}" if "cr1_cover90" in c else "--"
            nm = nm.replace("\\quad ", "")
            if k in calib:
                lines.append(f"{nm} & {c['R']} & {mc(c['reject5'], c['reject5_mc95'])} & {c['cover95_beta']:.3f} & "
                             f"{mc(c['cover90_beta'], c['cover90_beta_mc95'])} & {cr1} & {f(c['bias'], 4)} \\\\")
            else:
                part = "Pay" if k.startswith("pay") else "Employment"
                shifted = f"{c['cover95_trend_shifted']:.3f}" if "cover95_trend_shifted" in c else "--"
                pt = f"{c['pretest_reject5']:.3f}" if "pretest_reject5" in c else "--"
                slines.append(f"{part}: {nm} & {c['R']} & {mc(c['reject5'], c['reject5_mc95'])} & {c['cover95_beta']:.3f} & {shifted} & "
                              f"{cr1} & {f(c['bias'], 4)} & {pt} \\\\")
        write("supp_v9_sims.tex", "\n".join(lines) + "\n")
        write("supp_v9_stress.tex", "\n".join(slines) + "\n")
        g = lambda k, m: C[k][m] if k in C else float("nan")
        for k, nm in (("emp_fresh_null", "SimEN"), ("emp_fresh_plus", "SimEP"), ("pay_fresh_null", "SimPN"),
                      ("pay_fresh_plus", "SimPP"), ("hire_fresh_null_phi3", "SimHN"), ("emp_ar06_null", "SimEAr"),
                      ("emp_major_null", "SimEMg"), ("emp_sparse_null", "SimESp"), ("emp_trend01_null", "SimETa"),
                      ("emp_trend02_null", "SimETb"), ("pay_ar06_null", "SimPAr")):
            if k not in C:
                continue
            c = C[k]
            M[nm + "Size"] = f"{c['reject5']:.3f}"
            M[nm + "SizePct"] = f"{100 * c['reject5']:.0f}"
            # v9.6.1: one-decimal percent forms for the author's prose (same stored values)
            M[nm + "SizePctOne"] = f"{100 * c['reject5']:.1f}"
            M[nm + "CovPctOne"] = f"{100 * c['cover95_beta']:.1f}"
            M[nm + "CovNF"] = f"{c['cover95_beta']:.3f}"
            M[nm + "CovN"] = f"{c['cover90_beta']:.3f}"
            M[nm + "CovNMc"] = f"[{c['cover90_beta_mc95'][0]:.3f}, {c['cover90_beta_mc95'][1]:.3f}]"
            M[nm + "CovNFMc"] = f"[{c['cover95_beta_mc95'][0]:.3f}, {c['cover95_beta_mc95'][1]:.3f}]"
            M[nm + "SizeMc"] = f"[{c['reject5_mc95'][0]:.3f}, {c['reject5_mc95'][1]:.3f}]"
            M[nm + "R"] = str(c["R"])
            M[nm + "Bias"] = f(c["bias"], 4)
            if "cr1_cover90" in c:
                M[nm + "CrCovN"] = f"{c['cr1_cover90']:.3f}"
                M[nm + "CrSize"] = f"{c['cr1_reject5']:.3f}"
            if "pretest_reject5" in c:
                M[nm + "Pre"] = f"{c['pretest_reject5']:.3f}"
                M[nm + "PrePct"] = f"{100 * c['pretest_reject5']:.0f}"
                M[nm + "CovShift"] = f"{c['cover95_trend_shifted']:.3f}"
            M[nm + "Mean"] = f(c["mean_beta"], 4)


def v92_tables(M: dict) -> None:
    """Macros and tables of the post-freeze checks V92-1 to V92-4 (docs/decisions.md 2026-11-17,
    specified before running). Stored outputs only."""
    import csv
    import json
    v = HERE.parent / "analysis" / "exploratory_v92"
    if not v.exists():
        return
    pc = lambda x: f"{100 * x:.1f}"
    pctx = lambda b, d=1: f(100 * (math.exp(b) - 1), d)
    h2r = load()["h2"]["record"]
    dec = lambda b: f"{100 * (1 - math.exp(b)):.1f}"     # a decline, as a positive percent
    M.update(HtwoPctPos=dec(h2r["beta"]), HtwoPctNinetyFivePos=f"{dec(h2r['hi95'])} to {dec(h2r['lo95'])}")
    k5 = v / "k5_quintile_separation.json"
    if k5.exists():
        M["QsepSd"] = f"{json.loads(k5.read_text())['top_minus_bottom_sd']:.2f}"
    k1 = v / "k1_major_stable.json"
    if k1.exists():
        K = json.loads(k1.read_text())
        R_ = K["record_B99999"]
        M.update(MgBP=f"{R_['p']:.3f}", MgBPmc=f"{R_['p_mcse']:.4f}", MgBB=f"{R_['B']:,}",
                 MgBPmcLo=f"{R_['p_mc95'][0]:.3f}", MgBPmcHi=f"{R_['p_mc95'][1]:.3f}",
                 MgBNinetyFive=ci(R_["lo95"], R_["hi95"], 4), MgBNinety=ci(R_["lo90"], R_["hi90"]),
                 MgBHiNF=f(R_["hi95"], 4), MgBFits=str(R_["n_fits"]),
                 MgBPctNinetyFive=f"{pctx(R_['lo95'])} to {pctx(R_['hi95'], 2)}",
                 MgBPctHiPc=pctx(R_["hi95"], 2),
                 MgBPctNinetyFivePos=f"{f(100 * (1 - math.exp(R_['hi95'])), 2)} to {dec(R_['lo95'])}",
                 MgOldPmc=f"{K['record_B999_v91']['p_mcse']:.4f}",
                 LogoLo=f(K["leave_one_major_out"]["range"][0]), LogoHi=f(K["leave_one_major_out"]["range"][1]),
                 LogoMaxNinetyFivePc=(lambda r: f"{pctx(r['lo95'])} to {pctx(r['hi95'], 2)}")(
                     K["leave_one_major_out"]["fits"][K["leave_one_major_out"]["argmax"]]),
                 LogoMaxPcPos=dec(K["leave_one_major_out"]["range"][1]),
                 LogoMinG=K["leave_one_major_out"]["argmin"], LogoMaxG=K["leave_one_major_out"]["argmax"])
        # tidy file for the inference figure
        mgf = HERE.parent / "analysis" / "exploratory_v9" / "c9_major_clusters.json"
        C9 = json.loads(mgf.read_text())
        rec = load()["h2"]["record"]
        rows = [("Occupations (475), CR1", C9["occupation_cr1"]), ("Occupations (475), test of record (frozen)", rec),
                ("Major groups (22), CR1", C9["major_group"]), (f"Major groups (22), test of record, B = {R_['B']:,}", R_)]
        fd = HERE.parent / "figures" / "data"
        fd.mkdir(parents=True, exist_ok=True)
        with open(fd / "inference.csv", "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["procedure", "estimate", "lower_0.9", "upper_0.9", "lower_0.95", "upper_0.95"])
            for nm, r in rows:
                w.writerow([nm, r["beta"], r["lo90"], r["hi90"], r["lo95"], r["hi95"]])
    k3 = v / "k3_composition.json"
    if k3.exists():
        K = json.loads(k3.read_text())
        io_, im = K["all_years_occ"]["inc_2024_minus_2023"], K["all_years_major"]["inc_2024_minus_2023"]
        M.update(IncTT=f(io_["estimate"]), IncTTNinetyFive=ci(io_["lo95"], io_["hi95"]), IncTTMgNinetyFive=ci(im["lo95"], im["hi95"]),
                 IncTTP=pval(io_["p"]), IncTTMgP=pval(im["p"]))
        # the same step in percent, 100(exp(x)-1) of the estimate and of each interval end (2026-11-22)
        M.update(IncTTPct=pct(io_["estimate"]), IncTTPctNinetyFive=f"[{pct(io_['lo95'])}, {pct(io_['hi95'])}]",
                 IncTTPctMgNinetyFive=f"[{pct(im['lo95'])}, {pct(im['hi95'])}]")
        um = [u["unmatched_share_w"] for u in K["unmatched_mass"]]
        ne = [u["mapped_no_exposure_share_w"] for u in K["unmatched_mass"]]
        M.update(UnmLo=f"{100 * min(um):.2f}", UnmHi=f"{100 * max(um):.2f}", NoExpLo=f"{100 * min(ne):.2f}", NoExpHi=f"{100 * max(ne):.2f}")
        lab = {"all": "All persons (frozen sample)", "native": "Natives only", "foreign_born": "Foreign-born only",
               "ba_plus": "Bachelor's degree or more", "less_than_ba": "Less than a bachelor's degree",
               "age_22": "Juniors aged 22 only", "age_23": "Juniors aged 23 only", "age_24": "Juniors aged 24 only",
               "age_25": "Juniors aged 25 only"}
        rows = list(K["subgroups"].items()) + [("standardized", K["standardized"])]
        lab["standardized"] = "Composition held at 2015--19 (age $\\times$ BA $\\times$ nativity)"
        lines = []
        for k, r in rows:
            pm, es, inc = r["pooled"], r["es"], r["inc_2024_minus_2023"]
            lines.append(f"{lab[k]} & {f(pm['beta'])} & {ci(pm['lo95'], pm['hi95'])} & {f(es['es_2023']['beta'])} & "
                         f"{f(es['es_2024']['beta'])} & {f(inc['estimate'])} & {ci(inc['lo95'], inc['hi95'])} \\\\")
            if k == "all":
                lines.append("\\addlinespace")
        write("supp_v92_comp.tex", "\n".join(lines) + "\n")
        g = K["subgroups"]
        nm = {"native": "Nat", "foreign_born": "For", "ba_plus": "Ba", "less_than_ba": "NoBa", "age_22": "Atwo",
              "age_23": "Athree", "age_24": "Afour", "age_25": "Afive", "all": "All"}
        for k, t in nm.items():
            M["Comp" + t] = f(g[k]["pooled"]["beta"])
            M["Comp" + t + "NinetyFive"] = ci(g[k]["pooled"]["lo95"], g[k]["pooled"]["hi95"])  # v9.5 subgroup prose
            M["Comp" + t + "Inc"] = f(g[k]["inc_2024_minus_2023"]["estimate"])
            M["Comp" + t + "IncNinetyFive"] = ci(g[k]["inc_2024_minus_2023"]["lo95"], g[k]["inc_2024_minus_2023"]["hi95"])
        st = K["standardized"]
        M.update(CompStd=f(st["pooled"]["beta"]), CompStdNinetyFive=ci(st["pooled"]["lo95"], st["pooled"]["hi95"]),
                 CompStdInc=f(st["inc_2024_minus_2023"]["estimate"]),
                 CompStdIncNinetyFive=ci(st["inc_2024_minus_2023"]["lo95"], st["inc_2024_minus_2023"]["hi95"]))
        # yearly path with both cluster levels, for the timing figure
        fd = HERE.parent / "figures" / "data"
        with open(fd / "timing_v92.csv", "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["clusters", "year", "estimate", "se", "reference", "lower_0.9", "upper_0.9", "lower_0.95", "upper_0.95"])
            for cl, key in (("occupations", "all_years_occ"), ("major groups", "all_years_major")):
                es = K[key]["es"]
                w.writerow([cl, 2019, 0, 0, True, 0, 0, 0, 0])
                for kk, r in es.items():
                    b_, se = r["beta"], r["se"]
                    w.writerow([cl, int(kk[3:]), b_, se, False, b_ - 1.6449 * se, b_ + 1.6449 * se, b_ - 1.96 * se, b_ + 1.96 * se])
    k4 = v / "k4_decomp_weights.json"
    if k4.exists():
        K = json.loads(k4.read_text())
        cm, jm, jo = K["common"]["major_bootstrap"], K["junior"]["major_bootstrap"], K["junior"]["occ_bootstrap"]
        jp = K["junior"]["point"]
        M.update(JwJ=f(jp["bJ"], 3, True), JwS=f(jp["bS"], 3, True), JwR=f(jp["brel"]), JwMaj=f(jp["maj"], 3, True),
                 JwOccJ=ci(*jo["junior_95"]), JwOccS=ci(*jo["midcareer_slope_95"]), JwOccR=ci(*jo["relative_95"]),
                 JwOccMaj=ci(*jo["maj_95"]), JwOccFrac=pc(jo["frac_maj_pos"]),
                 JwMgJ=ci(*jm["junior_95"]), JwMgS=ci(*jm["midcareer_slope_95"]), JwMgR=ci(*jm["relative_95"]),
                 JwMgMaj=ci(*jm["maj_95"]), JwMgFrac=pc(jm["frac_maj_pos"]),
                 CmMgNonneg=pc(cm["frac_rel_nonneg"]), CmMgNear=pc(cm["frac_rel_abs_lt_0.01"]),
                 CmMgS=ci(*cm["midcareer_slope_95"]), CmMgCorr=f(cm["corr_bJ_bS"], 2),
                 JwMgNonneg=pc(jm["frac_rel_nonneg"]), JwOccNonneg=pc(jo["frac_rel_nonneg"]),
                 CmOccCorr=f(K["common"]["occ_bootstrap_stored"]["corr_bJ_bS"], 2),
                 CmMgRepro="yes" if K["common_major_reproduces_v9_c5"] else "no")
        lines = []
        for nm_, r, pt in (("Common weights, occupation bootstrap", K["common"]["occ_bootstrap_stored"], K["common"]["point"]),
                           ("Common weights, major-group bootstrap", cm, K["common"]["point"]),
                           ("Junior weights, occupation bootstrap", jo, jp), ("Junior weights, major-group bootstrap", jm, jp)):
            lines.append(f"{nm_} & {f(pt['bJ'], 3, True)} {ci(*r['junior_95'])} & {f(pt['bS'], 3, True)} {ci(*r['midcareer_slope_95'])} & "
                         f"{f(pt['brel'])} {ci(*r['relative_95'])} & {f(pt['maj'], 3, True)} {ci(*r['maj_95'])} & {pc(r['frac_rel_nonneg'])} \\\\")
        write("supp_v92_decomp.tex", "\n".join(lines) + "\n")
        # tidy file for the decomposition figure: components under both bootstraps
        fd = HERE.parent / "figures" / "data"
        with open(fd / "decomp_v92.csv", "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["weights", "bootstrap", "component", "estimate", "lower_0.95", "upper_0.95", "lower_0.9", "upper_0.9"])
            for wn, pt, sets in (("common", K["common"]["point"], (("occupations", K["common"]["occ_bootstrap_stored"]), ("major groups", cm))),
                                 ("junior", jp, (("occupations", jo), ("major groups", jm)))):
                for bn, r in sets:
                    for comp, est_, k95, k90 in (("junior slope", pt["bJ"], "junior_95", "junior_90"),
                                                 ("mid-career contribution", -pt["bS"], "midcareer_contrib_95", None),
                                                 ("relative slope", pt["brel"], "relative_95", "relative_90"),
                                                 ("majority contrast", pt["maj"], "maj_95", "maj_90")):
                        lo95, hi95 = r[k95]
                        lo90, hi90 = r[k90] if k90 else (float("nan"), float("nan"))
                        w.writerow([wn, bn, comp, est_, lo95, hi95, lo90, hi90])
    bl = HERE.parent / "analysis" / "exploratory_v9" / "c3_backward_linkage.csv"
    if bl.exists():
        R3 = {(r["band"], int(r["quintile"]), r["period"]): float(r["rate_back_w"]) for r in csv.DictReader(open(bl))}
        bands = sorted({k[0] for k in R3})
        lines = [f"Q{q} & " + " & ".join(pc(R3[(b_, q, p_)]) for b_ in bands for p_ in ("pre", "post")) + " \\\\"
                 for q in sorted({k[1] for k in R3})]
        write("supp_v92_backlink.tex", "\n".join(lines) + "\n")
        M["BackLo"], M["BackHi"] = pc(min(R3.values())), pc(max(R3.values()))
    sm = v / "v92_sims_summary.json"
    if sm.exists():
        C = json.loads(sm.read_text())["cells"]
        mc = lambda x, iv: f"{x:.3f} [{iv[0]:.3f}, {iv[1]:.3f}]"
        lab = {"mg_shock_null": "Major-group shock (sd 0.04), $\\beta=0$", "mg_shock_minus": "Major-group shock (sd 0.04), $\\beta=-\\Delta$",
               "mg_noshock_null": "No shared shock, $\\beta=0$"}
        lines = []
        for k, nm_ in lab.items():
            if k not in C:
                continue
            c = C[k]
            lines.append(f"{nm_} & {c['R']} & {mc(c['reject5'], c['reject5_mc95'])} & {c['cover95']:.3f} & {c['cover90']:.3f} & "
                         f"{c['cr1_reject5']:.3f} & {c['cr1_cover95']:.3f} & {c['dec_rel_cover95']:.3f} & {c['dec_maj_cover95']:.3f} & "
                         f"{c['dec_bJ_cover95']:.3f} & {c['failed']} \\\\")
        write("supp_v92_sims.tex", "\n".join(lines) + "\n")
        for k, t in (("mg_shock_null", "MgSN"), ("mg_shock_minus", "MgSM"), ("mg_noshock_null", "MgNN"), ("occ_fresh_minus", "OcFM")):
            if k not in C:
                continue
            c = C[k]
            M.update({t + "Size": f"{c['reject5']:.3f}", t + "SizeMc": f"[{c['reject5_mc95'][0]:.3f}, {c['reject5_mc95'][1]:.3f}]",
                      t + "CovNF": f"{c['cover95']:.3f}", t + "CovNFMc": f"[{c['cover95_mc95'][0]:.3f}, {c['cover95_mc95'][1]:.3f}]",
                      t + "CovN": f"{c['cover90']:.3f}", t + "CrSize": f"{c['cr1_reject5']:.3f}", t + "CrCovNF": f"{c['cr1_cover95']:.3f}",
                      t + "CrCovN": f"{c['cr1_cover90']:.3f}", t + "R": str(c["R"]), t + "Fail": str(c["failed"]),
                      t + "Bias": f(c["bias"], 4), t + "Open": str(c["open_endpoints"]),
                      t + "SizePctOne": f"{100 * c['reject5']:.1f}", t + "CovPctOne": f"{100 * c['cover95']:.1f}"})
            if "dec_rel_cover95" in c:
                M.update({t + "DecRel": f"{c['dec_rel_cover95']:.3f}", t + "DecMaj": f"{c['dec_maj_cover95']:.3f}",
                          t + "DecJ": f"{c['dec_bJ_cover95']:.3f}", t + "DecS": f"{c['dec_bS_cover95']:.3f}",
                          t + "DecFail": str(c.get("dec_failed", 0))})
        if "occ_fresh_minus" in C:
            c = C["occ_fresh_minus"]
            lines = [f"Employment, fresh seed, $\\beta=-\\Delta$ (v9.2) & {c['R']} & {mc(c['reject5'], c['reject5_mc95'])} & {c['cover95']:.3f} & "
                     f"{mc(c['cover90'], c['cover90_mc95'])} & {c['cr1_cover90']:.3f} & {f(c['bias'], 4)} \\\\"]
            write("supp_v92_occminus.tex", "\n".join(lines) + "\n")


V94_PENDING = "[pending]"


def v94_tables(M: dict) -> None:
    """Macros and tables of the post-result checks V94-1 to V94-6 (docs/decisions.md 2026-11-18, logged
    before computing). Stored outputs only; a check not yet run prints as [pending]."""
    import csv
    import json
    v = HERE.parent / "analysis" / "exploratory_v94"
    T = {"11": "Management", "13": "Business and financial", "15": "Computer and mathematical",
         "17": "Architecture and engineering", "19": "Life, physical and social science", "21": "Community and social service",
         "23": "Legal", "25": "Education", "27": "Arts, design and media", "29": "Healthcare practitioners",
         "31": "Healthcare support", "33": "Protective service", "35": "Food preparation", "37": "Building and grounds",
         "39": "Personal care", "41": "Sales", "43": "Office and administrative support", "45": "Farming, fishing, forestry",
         "47": "Construction and extraction", "49": "Installation and repair", "51": "Production", "53": "Transportation"}
    k1 = HERE.parent / "analysis" / "exploratory_v92" / "k1_major_stable.json"
    if k1.exists():
        lo = json.loads(k1.read_text())["leave_one_major_out"]
        M.update(LogoMinTitle=T.get(lo["argmin"], lo["argmin"]).lower(), LogoMaxTitle=T.get(lo["argmax"], lo["argmax"]).lower())
        # v9.5: the largest leave-one-out estimate other than the most influential group's
        M["LogoSecondPc"] = P(max(v["beta"] for k, v in lo["fits"].items() if k != lo["argmax"]))
    names = ["InfTopThree", "InfGOne", "InfGTwo", "InfGThree", "InfKish", "InfKishOcc", "TmAbstract", "TmTiming",
             "TmA", "TmAMgNinetyFive", "TmAMgP", "TmAOccNinetyFive", "TmAOccP", "TmB", "TmBMgNinetyFive", "TmBMgP",
             "TmC", "TmCMgNinetyFive", "TmCMgP", "SupOcc", "SupMg", "CcCumV", "CcCumEmp", "CcMerged", "WnCorr", "WnB",
             "WnRecNinetyFive", "WnMgNinetyFive", "WnOccNinetyFive", "WnRecP", "WnMaxDiff", "WnPct", "WnSupp",
             "WnImpNineteen", "WnImpTwentyOne", "SdrSentence", "SdrLo", "SdrHi",
             "CpsCwB", "CpsCwOccNinetyFive", "CpsCwMgNinetyFive", "AcsCwB", "AcsCwOccNinetyFive", "AcsCwMgNinetyFive",
             "CpsCwSentence"]
    M["HirA"] = f(load()["h1_robustness"]["r1_hira"]["beta"], 3, True)
    for n in names:
        M.setdefault(n, V94_PENDING)
    for t in ("supp_v94_infl.tex", "supp_v94_timing.tex", "supp_v94_concord.tex", "supp_v94_cps.tex", "supp_v94_sdr.tex"):
        if not (OUT / t).exists() or (OUT / t).read_text().count("pending"):
            write(t, "\\multicolumn{2}{l}{[pending]} \\\\\n")
    if not v.exists():
        return
    m1 = v / "m1_influence.json"
    if m1.exists():
        R = json.loads(m1.read_text())
        g = R["groups"]
        M.update(InfTopOne=f"{100 * g[0]['score_sq_share']:.1f}", InfGOneTitle=T[g[0]["major"]].lower(), InfGOneTitleCap=T[g[0]["major"]].lower().capitalize(),
                 InfTopThree=f"{100 * R['top3_score_sq_share']:.0f}", InfKish=f"{R['kish_effective_groups']:.1f}",
                 InfKishOcc=f"{R['kish_effective_occupations']:.0f}",
                 InfGOne=T[g[0]["major"]].lower(), InfGTwo=T[g[1]["major"]].lower(), InfGThree=T[g[2]["major"]].lower())
        lines = [f"{T[r['major']]} & {r['n_occ']} & {f(r['score'], 0) if abs(r['score']) >= 1 else f(r['score'])} & "
                 f"{100 * r['score_sq_share']:.1f} & {f(r['beta_without'])} \\\\" for r in g[:8]]
        write("supp_v94_infl.tex", "\n".join(lines) + "\n")
    m2 = v / "m2_timing_major.json"
    if m2.exists():
        R = json.loads(m2.read_text())
        lines = []
        for key, nm, lab in (("a_2024_minus_2023", "TmA", "2024 minus 2023"),
                             ("b_mean2324_minus_2022", "TmB", "Mean of 2023--24 minus 2022"),
                             ("c_2024_minus_2022", "TmC", "2024 minus 2022")):
            r = R[key]
            rm = r["record_major"]
            M[nm] = f(rm["beta"]); M[nm + "MgNinetyFive"] = ci(rm["lo95"], rm["hi95"]); M[nm + "MgP"] = pval(rm["p"])
            if "record_occ" in r:
                ro = r["record_occ"]
                M[nm + "OccNinetyFive"] = ci(ro["lo95"], ro["hi95"]); M[nm + "OccP"] = pval(ro["p"])
            occ = r.get("record_occ")
            if occ is None and key[0] in "bc":
                # the occupation test of record for the two 2022-based contrasts is the v8 check C3
                # (exploratory_v6/c3_timing_record.json, the same fits), read at full precision (v9.5)
                c3 = json.loads((HERE.parent / "analysis" / "exploratory_v6" / "c3_timing_record.json").read_text())
                occ = c3["c3_avg" if key[0] == "b" else "c3_2024"]["record"]
                assert abs(occ["beta"] - rm["beta"]) < 1e-12, "C3 and V94-2 fits differ"
            lines.append(f"{lab} & {P(rm['beta'])} & {Pci(r['cr1_occ']['lo95'], r['cr1_occ']['hi95'])} & "
                         f"{Pci(occ['lo95'], occ['hi95']) + ' (' + pval(occ['p']) + ')'} & "
                         f"{Pci(r['cr1_major']['lo95'], r['cr1_major']['hi95'])} & {Pci(rm['lo95'], rm['hi95'])} ({pval(rm['p'])}) \\\\")
        write("supp_v94_timing.tex", "\n".join(lines) + "\n")
        st = R["supt"]
        M.update(SupOcc=f"{st['occ']['crit95']:.2f}", SupMg=f"{st['mg']['crit95']:.2f}")
        # interpretation (docs/decisions.md 2026-11-22): stored outputs only, percent per sd, no verdicts
        pc = lambda r: f"{pct(r['beta'])}\\%"
        pci = lambda r: f"[{pct(r['lo95'])}\\%, {pct(r['hi95'])}\\%]"
        ra, rb, rc = (R[k]["record_major"] for k in ("a_2024_minus_2023", "b_mean2324_minus_2022", "c_2024_minus_2022"))
        bands = {k: st[k]["band"] for k in ("occ", "mg")}
        pre_in = all(b[f"es_{y}"]["lo"] < 0 < b[f"es_{y}"]["hi"] for b in bands.values() for y in (2015, 2016, 2017, 2018))
        post_out = all(b[f"es_{y}"]["hi"] < 0 for b in bands.values() for y in (2021, 2022, 2023, 2024))
        assert pre_in and post_out, "sup-t wording no longer matches the stored bands"
        assert all(r["hi95"] < 0 for r in (ra, rb, rc)), "timing wording no longer matches the stored intervals"
        drop = lambda b: f(-100 * (math.exp(b) - 1), 1)
        # v9.5 (v9.4 critique): the 2022-to-2024 increment in its own sentence; no "a little more than half"
        M["TmAbstract"] = (f"Measured directly, the ratio fell by a further {drop(rc['beta'])}\\% per standard deviation from "
                           f"2022 to 2024 (95\\% {drop(rc['hi95'])}\\% to {drop(rc['lo95'])}\\% with shocks shared within "
                           f"major groups), and even this later step may carry an older drift.")
        M["TmCPos"] = drop(rc["beta"]); M["TmCMgPosLo"] = drop(rc["hi95"]); M["TmCMgPosHi"] = drop(rc["lo95"])
        M["TmAPos"] = drop(ra["beta"]); M["TmAMgPosLo"] = drop(ra["hi95"]); M["TmAMgPosHi"] = drop(ra["lo95"])
        M["TmBPos"] = drop(rb["beta"]); M["TmBMgPosLo"] = drop(rb["hi95"]); M["TmBMgPosHi"] = drop(rb["lo95"])  # v9.6.1
        M["TmTiming"] = (f"Under the major-group test of record the three contrasts are {pc(ra)} per sd for 2024 minus 2023 "
                         f"(95\\% {pci(ra)}), {pc(rb)} for the 2023--24 mean minus 2022 ({pci(rb)}) and {pc(rc)} for 2024 "
                         f"minus 2022 ({pci(rc)}), so the post-2022 decline does not rest on treating occupations as "
                         f"independent. A simultaneous 95\\% band for the yearly path (critical value \\SupMg{{}} by major "
                         f"group, \\SupOcc{{}} by occupation) covers zero in every year 2015--2018 but not in 2021 or 2022: "
                         f"the gap was already open before 2023, so the 2024 level overstates what the later years added, "
                         f"and these contrasts cannot say how much of the later step continues an earlier drift.")
    m3 = v / "m3_concordance.json"
    if m3.exists():
        R = json.loads(m3.read_text())
        M.update(CcCumV=f"{100 * R['cum_v_share']:.0f}", CcCumEmp=f"{100 * R['cum_emp_share']:.0f}", CcMerged=str(R["n_top_merged"]))
        rd = v / "m3_reading.csv"
        # m3_reading.csv (agent reading, 2026-11-22) enters the table only after the author has checked it;
        # the author checked and accepted it as is on 2026-11-22 (docs/decisions.md).
        M3_AUTHOR_CHECKED = True
        reading = {int(r["occ2010"]): r for r in csv.DictReader(open(rd))} if (M3_AUTHOR_CHECKED and rd.exists()) else {}
        if reading:
            top = {r["occ2010"]: r for r in R["top20"]}
            assert set(reading) == set(top), "m3_reading.csv does not cover the 20 cells"
            n = {lab: sum(r["reading"] == lab for r in reading.values()) for lab in ("same concept", "renamed", "split/merged", "unclear")}
            assert sum(n.values()) == len(reading), "unknown reading label"
            nm = lambda lab: ", ".join(esc(r["short"]).lower() for o, r in reading.items() if r["reading"] == lab)
            vs = lambda lab: 100 * sum(top[o]["v_share"] for o, r in reading.items() if r["reading"] == lab)
            w = {0: "none", 1: "one", 2: "two", 3: "three", 4: "four", 5: "five"}
            M["CcReading"] = (
                f"Read this way, {n['same concept']} of the {len(reading)} cells keep the same concept, "
                f"{w.get(n['renamed'], n['renamed'])} {'is' if n['renamed'] == 1 else 'are'} renamed, "
                f"{w.get(n['split/merged'], n['split/merged'])} are split or merged ({nm('split/merged')}; "
                f"{vs('split/merged'):.1f}\\% of the identifying variation) and {w.get(n['unclear'], n['unclear'])} are unclear, "
                f"the residual ``other'' groups ({nm('unclear')}; {vs('unclear'):.1f}\\%). Within the audited cells, the occupations "
                f"mostly mean the same thing before and after the 2018 recoding, and the splits are of codes whose new parts "
                f"together match the old title, which the crosswalk reassembles. Two limits bound this. The audit covers "
                f"{100 * R['cum_v_share']:.0f}\\% of the identifying variation, so the other "
                f"{100 - round(100 * R['cum_v_share'])}\\% was not audited; and the ranking uses "
                f"base-employment-weighted exposure dispersion as a proxy for influence in the fitted PPML, not the PPML "
                f"influence itself. Within the audited cells, a coding artifact would have to sit in the few cells read as "
                f"unclear or in content changes that titles cannot show.")
            # v9.6.1: the author's prose for the same reading (counts and shares from the stored audit)
            W = {0: "none", 1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight",
                 9: "nine", 10: "ten", 11: "eleven", 12: "twelve", 13: "thirteen", 14: "fourteen", 15: "fifteen",
                 16: "sixteen", 17: "seventeen", 18: "eighteen", 19: "nineteen", 20: "twenty"}
            def andlist(lab):
                xs = [esc(r["short"]).lower() for o, r in reading.items() if r["reading"] == lab]
                return xs[0] if len(xs) == 1 else (" and ".join(xs) if len(xs) == 2 else ", ".join(xs[:-1]) + ", and " + xs[-1])
            M["CcReadingRev"] = (
                f"{W[n['same concept']].capitalize()} cells retain the same concept and {W[n['renamed']]} "
                f"{'is a simple renaming' if n['renamed'] == 1 else 'are simple renamings'}. "
                f"{W[n['split/merged']].capitalize()} split or merged ({andlist('split/merged')}, "
                f"{vs('split/merged'):.1f}\\% of identifying variation). In those cells the new titles together match the old "
                f"one. {W[n['unclear']].capitalize()} residual categories remain unclear ({andlist('unclear')}, "
                f"{vs('unclear'):.1f}\\%).")
            M["CcRestV"] = f"{100 - round(100 * R['cum_v_share'])}"
        lines = []
        for r in R["top20"]:
            rr = reading.get(r["occ2010"], {})
            lines.append(f"{r['occ2010']} {esc(rr.get('short', ''))} & {esc(r['codes_2012'])} & {esc(r['codes_2018'])} & {f(r['e'], 2)} & "
                         f"{100 * r['emp_share']:.1f} & {100 * r['v_share']:.1f} & {f(r['dlog_2017_2018'], 2)} & {esc(rr.get('reading', '[pending]'))} \\\\")
        write("supp_v94_concord.tex", "\n".join(lines) + "\n")
    m4 = v / "m4_weights2019.json"
    if m4.exists():
        R = json.loads(m4.read_text())
        M.update(WnCorr=f"{R['corr_2019_2021']:.3f}", WnB=f(R["cr1_occ"]["beta"]), WnMaxDiff=f(R["max_abs_diff"], 2),
                 WnOccNinetyFive=ci(R["cr1_occ"]["lo95"], R["cr1_occ"]["hi95"]),
                 WnMgNinetyFive=ci(R["cr1_major"]["lo95"], R["cr1_major"]["hi95"]),
                 WnRecNinetyFive=ci(R["record_occ"]["lo95"], R["record_occ"]["hi95"]), WnRecP=pval(R["record_occ"]["p"]),
                 WnPct=pct(R["cr1_occ"]["beta"]), WnSupp=str(R["n_soc_suppressed_all_ownerships_2019"]),
                 WnImpNineteen=str(R["n_cells_weights_fully_imputed_2019"]),
                 WnImpTwentyOne=str(R["n_cells_weights_fully_imputed_2021"]))
    m5 = v / "m5_levels_sdr.json"
    if m5.exists():
        R = json.loads(m5.read_text())["rows"]
        se = [r["sdr_se"] for r in R if r["band"] != "difference"]
        hw = [1.96 * r["sdr_se"] for r in R if r["band"] != "difference"]
        M.update(SdrLo=f"{min(se):.1f}", SdrHi=f"{max(se):.1f}",
                 SdrSentence=f"survey-sampling 95\\% intervals at most $\\pm${max(hw):.1f} points, \\supp{{sec:v94}}")
        lines = []
        for q in range(1, 6):
            rr = {r["band"]: r for r in R if r["quintile"] == q}
            lines.append(f"Q{q} & " + " & ".join(f"{rr[b]['index'] - (0 if b == 'difference' else 100):+.1f} [{rr[b]['lo95'] - (0 if b == 'difference' else 100):+.1f}, {rr[b]['hi95'] - (0 if b == 'difference' else 100):+.1f}]".replace("-", "$-$")
                                         for b in ("juniors 22-25", "mid-career 35-54", "difference")) + " \\\\")
        write("supp_v94_sdr.tex", "\n".join(lines) + "\n")
        # v9.6: the counts sentence ("young employment grew in the four higher-exposure fifths; mid-career employment
        # grew faster in three of those four") is checked here against the same rows
        g = {(r["band"], r["quintile"]): r["index"] - 100 for r in R if r["band"] != "difference"}
        J_ = {q: g[("juniors 22-25", q)] for q in range(1, 6)}
        S_ = {q: g[("mid-career 35-54", q)] for q in range(1, 6)}
        assert all(J_[q] > 0 for q in range(2, 6)) and J_[1] < 0, "young growth pattern changed"
        assert [q for q in range(2, 6) if S_[q] > J_[q]] == [3, 4, 5], "'three of those four' no longer holds"
        sg = lambda x: f"{x:+.1f}".replace("-", "$-$").replace("+", "$+$")
        M.update(LvJlo=f"{min(J_[q] for q in range(2, 6)):.1f}", LvJhi=f"{max(J_[q] for q in range(2, 6)):.1f}",
                 LvJonePos=f"{-J_[1]:.1f}", LvJtwo=f"{J_[2]:.1f}", LvStwo=sg(S_[2]),
                 LvSthree=sg(S_[3]), LvSfour=sg(S_[4]), LvSfive=sg(S_[5]), LvJfivePlain=f"{J_[5]:.1f}", LvSfivePlain=f"{S_[5]:.1f}",
                 LvSthreePlain=f"{S_[3]:.1f}", LvSfourPlain=f"{S_[4]:.1f}")  # v9.6.1 plain forms
        fd = HERE.parent / "figures" / "data"
        fd.mkdir(parents=True, exist_ok=True)
        with open(fd / "levels_sdr.csv", "w", newline="") as fh:
            w = csv.writer(fh); w.writerow(["band", "quintile", "index", "lower_0.95", "upper_0.95"])
            for r in R:
                if r["band"] != "difference":
                    w.writerow([r["band"], r["quintile"], r["index"], r["lo95"], r["hi95"]])
    m6 = v / "m6_acs_cps.json"
    if m6.exists():
        R = json.loads(m6.read_text())
        c, a = R["cps_2023_24"], R["acs_2023_24"]
        M.update(CpsCwB=f(c["occ"]["beta"]), CpsCwOccNinetyFive=ci(c["occ"]["lo95"], c["occ"]["hi95"]),
                 CpsCwMgNinetyFive=ci(c["mg"]["lo95"], c["mg"]["hi95"]), AcsCwB=f(a["occ"]["beta"]),
                 AcsCwOccNinetyFive=ci(a["occ"]["lo95"], a["occ"]["hi95"]), AcsCwMgNinetyFive=ci(a["mg"]["lo95"], a["mg"]["hi95"]),
                 CpsCwPc=P(c["occ"]["beta"]), CpsCwPcMgNinetyFive=Pci(c["mg"]["lo95"], c["mg"]["hi95"]))
        lines = [f"ACS, 2023--24 (frozen pooled form) & {P(a['occ']['beta'])} & {Pci(a['occ']['lo95'], a['occ']['hi95'])} & {Pci(a['mg']['lo95'], a['mg']['hi95'])} \\\\",
                 f"CPS, 2023Q1--2024Q4 & {P(c['occ']['beta'])} & {Pci(c['occ']['lo95'], c['occ']['hi95'])} & {Pci(c['mg']['lo95'], c['mg']['hi95'])} \\\\"]
        full = load()["s3"]["employment"]["pooled"]["beta"]
        gap_full, gap_cw = full - a["occ"]["beta"], c["occ"]["beta"] - a["occ"]["beta"]
        assert gap_full < gap_cw < 0 and 0.4 < gap_cw / gap_full < 0.6, "'about half' no longer matches"
        assert max(c["occ"]["hi95"], c["mg"]["hi95"], a["occ"]["hi95"], a["mg"]["hi95"]) < 0
        M["CpsCwSentence"] = (f"On the common window the CPS gradient is {pct(c['occ']['beta'])}\\% per sd, against "
                              f"{pct(full)}\\% on its full post window and {pct(a['occ']['beta'])}\\% in the ACS: about half of "
                              f"the distance between the two surveys comes from the CPS quarters after 2024. Both surveys show "
                              f"juniors losing ground in exposed occupations, so the direction does not depend on the survey; "
                              f"the remaining difference in size is not tested and is left unresolved.")
        write("supp_v94_cps.tex", "\n".join(lines) + "\n")


def esc(x: str) -> str:
    return str(x).replace("&", "\\&").replace("%", "\\%").replace("_", "\\_").replace("#", "\\#")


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
        import json
        m5 = HERE.parent / "analysis" / "exploratory_v94" / "m5_levels_sdr.json"
        sdr = {(r["band"], r["quintile"]): r for r in json.loads(m5.read_text())["rows"]} if m5.exists() else {}
        with open(out / "popsci_levels_index.csv", "w", newline="") as fh:
            w = csv.writer(fh); w.writerow(["band", "quintile", "index", "lower_0.95", "upper_0.95"])
            for (band, q), v in sorted(agg.items()):
                r = sdr.get((band, q))
                w.writerow([band, q, sum(v) / len(v), r["lo95"] if r else "", r["hi95"] if r else ""])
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




V95_PENDING = "[pending V95]"


def cp_interval(k: int, n: int, a: float = 0.05) -> tuple[float, float]:
    """Exact two-sided Clopper-Pearson interval for k successes in n (v9.6 supplement critique)."""
    from scipy.stats import beta
    lo = 0.0 if k == 0 else float(beta.ppf(a / 2, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(1 - a / 2, k + 1, n - k))
    return lo, hi


def v96_tables(M: dict) -> None:
    """v9.6 check V96-1 (docs/decisions.md 2026-11-26): the frozen employment PPML without the five audited
    cells read split/merged or unclear (Table S24), beside the single-code-cell sensitivity."""
    import json
    fp = HERE.parent / "analysis" / "exploratory_v96" / "v1_drop_audited.json"
    a6 = json.loads((HERE.parent / "analysis" / "exploratory_v9" / "c6_bands.json").read_text())["a"]["contrasts"]
    dl = lambda b: f"{100 * (1 - math.exp(b)):.1f}"
    gn = lambda b: f"{100 * (math.exp(b) - 1):.1f}"
    jr, jo = a6["22-25 minus 26-34"], a6["22-25 minus 55-64"]
    M["VsJRPcPos"] = dl(jr["estimate"])
    M["VsJRNinetyFivePcPos"] = f"{dl(jr['hi95'])}\\% to {dl(jr['lo95'])}"
    M["VsJOPcPos"] = dl(jo["estimate"])
    M["VsJONinetyFivePcText"] = f"from a {dl(jo['lo95'])}\\% loss to a {gn(jo['hi95'])}\\% gain"
    M.setdefault("VsixSupp", "[pending V96]")
    M.setdefault("VsixMain", "[pending V96]")
    if not fp.exists():
        return
    R = json.loads(fp.read_text())
    assert abs(R["full_beta_gate"] - (-0.03780585004543218)) < 1e-9, "V96-1 gate: full-sample beta differs"
    rec, mg = R["record"], R["major_cr1"]
    st = json.loads((HERE.parent / "analysis" / "exploratory_v9" / "c4_crosswalk.json").read_text())["stable"]
    M["VsixPc"] = P(R["beta"])
    M["VsixSupp"] = (
        f"\\emph{{Without the five doubtful audited cells (V96-1, 26 November 2026).}} Dropping the three split or merged "
        f"and the two unclear cells ({R['n_cells']} occupations left) gives {f(R['beta'], 4)}, or {P(R['beta'])}\\% per sd "
        f"(test of record 95\\% {Pci(rec['lo95'], rec['hi95'])}\\%, $p={pval(rec['p'])}$; major-group CR1 "
        f"{Pci(mg['lo95'], mg['hi95'])}\\%), against the frozen {P(-0.03780585004543218)}\\% and {P(st['beta'])}\\% on the "
        f"{st['n_stable']} single-code cells (test of record {Pci(st['record']['lo95'], st['record']['hi95'])}\\%). The two checks "
        f"address different risks: the single-code fit drops every cell with more than one feeding code, whether or not its "
        f"concept changed; this one drops only the audited cells whose titles raise doubt. \\emph{{So what:}} removing them "
        f"makes the gradient slightly steeper, not flatter, so the recoding of these five cells does not produce the "
        f"result. It says nothing about the unaudited {100 - int(M.get('CcCumV', '45'))}\\% of the identifying variation.")
    # v9.6.1: the author's prose for the same stored values
    assert R["beta"] < -0.03780585004543218, "V96-1 wording ('steepens') no longer matches the stored estimate"
    M["VsixSuppRev"] = (
        f"\\emph{{Omitting the five doubtful cells (V96-1, 26 November 2026).}} With the three split or merged cells and two "
        f"unclear cells removed, {R['n_cells']} occupations remain. The coefficient is {f(R['beta'], 4)}, or {P(R['beta'])}\\% "
        f"per sd (test of record 95\\% interval, {P(rec['lo95'])}\\% to {P(rec['hi95'])}\\%, $p={pval(rec['p'])}$, major-group CR1 "
        f"interval, {P(mg['lo95'])}\\% to {P(mg['hi95'])}\\%). The frozen estimate was {P(-0.03780585004543218)}\\%. Restricting "
        f"the fit to the {st['n_stable']} single-code cells gives {P(st['beta'])}\\% (test of record interval, "
        f"{P(st['record']['lo95'])}\\% to {P(st['record']['hi95'])}\\%). The first check targets doubtful titles. The second "
        f"removes every multiple-code cell, including those whose meaning appears stable. Omitting the five flagged cells "
        f"slightly steepens the gradient; the check cannot speak to the unaudited {100 - int(M.get('CcCumV', '45'))}\\% of "
        f"the identifying variation.")
    M["VsixMain"] = (
        f"Dropping the five audited cells whose recoding is doubtful gives {P(R['beta'])}\\% (exploratory; "
        f"\\supp{{sec:v94}}).")


def v95_tables(M: dict) -> None:
    """v9.5 checks V95-1 to V95-3 (docs/decisions.md 2026-11-23): sentences and one table from the stored
    outputs in ../analysis/exploratory_v95/, worded by the reading rules logged before the runs."""
    import json
    v = HERE.parent / "analysis" / "exploratory_v95"
    for n in ("VoneMain", "VoneSupp", "VtwoMain", "VtwoMainShort", "VtwoSupp", "VthreeSentence"):
        M.setdefault(n, V95_PENDING)
    if not (OUT / "supp_v95_infl.tex").exists():
        write("supp_v95_infl.tex", "\\multicolumn{2}{l}{[pending]} \\\\\n")
    f1 = v / "v1_inversion_grid.json"
    if f1.exists():
        R = json.loads(f1.read_text())
        L95, L90 = R["levels"]["95"], R["levels"]["90"]
        g = R["grid"]
        ok = L95["single_interval_matches_stored"] and L90["single_interval_matches_stored"] and not (
            L95["search_limit_hit"] or L90["search_limit_hit"])
        span = f"{f(g['lo'], 3)} to {f(g['hi'], 3)}"
        if ok:
            M["VoneMain"] = (f"A wide-grid check of this inversion (exploratory; {g['n']} null values from {span}, about "
                             f"$\\pm20$ standard errors, with the same draws) found one accepted interval at each level, "
                             f"with the same endpoints, and no other accepted region, so the interval's reach to near zero is "
                             f"not an artifact of the local search.")
            M["VoneSupp"] = (f"\\emph{{Wide-grid check of the inversion (V95-1).}} For the 22-group result, the acceptance "
                             f"indicator was evaluated with the stored common Webb draws ($p$ at zero reproduced exactly) at {g['n']} "
                             f"null values from {span} ($\\hat\\beta\\pm20$ CR1 standard errors, against the routine's $\\pm6$), "
                             f"every sign change refined by Brent's method. The 95\\% and 90\\% acceptance sets are each one interval, "
                             f"[{f(L95['regions'][0]['lo'], 5)}, {f(L95['regions'][0]['hi'], 5)}] and "
                             f"[{f(L90['regions'][0]['lo'], 5)}, {f(L90['regions'][0]['hi'], 5)}], matching the reported "
                             f"endpoints; {len(R['failed_fits'])} of {R['n_fits']} restricted fits failed. \\emph{{So what:}} the "
                             f"interval's closeness to zero is a property of the data and the 22 clusters, not of the search.")
            nf = len(R["failed_fits"])
            M["VoneSuppRev"] = (f"\\emph{{Wide-grid check of the inversion (V95-1).}} For the 22-group result, the acceptance "
                                f"indicator was evaluated at {g['n']} null values from {span}, using the stored common Webb draws. "
                                f"This reproduced $p$ at zero exactly and extended the search from $\\pm6$ to $\\pm20$ CR1 standard "
                                f"errors around the estimate. Brent's method refined every sign change. "
                                + (f"All {R['n_fits']} restricted fits succeeded. " if nf == 0 else
                                   f"{nf} of {R['n_fits']} restricted fits failed. ")
                                + f"The 95\\% and 90\\% acceptance sets were single intervals, "
                                f"[{f(L95['regions'][0]['lo'], 5)}, {f(L95['regions'][0]['hi'], 5)}] and "
                                f"[{f(L90['regions'][0]['lo'], 5)}, {f(L90['regions'][0]['hi'], 5)}]. The wider search reproduced "
                                f"the reported endpoints.")
        else:
            M["VoneMain"] = ("A wide-grid check of this inversion found an accepted set that is not the single reported "
                             "interval (\\supp{sec:v94}); the reported interval understates the 22-group uncertainty.")
            M["VoneSupp"] = "\\emph{Wide-grid check (V95-1).} " + json.dumps({k: R["levels"][k]["regions"] for k in R["levels"]}).replace("_", "\\_")
    f2 = v / "v2_influence_sims.json"
    if f2.exists():
        R = json.loads(f2.read_text())
        o = R["observed"]
        D = R["designs"]
        nm = {"emp_major_null": "Shared shock, $\\beta=0$, occupation clusters (Table~\\ref{tab:v9stress})",
              "mg_shock_null": "Shared shock, $\\beta=0$, 22 groups (Table~\\ref{tab:v92sims})",
              "mg_shock_minus": "Shared shock, $\\beta=-\\Delta$, 22 groups",
              "mg_noshock_null": "No shared shock, $\\beta=0$, 22 groups"}
        rows = []
        for k, lab in nm.items():
            d = D[k]
            tq, kq = d["top_share_q"], d["kish_q"]
            ct = d["cond_top_ge_obs"]
            if "reject5" in ct:
                k_ = round(ct["reject5"] * ct["n"])
                lo_, hi_ = cp_interval(k_, ct["n"])
                cond = (f"\\textbf{{rejects {k_}/{ct['n']}}} [{100 * lo_:.1f}, {100 * hi_:.1f}]" if ct["n"] else "n = 0")
            else:
                k_ = round(ct["cover95"] * ct["n"])
                lo_, hi_ = cp_interval(k_, ct["n"])
                cond = (f"\\textbf{{covers {k_}/{ct['n']}}} [{100 * lo_:.1f}, {100 * hi_:.1f}]" if ct["n"] else "n = 0")
            rows.append(f"{lab} & {d['R']} & {100 * tq['0.5']:.0f} [{100 * tq['0.05']:.0f}, {100 * tq['0.95']:.0f}] & "
                        f"{100 * d['frac_top_ge_obs']:.1f} & {kq['0.5']:.1f} [{kq['0.05']:.1f}, {kq['0.95']:.1f}] & "
                        f"{100 * d['frac_kish_le_obs']:.1f} & {cond} \\\\")
        write("supp_v95_infl.tex", "\n".join(rows) + "\n")
        m = D["mg_shock_null"]
        pt, pk = 100 * m["frac_top_ge_obs"], 100 * m["frac_kish_le_obs"]
        base = (f"In the simulated shared-shock design behind that calibration, a single group supplies at least "
                f"{100 * o['top_share']:.1f}\\% of the squared null score in {pt:.1f}\\% of replications, and the effective "
                f"number of groups is at or below {o['kish']:.1f} in {pk:.1f}\\% (median top-group share "
                f"{100 * m['top_share_q']['0.5']:.0f}\\%, median effective count {m['kish_q']['0.5']:.1f}; \\supp{{sec:v94}}).")
        if R["unusual"]:
            M["VtwoMain"] = (base + " The observed concentration is therefore unusual for the simulated designs, so their size and "
                             "coverage describe typical configurations rather than the one in the data, and the 22-group test's "
                             "calibration in this concentrated configuration is not established.")
            M["VtwoMainShort"] = ("Influence this concentrated is rare in the simulated designs (Section~\\ref{sec:methods}), "
                                  "so the simulations do not establish the 22-group test's calibration for this configuration.")
        else:
            e, n0, q = D["emp_major_null"]["cond_top_ge_obs"], D["mg_shock_null"]["cond_top_ge_obs"], D["mg_noshock_null"]["cond_top_ge_obs"]
            cnt = lambda c: f"{round(c['reject5'] * c['n'])} of {c['n']}"
            M["VtwoMain"] = (base + " The observed concentration is uncommon but inside the simulated range (about one "
                             "replication in ten is as concentrated), so the calibration evidence speaks to configurations like "
                             "the observed one. Among those concentrated replications, the 22-group test rejected a true zero in "
                             f"{cnt(n0)} with a shared shock (exact 95\\% upper limit {100 * cp_interval(round(n0['reject5'] * n0['n']), n0['n'])[1]:.1f}\\%) "
                             f"and {cnt(q)} ({100 * q['reject5']:.0f}\\%; exact 95\\% {100 * cp_interval(round(q['reject5'] * q['n']), q['n'])[0]:.1f}\\% to "
                             f"{100 * cp_interval(round(q['reject5'] * q['n']), q['n'])[1]:.1f}\\%) without one, while "
                             f"occupation-clustered inference rejected in {cnt(e)} ({100 * e['reject5']:.0f}\\%); these counts "
                             "are small, and the finite draws cannot select the real-world shock process. \\emph{So what:} concentration like the data's is exactly where occupation clustering "
                             "over-rejects, which is why the 22-group test is the one to read, and even that test may be "
                             "somewhat liberal when one group dominates without a shared shock.")
            M["VtwoMainShort"] = ("Influence this concentrated also arises in the simulated designs (Section~\\ref{sec:methods}).")
        M["VtwoSupp"] = ("\\emph{Observed influence against the simulations (V95-2).} The observed largest-group share of "
                         f"the squared null score ({100 * o['top_share']:.1f}\\%, {esc(o['top_group']).lower()}) and Kish count "
                         f"({o['kish']:.2f}) were placed in the distributions of the same statistics in the stored simulation "
                         "designs, each replication regenerated from its logged stream (unrestricted estimates reproduced to "
                         "$10^{-8}$ for the first ten of each design), with the 22 major-group scores at $b_0=0$ "
                         "(Table~\\ref{tab:v95infl}). " + M["VtwoMain"].replace(" (median top-group share", "; median top-group share")
                         .replace("; \\supp{sec:v94}).", ".") + " No design with a planted concentration was simulated.")
        if not R["unusual"]:
            # v9.6.1: the author's prose for the same stored values (concentrated branch only)
            M["VtwoSuppRev"] = (
                "We regenerated each simulated replication from its recorded stream. The first ten unrestricted estimates in "
                "each design matched within $10^{-8}$. At the zero null, we placed the observed largest share of the squared "
                f"score ({100 * o['top_share']:.1f}\\%, {esc(o['top_group']).lower()}) and Kish count ({o['kish']:.2f}) in the "
                "simulated distributions of the same statistics, computed from the 22 major-group scores. In the shared-shock "
                f"design, the largest group reached at least a {100 * o['top_share']:.1f}\\% share in {pt:.1f}\\% of replications. "
                f"The effective group count fell to {o['kish']:.1f} or lower in {pk:.1f}\\%. The medians were "
                f"{100 * m['top_share_q']['0.5']:.0f}\\% and {m['kish_q']['0.5']:.1f} (Table~\\ref{{tab:v95infl}}). Among "
                f"concentrated replications, the 22-group test rejected a true zero in {cnt(n0)} with a shared shock (exact 95\\% "
                f"upper limit, {100 * cp_interval(round(n0['reject5'] * n0['n']), n0['n'])[1]:.1f}\\%) and {cnt(q)} without one "
                f"({100 * q['reject5']:.0f}\\%, exact 95\\% interval, {100 * cp_interval(round(q['reject5'] * q['n']), q['n'])[0]:.1f}\\% "
                f"to {100 * cp_interval(round(q['reject5'] * q['n']), q['n'])[1]:.1f}\\%). Occupation clustering rejected in "
                f"{cnt(e)} ({100 * e['reject5']:.0f}\\%). These small counts favor the major-group test under shared shocks, but "
                "also allow excess rejection when one group dominates without a shared shock. The simulations cannot identify "
                "which process generated the observations. None imposed the observed concentration by design.")
        else:
            M["VtwoSuppRev"] = M["VtwoSupp"]
    f3 = v / "v3_std_weights.json"
    if f3.exists():
        R = json.loads(f3.read_text())
        rows = R["by_band_year"]
        J = [r for r in rows if r["band"] == "J"]
        S_ = [r for r in rows if r["band"] == "S"]
        def rng(rs, k):
            return min(r[k] for r in rs), max(r[k] for r in rs)
        jl, jh = R["overall"]["J"]["min"], R["overall"]["J"]["max"]
        sl, sh = R["overall"]["S"]["min"], R["overall"]["S"]["max"]
        out_j = max(r["wshare_below_0_5"] + r["wshare_above_2"] for r in J)
        out_s = max(r["wshare_below_0_5"] + r["wshare_above_2"] for r in S_)
        M["VthreeSentence"] = (
            f"The weights (cell ratios $\\pi_{{a,k,\\text{{pre}}}}/\\pi_{{a,k,y}}$; exploratory check V95-3, which reproduces the "
            f"standardized estimate exactly) range from {jl:.2f} to {jh:.2f} for juniors and from {sl:.2f} to {sh:.2f} for "
            + (f"mid-career workers over all years; no person weight in any band or year has a ratio below 0.5 or above 2. "
               if out_j == 0 and out_s == 0 else
               f"mid-career workers over all years; in any band and year at most {100 * out_j:.1f}\\% (juniors) and "
               f"{100 * out_s:.1f}\\% (mid-career) of person weight has a ratio below 0.5 or above 2. ")
            + f"By year and band: \\path{{analysis/exploratory_v95/v3_std_weights.csv}}. "
            + (f"\\emph{{So what:}} each person's weight is multiplied by a factor from {min(jl, sl):.2f} to {max(jh, sh):.2f}, "
               f"at most {100 * (1 - min(jl, sl)):.0f}\\% below and {100 * (max(jh, sh) - 1):.0f}\\% above its original survey "
               f"weight, so the adjustment reweights within a modest range and needs little extrapolation; "
               f"the near-unchanged pooled estimate is not an artifact of extreme weights."
               if max(jh, sh) <= 2 and min(jl, sl) >= 0.5 else
               f"\\emph{{So what:}} some cells are reweighted by more than a factor of two, so the standardized estimate "
               f"leans on extrapolation in those cells and its closeness to the pooled estimate is weaker evidence "
               f"than it looks."))
        # v9.6.1: the author's prose for the same stored values
        inside = out_j == 0 and out_s == 0
        M["VthreeSentenceRev"] = (
            f"V95-3 reproduces the standardized estimate exactly. Across years, the ratios range from {jl:.2f} to {jh:.2f} for "
            f"juniors and {sl:.2f} to {sh:.2f} for mid-career workers"
            + (", well inside 0.5--2. " if inside else
               f"; in any band and year at most {100 * out_j:.1f}\\% (juniors) and {100 * out_s:.1f}\\% (mid-career) of "
               f"person weight has a ratio below 0.5 or above 2. ")
            + "Annual weights are in \\path{analysis/exploratory_v95/v3_std_weights.csv}.")

def v97_tables(M: dict) -> None:
    """v9.7 discussion arithmetic (docs/decisions.md 2026-12-02; post-results, not preregistered): the absorption
    ratio a = s x j / h for computer and mathematical occupations, from analysis/exploratory_v97/absorption.json."""
    import json
    fp = HERE.parent / "analysis" / "exploratory_v97" / "absorption.json"
    R = json.loads(fp.read_text())
    assert abs(R["beta_record"] - (-0.03780585004543218)) < 1e-9, "v9.7: frozen beta differs"
    A = R["a"]
    t = lambda x: f"{x:.2f}"
    k = lambda x: f"{round(x, -2):,.0f}"
    M.update(
        AbH=f"{100 * R['h_aug2026']:.1f}", AbHse=f"{100 * R['h_aug2026_se']:.1f}",
        AbUse=f"{100 * R['use_aug2026']:.1f}", AbPerUser=f"{100 * R['per_user_saving_aug2026']:.1f}",
        AbHearly=f"{100 * R['h_nov2024']:.1f}",
        AbJ=f"{100 * R['j_head_2019']:.1f}", AbJhours=f"{100 * R['j_hours_2019']:.1f}",
        AbJN=k(R["N_junior_2019"]), AbAllN=f"{R['N_2264_2019'] / 1e6:.1f}",
        AbS=f"{100 * R['s_2023']:.1f}", AbSN=k(-R["shortfall_2023"]), AbJNtwentythree=k(R["N_junior_2023"]),
        AbSfour=f"{100 * R['s_2024']:.1f}", AbNocc=str(R["n_occ_soc15"]),
        AbA=t(A["primary_s2023_jhead2019_h2608"]), AbAfour=t(A["s2024"]), AbAhours=t(A["j_hours_2019"]),
        AbAearly=t(A["h_nov2024"]), AbAseLo=t(A["h_plus_2se"]), AbAseHi=t(A["h_minus_2se"]),
        AbArecLo=t(A["beta_hi95"]), AbArecHi=t(A["beta_lo95"]),
        AbAmgLo=f"{A['beta_major_hi95']:.3f}", AbAmgHi=t(A["beta_major_lo95"]),
        AbAcanThirteen=t(A["canaries_13_firm_adjusted_jul2025"]),
        AbAcanNineteen=t(A["canaries_19_descriptive_jun2026"]))


if __name__ == "__main__":
    main()
