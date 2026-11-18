# Paper 4: results of the frozen real run

**Run.** `python -m ailabor.analysis.p4_run` from the `p4-results` worktree at commit 09bd861: the
tag `prereg-p4-v1` (commit 2a0f027, the author's merge of PR #151) plus the logged post-freeze
deviation 1 (below). The runner's guard passed: tag present, the sha256 of the diff of the frozen
paths from the tag (b19cb4ac…5203) logged in docs/decisions.md, config sha256 bcc27c09…e45c equal to
the tagged config, preregistration sha256 1b5a70ae…07f1 logged, every raw input equal to its
provenance sha256. `findings_meta.json` records the tag, tag commit, head 09bd861, `dirty: false`
and both hashes; the frozen-path diff hash was recomputed for this write-up and matches the logged
one. Finished 2026-11-09 08:17:56 PT (16:17:56 UTC); wall clock 35 min 40 s from launch (07:42:17
PT), of which 1,758 s (29.3 min) inside `run_all`; peak RSS 31.9 GiB, lowest MemAvailable
59 GiB, both at 08:12 during the H3 stage. Log `logs/p4_run_real_20261109c.log`,
memory trace `logs/p4_guard_20261109c.log` (both gitignored, in the worktree). Outputs:
`findings.yaml` (sha256 ec776f52…28b1) and `findings_meta.json`.

Every number below is from `findings.yaml`. Units are log points per sd of occupation exposure
(Eloundou human β, OEWS-2021-weighted), so −0.038 is about 3.7% fewer; percent is
100 (e<sup>β</sup> − 1). The labels are the preregistered ones (section 2): *detected* (adjusted p
< 0.05; BH q < 0.10 in the secondary family), *no difference of practical size* (the 90% interval
inside (−Δ, +Δ), two one-sided tests at 5%), *inconclusive* (neither, never read as "no effect").
They sit in a column and are not verdicts. Intervals are 90% and 95%; the tests of record are the
restricted wild score bootstrap with inverted intervals for H1 and H2 (decision P4-a), CR3 with
t(G − 1) for H3, the matched randomisation test with inverted intervals for S1, and the wild score
bootstrap p for S2. Robustness, placebo and subgroup rows use CR1 (CR3 for H3), section 7. Nothing
here was added after the freeze except the figures (marked as post-freeze presentation) and the
arithmetic noted where it appears.

## The answer in one paragraph

In public occupation data, employment of 22–25-year-olds fell relative to 35–54-year-olds where
generative-AI exposure is higher: **H2 = −0.038 log points per sd** (about 3.7% fewer juniors per
sd; 90% interval −0.058 to −0.014), Holm p 0.010, label *detected*. The interval excludes zero but
reaches past −Δ = −0.045, so the fall is smaller than the margin at the point estimate and could be
larger at the interval's end. On the section 11 counterfactual that is about **172,000 junior jobs**
(90% interval 65,000 to 260,000) and **$6.1 billion** of junior pay a year (2021 dollars). The pay
gap moved the other way: juniors' full-time earnings rose relative to seniors' in the same
occupation where exposure is higher, **H3 = +0.009** (90% interval +0.004 to +0.015), Holm p 0.010,
label *detected, and smaller than the practical-size margin* (the interval also lies inside
±Δ = ±0.03): a detectable and small shift. Hiring in the QWI, the disclosed replication of Tucker (2026) and Wu (2026), shows no tilt
either way: **H1 = +0.008** (90% interval −0.055 to +0.059), BH q 0.95, *inconclusive*, with an
interval about twice as wide as the dry run expected. In the levels (S6), the relative fall in
exposed occupations comes from seniors growing faster there, not from fewer juniors, and in the
ACS the placebo age band (55–64 against 35–54) falls about as much as the juniors do. The preregistration
reads that pattern (H2 negative, H3 not negative) as *weakening* the missing-juniors story: fewer
juniors without a relative pay loss fits a demand shift on hiring or a cyclical freeze better than
seniority-biased substitution, and the placebo age result points to the 35–54 band itself rising
in exposed work.

## Confirmatory family: H2, H3 (Holm over two)

| | β | % | 90% CI | 95% CI | p (raw) | Holm p | 90% interval vs 0 and ±Δ | Δ | MDE / power at Δ (dry run) | Label |
|---|---|---|---|---|---|---|---|---|---|---|
| H2 junior employment (ACS) | −0.0378 | −3.7 | [−0.0578, −0.0142] | [−0.0619, −0.0108] | 0.005 | 0.010 | excludes 0; crosses −Δ | 0.045 | 0.028 (0.62 Δ) / 0.978 | detected (negative) |
| H3 junior–senior pay gap (ACS) | +0.0093 | +0.9 | [+0.0038, +0.0147] | [+0.0028, +0.0157] | 0.005 | 0.010 | excludes 0; inside ±Δ | 0.03 | 0.012 (0.40 Δ) / 1.00 | detected (positive) |

**The H3 label (author decision 2026-11-09: both, in this order).** H3 meets both preregistered
conditions: Holm p 0.010 < 0.05 (*detected*) and a 90% interval inside ±0.03 (*no difference of
practical size*). Section 2 does not say which label wins when both hold; the frozen code
(`p4_estimators.decide`) gives *detected* precedence, so `findings.yaml` says *detected*. H3 is
reported as **"detected, and smaller than the practical-size margin"**: a small positive relative
pay gain for juniors.

**H2 in detail.** Test of record: restricted wild score bootstrap (Webb, 999 draws, 475 OCC2010
clusters), p = 0.005 (5 of 999), inverted intervals above (no open endpoint). Beside it: CR1 se
0.0128, p 0.003, 95% [−0.063, −0.013]; randomisation p (999 permutations of exposure) 0.010; ACS
replicate-weight (SDR, 80 replicates) se 0.0035, so the cluster-robust se is at least as large, as
section 7 requires. 6,650 occupation × band × year cells, 6,485 used by PPML (173 zero cells), ACS
2015–2019 against 2023–2024 (the 2025 PUMS was not released before the freeze).

**H3 in detail.** WLS on log annual wage and salary earnings of full-time, full-year workers
(2021 dollars), person weights, 3,354,234 persons, 474 occupation clusters; CR3 se 0.0033,
t(473); randomisation p 0.044; SDR se 0.0030 (CR3 ≥ SDR). Unweighted +0.006 [+0.001, +0.011] (90%),
p 0.038; median gap (RIF) +0.007 [−0.0001, +0.013], p 0.104; hourly wage +0.007 [+0.002, +0.013].
**Composition, stated with every H3 result (section 6.3):** if firms hire fewer and stronger
juniors, the surviving juniors' average pay rises, which biases β₃ upward, against finding
seniority-biased change. H2 shows fewer juniors in the same occupations, so this bias is live here.

**Precision achieved (arithmetic on the reported intervals, not a preregistered quantity).** The
effective se of record (95% width / 3.92) and the MDE it implies (2.80 × se): H2 0.0130, MDE
0.036 (0.81 Δ; dry run 0.028); H3 0.0033, MDE 0.009 (0.31 Δ; dry run 0.012).

### Magnitudes (section 11)

Relative to the counterfactual in which occupations above the employment-weighted mean exposure
moved like the mean, at 2019 levels:

```math
\text{Missing junior jobs} = \sum_{o:\,e_o>0} \left(1 - e^{\beta_2 e_o}\right) N_{o,J,2019}
```

| | Estimate | 90% interval | 95% interval |
|---|---|---|---|
| Missing junior jobs (H2) | 172,400 | 65,500 to 260,200 | 49,800 to 278,200 |
| Junior wage bill, $ billion a year (2021 dollars) | 6.11 | 2.32 to 9.23 | 1.77 to 9.87 |
| Missing junior hires a year (H1; negative = additional) | −10,500 | −80,300 to +71,400 | −92,600 to +82,700 |

Intervals come from the coefficients' intervals of record. The rough scale of section 11, written
from assumptions before any data (200,000 jobs and $8 billion at β = −0.045), is of the same order.

**Who loses: overall employment of 22–25-year-olds (ACS, beside H2).** 2015 80.9%, 2016 82.1%,
2017 82.5%, 2018 83.3%, 2019 84.0%; 2021 80.2%, 2022 83.4%, 2023 84.0%, 2024 83.6% (2010–2014:
75.3%, 75.6%, 76.8%, 78.0%, 79.6%). The employment rate of the age group in 2023–2024 is at its
2019 level, so the relative fall in exposed occupations sits beside no fall overall: on the
section 11 reading, reallocation across occupations rather than exclusion from work.

**Lifetime illustration (scenario, not an estimate).** For an entrant who starts in lower-paying
work, a 5% initial loss fading linearly to zero by year 10 costs $7,000 in present value at 3%
(9%: $12,600), at the 2019 mean annual earnings of employed 22–25-year-olds, $30,223 (2021 dollars).

### Pre-trends, Rambachan–Roth and the gate (section 8)

| | 2015 | 2016 | 2017 | 2018 | 2023 | 2024 | Pre-test p (bootstrap, of record) | Asymptotic Wald p | M̄ = 0.5 | M̄ = 1 | M̄ = 2 | Gate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H2 | −0.007 (0.016) | −0.010 (0.013) | −0.003 (0.011) | −0.008 (0.010) | −0.032 (0.009) | −0.055 (0.010) | 0.782 | 0.773 | [−0.104, +0.015] | [−0.161, +0.070] | [−0.274, +0.182] | causal |
| H3 | −0.005 (0.005) | −0.001 (0.005) | +0.000 (0.005) | +0.001 (0.004) | +0.010 (0.005) | +0.006 (0.006) | 0.111 | 0.613 | [−0.020, +0.035] | [−0.044, +0.060] | [−0.095, +0.110] | causal |

Coefficients (se), reference 2019. Rambachan–Roth relative-magnitudes 95% intervals for the average
post coefficient, the 2019→2023 step bounded by M̄ × 4 (variant b). Both pre-tests are above 0.05,
so both keep the causal wording; the M̄ = 1 intervals include zero for both, as the dry run
predicted (median width about 10Δ for H2 and 6Δ for H3). H2's 2024 coefficient (−0.055) is larger
than 2023's (−0.032).

### Robustness of H2 (section 9; CR1)

| Row | β | se | 90% CI | 95% CI | p |
|---|---|---|---|---|---|
| Main of record | −0.038 | | [−0.058, −0.014] | [−0.062, −0.011] | 0.005 |
| 4 juniors 22–29 | −0.018 | 0.010 | [−0.035, −0.001] | [−0.038, +0.002] | 0.077 |
| 4 next rung 26–34 in place of 22–25 | −0.002 | 0.008 | [−0.015, +0.011] | [−0.017, +0.013] | 0.782 |
| 5a seniors 35–44 | −0.044 | 0.011 | [−0.062, −0.026] | [−0.066, −0.022] | 6.1e−05 |
| 5b all non-juniors 26–54 | −0.039 | 0.011 | [−0.056, −0.021] | [−0.060, −0.018] | 3.2e−04 |
| 6 potential experience ≤ 3 in place of age | −0.048 | 0.019 | [−0.078, −0.017] | [−0.084, −0.011] | 0.010 |
| 7a pre window from 2012 | −0.035 | 0.015 | [−0.060, −0.010] | [−0.064, −0.005] | 0.022 |
| 7b pre window + 2021–2022 | −0.032 | 0.010 | [−0.049, −0.016] | [−0.052, −0.012] | 0.002 |
| 9 rate control, ρ̂ (descriptive) | −0.048 | 0.012 | [−0.069, −0.028] | [−0.073, −0.024] | 1.0e−04 |
| 9 rate control, ρ̃ split-half (descriptive) | −0.050 | 0.013 | [−0.070, −0.029] | [−0.074, −0.025] | 7.2e−05 |
| 10 + teleworkability × Post × J | −0.054 | 0.017 | [−0.081, −0.026] | [−0.087, −0.021] | 0.001 |
| 12 without ACS 2024 | −0.026 | 0.014 | [−0.050, −0.003] | [−0.054, +0.001] | 0.060 |
| 14 unweighted | −0.056 | 0.011 | [−0.075, −0.037] | [−0.078, −0.034] | 9.1e−07 |
| Placebo date (2015–17 vs 2010–13) | +0.008 | 0.009 | [−0.006, +0.023] | [−0.009, +0.026] | 0.350 |
| **Placebo age 55–64 vs 35–54** | **−0.035** | 0.008 | [−0.048, −0.021] | [−0.051, −0.018] | 3.0e−05 |

Row 9 is descriptive (the two-step interval failed the dry-run check, section 6.5); its intervals
here are the plain CR1 ones of the second step, which ignore the generated regressor. Row 10's
teleworkability coefficient is +0.027; adding it moves H2 away from zero, not toward it. **The
placebo age band is not zero:** 55–64-year-olds lost about as much ground against 35–54 in exposed
occupations as the juniors did. Section 8 reads a non-zero placebo-age estimate as a sign of an
age-composition artefact; together with rows 5a and 5b and the S6 levels below, the contrast is
driven by the 35–54 band rising in exposed occupations. **Caveat stated with H2 wherever H2 is
reported (author decision 2026-11-09):** the placebo age contrast (−0.035 for H2, −0.042 for H1)
is about the size of H2 itself, so part of the junior gap may be a pattern across age bands
relative to 35–54 rather than something specific to juniors; H2 keeps its frozen label.

**Exposure measures (section 5; BH q over the 21-test measures family of section 7, which in the
frozen code also holds the two placebo treatments).**

| Measure | β | se | 90% CI | 95% CI | p | BH q |
|---|---|---|---|---|---|---|
| Eloundou GPT-4 β | −0.023 | 0.012 | [−0.044, −0.003] | [−0.047, +0.001] | 0.059 | 0.123 |
| Pre-2022 tasks, human β | −0.037 | 0.012 | [−0.058, −0.017] | [−0.062, −0.013] | 0.003 | 0.014 |
| AIOE | −0.020 | 0.012 | [−0.039, −0.001] | [−0.042, +0.003] | 0.087 | 0.166 |
| SML | −0.014 | 0.011 | [−0.032, +0.005] | [−0.036, +0.009] | 0.234 | 0.386 |
| Webb AI | +0.030 | 0.014 | [+0.007, +0.053] | [+0.002, +0.057] | 0.033 | 0.085 |
| Placebo: Webb robots | +0.042 | 0.013 | [+0.021, +0.063] | [+0.017, +0.067] | 0.001 | 0.007 |
| Placebo: Autor–Dorn RTI | −0.024 | 0.011 | [−0.042, −0.006] | [−0.045, −0.002] | 0.031 | 0.085 |

The three Eloundou-family measures and AIOE agree in sign with the primary measure; Webb's AI
measure has the opposite sign, and both placebo treatments are non-zero at their own p.

### Robustness of H3 (section 9; CR3)

| Row | β | se | 90% CI | 95% CI | p |
|---|---|---|---|---|---|
| Main (CR3) | +0.009 | 0.003 | [+0.004, +0.015] | [+0.003, +0.016] | 0.005 |
| 4 juniors 22–29 | +0.013 | 0.003 | [+0.008, +0.017] | [+0.007, +0.018] | 3.1e−06 |
| 4 next rung 26–34 in place of 22–25 | +0.010 | 0.002 | [+0.006, +0.014] | [+0.006, +0.015] | 9.5e−06 |
| 5a seniors 35–44 | +0.011 | 0.004 | [+0.004, +0.017] | [+0.003, +0.018] | 0.005 |
| 5b all non-juniors 26–54 | +0.007 | 0.003 | [+0.002, +0.012] | [+0.001, +0.013] | 0.027 |
| 6 potential experience ≤ 3 in place of age | +0.012 | 0.006 | [+0.003, +0.021] | [+0.001, +0.023] | 0.033 |
| 7a pre window from 2012 | +0.009 | 0.004 | [+0.003, +0.015] | [+0.002, +0.016] | 0.010 |
| 7b pre window + 2021–2022 | +0.006 | 0.003 | [+0.001, +0.011] | [+0.000, +0.012] | 0.040 |
| 10 + teleworkability × Post × J | +0.003 | 0.005 | [−0.005, +0.012] | [−0.007, +0.014] | 0.524 |
| 12 without ACS 2024 | +0.011 | 0.005 | [+0.003, +0.018] | [+0.002, +0.020] | 0.018 |
| 13 median gap (RIF) | +0.007 | 0.004 | [−0.000, +0.013] | [−0.001, +0.015] | 0.104 |
| 13 hourly wage | +0.007 | 0.003 | [+0.002, +0.013] | [+0.001, +0.014] | 0.029 |
| 14 unweighted | +0.006 | 0.003 | [+0.001, +0.011] | [+0.000, +0.012] | 0.038 |
| Placebo date (2015–17 vs 2010–13) | −0.007 | 0.004 | [−0.013, −0.001] | [−0.015, +0.000] | 0.053 |
| Placebo age 55–64 vs 35–54 | +0.007 | 0.002 | [+0.004, +0.010] | [+0.003, +0.011] | 7.6e−04 |

| Measure | β | se | 90% CI | 95% CI | p | BH q |
|---|---|---|---|---|---|---|
| Eloundou GPT-4 β | +0.012 | 0.003 | [+0.006, +0.018] | [+0.005, +0.019] | 4.6e−04 | 0.007 |
| Pre-2022 tasks, human β | +0.009 | 0.003 | [+0.003, +0.014] | [+0.002, +0.016] | 0.008 | 0.032 |
| AIOE | +0.009 | 0.004 | [+0.002, +0.016] | [+0.000, +0.017] | 0.038 | 0.089 |
| SML | +0.004 | 0.004 | [−0.003, +0.011] | [−0.005, +0.012] | 0.393 | 0.550 |
| Webb AI | +0.002 | 0.004 | [−0.004, +0.009] | [−0.006, +0.011] | 0.551 | 0.632 |
| Placebo: Webb robots | −0.005 | 0.004 | [−0.012, +0.002] | [−0.013, +0.003] | 0.239 | 0.386 |
| Placebo: Autor–Dorn RTI | +0.003 | 0.004 | [−0.004, +0.010] | [−0.006, +0.012] | 0.519 | 0.632 |

Every H3 row is inside ±0.03; teleworkability × Post × J takes most of the estimate (+0.003).

## H1: the disclosed replication of Tucker (2026) and Wu (2026), secondary

| | β | % | 90% CI | 95% CI | p (raw) | BH q | 90% interval vs 0 and ±Δ | Δ | MDE / power at Δ (dry run) | Label |
|---|---|---|---|---|---|---|---|---|---|---|
| H1 junior new hires (QWI) | +0.0079 | +0.8 | [−0.0551, +0.0590] | [−0.0641, +0.0677] | 0.870 | 0.949 | includes 0; beyond both −Δ and +Δ | 0.045 | 0.047 (φ 1), 0.046 (φ 3) / 0.795, 0.775 | inconclusive |

Test of record: restricted wild score bootstrap (Webb, 999 draws, 258 bridged NAICS units),
p 0.870, inverted intervals above. Beside it: CR1 se 0.035, p 0.822, 95% [−0.061, +0.076];
randomisation p 0.877 (size 0.035 at φ = 1 and 0.005 at φ = 3 in the dry run, so conservative;
disclosed with every H1 result, section 7). 842,112 cells (51 states × 258 units × 2 bands ×
32 quarters), 140,158 missing (suppressed or outside coverage), 607,729 used by PPML. Shift-share
diagnostics: effective number of occupations 1/HHI 90.6; linear form of H1 (industry-level change
in the national log junior–senior gap on E<sub>i</sub>) −0.027 with AKM se 0.030 (null-imposed
0.029), 22 major groups as shocks, effective number 13.9. **Precision achieved (arithmetic on the reported interval):** effective se of
record 0.034, MDE 0.094 (2.1 Δ), twice the dry run's 0.047. The simulated hires of the dry run had
less noise than the real QWI cells; the margin does not move. **Section 174** (software R&D
amortisation from tax year 2022) hit the same software-intensive industries and is not adjusted
for (section 6.5).

**Event study and gate.** Quarterly coefficients (se), reference the four quarters of 2019:

| | Q1 | Q2 | Q3 | Q4 |
|---|---|---|---|---|
| 2015 | −0.071 (0.030) | −0.067 (0.030) | −0.068 (0.028) | −0.057 (0.026) |
| 2016 | −0.049 (0.023) | −0.039 (0.022) | −0.045 (0.020) | −0.029 (0.020) |
| 2017 | −0.039 (0.017) | −0.025 (0.015) | −0.035 (0.014) | −0.027 (0.011) |
| 2018 | −0.028 (0.009) | −0.013 (0.007) | −0.023 (0.007) | −0.012 (0.006) |
| 2023 | −0.021 (0.028) | −0.003 (0.023) | −0.015 (0.021) | −0.025 (0.026) |
| 2024 | −0.022 (0.029) | −0.010 (0.024) | −0.027 (0.022) | −0.037 (0.027) |
| 2025 | −0.036 (0.028) | −0.012 (0.023) | −0.036 (0.024) | −0.048 (0.030) |

The junior–senior hires gradient rose steadily through 2015–2019 (from −0.07 to 0, relative to
2019) and sits 0.00 to 0.05 below its 2019 level after 2022, drifting down through 2025. The pooled
estimate compares the post average with the 2015–2019 average, which the upward pre-period drift
pulls down, hence the small positive pooled β. Joint pre-test: bootstrap-calibrated p 0.202 (of
record, section 8) against an asymptotic Wald p 1.7 × 10<sup>−5</sup> (the asymptotic test rejected
in 49% of dry-run replications without a pre-trend, which is why the bootstrap is of record).
Rambachan–Roth on annual averages: M̄ = 0.5 [−0.118, +0.101], M̄ = 1 [−0.201, +0.196], M̄ = 2
[−0.389, +0.386]. Gate: *causal* wording (pre-test p ≥ 0.05). The visible pre-period drift, the
wide M̄ = 1 bound and the gap between the two pre-tests are reported with it.

**Binned level effects** (quintiles 2–5 of E<sub>i</sub> against quintile 1, triple difference):
+0.030 (0.076), +0.083 (0.050), +0.031 (0.055), +0.034 (0.057). No quintile shows a fall.

### Robustness of H1 (section 9; CR1)

| Row | β | se | 90% CI | 95% CI | p |
|---|---|---|---|---|---|
| Main of record | +0.008 | | [−0.055, +0.059] | [−0.064, +0.068] | 0.870 |
| 1 HirA (all hires) in place of HirN | +0.013 | 0.035 | [−0.045, +0.072] | [−0.056, +0.083] | 0.705 |
| 2 balanced panel (never-suppressed series) | +0.009 | 0.035 | [−0.048, +0.067] | [−0.059, +0.078] | 0.794 |
| 3 national sums of state cells | +0.006 | 0.034 | [−0.050, +0.061] | [−0.060, +0.072] | 0.868 |
| 4 next rung 25–34 in place of 22–24 | +0.030 | 0.025 | [−0.012, +0.071] | [−0.020, +0.079] | 0.246 |
| 5a seniors 35–44 | −0.003 | 0.029 | [−0.051, +0.045] | [−0.060, +0.054] | 0.922 |
| 5b all non-juniors 25–54 | −0.010 | 0.023 | [−0.048, +0.028] | [−0.056, +0.035] | 0.655 |
| 7a pre window from 2012 | +0.026 | 0.044 | [−0.046, +0.099] | [−0.060, +0.112] | 0.550 |
| 7b pre window + 2022Q1–Q3 | +0.004 | 0.030 | [−0.045, +0.053] | [−0.055, +0.063] | 0.896 |
| 8 post window from 2023Q3 | +0.006 | 0.035 | [−0.051, +0.062] | [−0.062, +0.073] | 0.871 |
| 9 without the rate control (national sums, the comparison base) | +0.006 | 0.034 | [−0.050, +0.061] | [−0.060, +0.072] | 0.868 |
| 9 rate control, ρ̂ (descriptive; pairs bootstrap, fails the dry-run check) | −0.003 | 0.032 | [−0.056, +0.050] | [−0.066, +0.060] | |
| 9 rate control, ρ̃ split-half, the less biased (descriptive; fails the check) | −0.006 | 0.036 | [−0.065, +0.053] | [−0.076, +0.064] | |
| 10 + teleworkability × Post × J | −0.064 | 0.045 | [−0.139, +0.010] | [−0.153, +0.025] | 0.157 |
| 11 industry exposure from ACS 2019 staffing (130 units) | −0.034 | 0.030 | [−0.084, +0.016] | [−0.093, +0.026] | 0.264 |
| 17 stable new hires (HirNS) | −0.010 | 0.039 | [−0.075, +0.054] | [−0.087, +0.067] | 0.794 |
| 18 Wu split: hire rate (HirN / EmpS) | +0.027 | 0.011 | [+0.008, +0.045] | [+0.004, +0.049] | 0.020 |
| 18 Wu split: employment base (EmpS) | −0.035 | 0.047 | [−0.112, +0.042] | [−0.127, +0.057] | 0.457 |
| Placebo date (2015–17 vs 2010–14) | +0.030 | 0.027 | [−0.014, +0.074] | [−0.022, +0.083] | 0.258 |
| **Placebo age 55–64 vs 35–54** | **−0.042** | 0.010 | [−0.058, −0.026] | [−0.061, −0.023] | 1.3e−05 |

Row 9's step 1 rests on 199 pairs-bootstrap draws (all succeeded). Row 10's teleworkability
coefficient is +0.089. Row 16, leave one NAICS sector out (β, se): 11 +0.008 (0.036); 21 +0.008
(0.035); 22 +0.008 (0.035); 23 +0.030 (0.031); 31–33 +0.006 (0.037); 42 +0.006 (0.035); 44–45
+0.013 (0.035); 48–49 +0.016 (0.032); 51 +0.014 (0.036); 52 +0.011 (0.038); 53 +0.008 (0.035);
54 −0.003 (0.040); 55 +0.009 (0.036); 56 +0.020 (0.041); 61 +0.003 (0.035); 62 −0.002 (0.035);
71 +0.008 (0.035); 72 −0.040 (0.029); 81 +0.011 (0.036). Information (51) and professional services
(54) do not carry the estimate; dropping accommodation and food services (72) moves it most.

| Measure | β | se | 90% CI | 95% CI | p | BH q |
|---|---|---|---|---|---|---|
| Eloundou GPT-4 β (Tucker's and Canaries' measure) | +0.031 | 0.032 | [−0.021, +0.084] | [−0.031, +0.094] | 0.328 | 0.491 |
| Pre-2022 tasks, human β | +0.005 | 0.034 | [−0.051, +0.061] | [−0.061, +0.072] | 0.876 | 0.876 |
| AIOE | +0.017 | 0.031 | [−0.033, +0.068] | [−0.043, +0.077] | 0.572 | 0.632 |
| SML | −0.019 | 0.044 | [−0.091, +0.053] | [−0.105, +0.067] | 0.667 | 0.700 |
| Webb AI | +0.086 | 0.026 | [+0.043, +0.129] | [+0.035, +0.138] | 0.001 | 0.007 |
| Placebo: Webb robots | +0.022 | 0.036 | [−0.038, +0.082] | [−0.049, +0.094] | 0.540 | 0.632 |
| Placebo: Autor–Dorn RTI | −0.100 | 0.039 | [−0.164, −0.037] | [−0.176, −0.024] | 0.010 | 0.033 |

### Plain comparison with the published results

The preregistration (section 16) fixed the rule before the run: *agree* if their estimate (or sign,
where their measure differs) lies inside our 90% interval, *differ* if outside, *not comparable* if
measure, unit or period differ, with the reason. Their numbers are as recorded in section 0.2.

| Published result | Their number | Ours | Reading |
|---|---|---|---|
| Tucker (2026), early-career **employment**, top vs bottom industry exposure quintile, 10 quarters after ChatGPT (Eloundou GPT-4 β, NAICS 6-digit, ACS staffing) | about −12% | H1 is new hires, not employment | not comparable in level (different outcome). As a scale check only: −12% is −0.128 log points; divided by 2.8 (the prereg's quintile-to-sd factor) it is −0.046 per sd, inside our 90% interval [−0.055, +0.059]; divided by 2.8 × 0.58 (industry exposure has sd 0.58 on our scale) it is −0.079, outside it |
| Tucker (2026), **hires** of 22–24 | dropped at once and largely recovered by early 2025 | event study: 2023Q1 −0.021, then −0.003 to −0.048, lowest in 2025Q4; pooled +0.008 | differ in timing: no recovery toward the 2019 level by 2025 in our quarters, and no immediate drop larger than the quarter-to-quarter noise; both readings sit inside wide intervals and beside a rising pre-period gradient |
| Tucker (2026), share of the decline due to monetary shocks | up to a quarter | robustness 9 (descriptive): +0.006 without, −0.003 (ρ̂) and −0.006 (ρ̃) with the rate control | not comparable: our pooled estimate has no decline to attribute; the control moves it by about 0.01 |
| Tucker, like-for-like exposure measure | — | Eloundou GPT-4 β: +0.031 [−0.021, +0.084] | the scaled −0.046 lies outside this 90% interval: differ |
| Wu (2026), all hires, 22–34 vs 35–54, per sd of industry exposure, equal industry weights | −0.0081 | H1 +0.008 [−0.055, +0.059] | agree (inside); also inside on our scale if Wu's sd is the industry sd (−0.0081 / 0.58 = −0.014) |
| Wu (2026), stable hires | −0.0165 | robustness 17 (HirNS): −0.010 [−0.075, +0.054] | agree (inside) |
| Wu (2026), stable-hire split: entry rate | +0.0031 | robustness 18 hire rate: +0.027 [+0.008, +0.045] | differ (outside, above); note our split is of HirN, Wu's of stable hires |
| Wu (2026), stable-hire split: employment base | −0.021 | robustness 18 employment base: −0.035 [−0.112, +0.042] | agree (inside) |
| Wu (2026), band 22–34 | — | robustness 4, 25–34: +0.030 [−0.012, +0.071] | not comparable (different band); sign differs |

**In plain words.** Our fixed design does not reproduce a fall in junior hiring in exposed
industries: the point estimate is a small rise and the interval is too wide to separate a
Tucker-sized fall from a rise of similar size, so H1 is *inconclusive*, not "no effect". It agrees
with Wu's small all-hire and stable-hire gradients, which lie inside our intervals, and it
reproduces Wu's finding that the hire rate and the employment base move in opposite directions,
with a larger hire-rate coefficient than Wu's.

## Secondary family: H1, S1 (ACS employment), S2 (BH at 10%)

H1 is above. **No-power statement, fixed before any result (section 2):** S1 and S2 have MDEs
several times their margins, so *inconclusive* is their expected outcome even under a true change
of size Δ, and it is read as such.

| | β | 90% CI | 95% CI | p (raw) | BH q | 90% interval vs 0 and ±Δ | Δ | MDE (dry run) | Label |
|---|---|---|---|---|---|---|---|---|---|
| H1 junior new hires (QWI) | +0.008 | [−0.055, +0.059] | [−0.064, +0.068] | 0.870 | 0.949 | includes 0; beyond ±Δ | 0.045 | 0.047 | inconclusive |
| S1 software group, ACS employment | +0.066 | [−0.234, +0.367] | [−0.288, +0.421] | 0.568 | 0.949 | includes 0; beyond ±Δ | 0.10 | 0.23 | inconclusive |
| S2 job-to-job hires, 25–34 vs 35–54 (J2J) | +0.004 | [−0.079, +0.087] | [−0.095, +0.103] | 0.949 | 0.949 | includes 0; beyond ±Δ | 0.045 | 0.066 | inconclusive |

**S1** (software: OCC2010 1010 and 1020 in the ACS; NAICS 5415 and 5132 in the QWI) against 999
placebo groups drawn from size-matched pools of 20 per member; the interval inverts the matched
randomisation test. Outside the family:

| S1 row | β | 90% CI | 95% CI | p | Status |
|---|---|---|---|---|---|
| QWI new hires, matched test | −0.113 | [−0.367, +0.141] | [−0.387, +0.161] | 0.501 | descriptive (P4-b: failed the real-layout size check at φ = 1); no label |
| ACS pay (H3 contrast), matched test | +0.018 | [−0.044, +0.079] | [−0.083, +0.119] | 0.554 | no label (not in a family) |
| QWI, CR1 (not of record) | −0.116 (se 0.041) | [−0.183, −0.049] | [−0.196, −0.037] | 0.004 | the group's CR1 interval covered about half the time in the dry run |
| ACS employment, CR1 (not of record) | +0.067 (se 0.023) | [+0.029, +0.105] | [+0.022, +0.112] | 0.004 | as above |
| Related: NAICS 518 (5182), CR1 | −0.117 (se 0.024) | [−0.157, −0.078] | [−0.164, −0.071] | 8.5e−07 | shown separately (section 10) |
| Computer and information research scientists (15-1221; OCC2010 1005), CR1 | +0.476 (se 0.014) | [+0.454, +0.499] | [+0.450, +0.503] | 0 (as stored) | shown separately; one occupation, a CR1 se with one treated cluster is not reliable |
| Data scientists, mixed cell (15-2051 in OCC2010 1240, with mathematicians and statisticians), CR1 | −0.066 (se 0.013) | [−0.087, −0.045] | [−0.091, −0.041] | 1.4e−07 | shown separately; same caveat |

Placebo-group quantiles (2.5, 5, 50, 95, 97.5%): QWI −0.266, −0.233, +0.080, +0.268, +0.280;
ACS employment −0.300, −0.268, +0.014, +0.343, +0.563; ACS pay −0.119, −0.101, +0.001, +0.035,
+0.039. **Section 174** applies to every S1 result (software-intensive industries; no adjustment).

**S2.** PPML on J2J job-to-job hires (EE plus AQ), 51 states × 19 sectors, 2015Q1–2019Q4 against
2023Q1–2025Q3 (J2J ends 2025Q3); wild score bootstrap (Webb, 999 draws, 19 sector clusters) p 0.949,
which enters BH. The interval in the table is the CR1 one stored with it (se 0.051), the interval the
frozen code uses for the label; the label is the same with any interval of that width.

## Secondary analyses with their own BH families (no confirmatory label)

**S3, CPS monthly (BH over its two tests).** Employment of 22–25 against 35–54 by occupation
exposure (weighted quarterly counts, PPML, occupation × age, age × quarter and occupation × quarter
effects, 2015Q1–2019Q4 against 2023Q1–2026Q3): **−0.063** (se 0.016), 90% [−0.090, −0.036], 95%
[−0.095, −0.031], p 1.2 × 10<sup>−4</sup>, BH q 2.3 × 10<sup>−4</sup>. Entries from non-employment
into employment (CPSIDP linked month to month, no pair across the missing October 2025): −0.021
(se 0.034), 90% [−0.077, +0.034], p 0.523, q 0.523. The quarterly employment event study is flat
before (2015–2018 coefficients −0.022 to +0.040, reference 2019), −0.013 to −0.072 in 2023–2025 and
−0.070, −0.114 and −0.098 in 2026Q1–Q3. No pre-test is preregistered for S3.

**S4, heterogeneity (BH over 22 tests).** QWI (H1 contrast): by firm age 1–5 +0.046, +0.003,
−0.004, −0.018, +0.016; by firm size 1–5 +0.019, +0.074, +0.025, +0.007, +0.018; men +0.024,
women −0.005; Northeast +0.063 (90% [+0.017, +0.110], p 0.025, q 0.110), Midwest +0.025, South
−0.014, West −0.006; every QWI q ≥ 0.11. ACS (H2 contrast): men −0.039 (90% [−0.060, −0.018],
q 0.049), women −0.052 ([−0.084, −0.020], q 0.053); Northeast −0.019 (q 0.499), Midwest −0.032
(q 0.125), South −0.042 ([−0.066, −0.018], q 0.049), West −0.043 ([−0.071, −0.015], q 0.060).
Full rows (se, 95% intervals, p) are in `findings.yaml` (`s4_qwi`, `s4_acs`, `secondary_bh.s4`).

**S5, who loses (BH over 24 tests).**

| Group | H2 β | H2 90% CI | H2 q | H3 β | H3 90% CI | H3 q |
|---|---|---|---|---|---|---|
| Less than BA | −0.045 | [−0.068, −0.021] | 0.006 | +0.012 | [+0.006, +0.017] | 0.003 |
| BA | −0.015 | [−0.049, +0.020] | 0.578 | +0.001 | [−0.010, +0.013] | 0.875 |
| Graduate degree | −0.012 | [−0.069, +0.045] | 0.761 | +0.011 | [−0.020, +0.042] | 0.609 |
| Men | −0.039 | [−0.060, −0.018] | 0.008 | +0.007 | [−0.000, +0.013] | 0.176 |
| Women | −0.052 | [−0.084, −0.020] | 0.019 | +0.017 | [+0.009, +0.025] | 0.003 |
| Hispanic | −0.076 | [−0.101, −0.050] | 1.2e−05 | +0.013 | [+0.004, +0.022] | 0.032 |
| White, non-Hispanic | −0.036 | [−0.059, −0.013] | 0.022 | +0.003 | [−0.006, +0.012] | 0.609 |
| Black, non-Hispanic | −0.040 | [−0.074, −0.006] | 0.089 | +0.014 | [−0.006, +0.035] | 0.339 |
| Asian, non-Hispanic | −0.030 | [−0.082, +0.022] | 0.440 | +0.022 | [−0.010, +0.053] | 0.339 |
| Other, non-Hispanic | −0.070 | [−0.103, −0.038] | 0.003 | +0.030 | [+0.006, +0.054] | 0.070 |
| US-born | −0.035 | [−0.058, −0.013] | 0.023 | +0.006 | [−0.000, +0.012] | 0.175 |
| Foreign-born | −0.102 | [−0.132, −0.073] | 2.8e−07 | +0.026 | [+0.012, +0.039] | 0.006 |

The relative fall is largest for foreign-born, Hispanic and less-than-BA juniors and smallest for
graduates (whose intervals are wide); the H3 pattern is the same with the sign reversed. Section 11
asks for missing jobs and pay by group; the frozen code computes the coefficients only.

**S6, levels by exposure quintile** (post − pre, quintiles 2–5 against quintile 1; se):

| | Q2 | Q3 | Q4 | Q5 |
|---|---|---|---|---|
| QWI new hires, juniors | −0.001 (0.157) | +0.145 (0.069) | +0.044 (0.082) | +0.008 (0.087) |
| QWI new hires, seniors | −0.010 (0.088) | +0.083 (0.066) | +0.050 (0.048) | +0.018 (0.049) |
| ACS employment, juniors | +0.078 (0.073) | +0.053 (0.074) | +0.056 (0.079) | +0.050 (0.060) |
| ACS employment, seniors | +0.051 (0.031) | +0.128 (0.044) | +0.212 (0.042) | +0.116 (0.049) |
| ACS, junior − senior (binned H2) | +0.023 (0.040) | −0.021 (0.043) | −0.073 (0.032) | −0.067 (0.038) |

Junior employment in the more exposed quintiles grew by about as much as in the least exposed;
senior employment grew 0.13–0.21 log points more in quintiles 3–5. The relative fall of H2 is
seniors up, not juniors down (Chandar and Klein Teeselink's pattern). S6 has no level series for
H3 (pay) in the frozen record, although section 4 says "for every H".

## M1, the pipeline projection (accounting, no label)

```math
\Delta S_{o,\,y+9} = \pi_o\, \Delta J_{o,y},\qquad \pi_o = \frac{N_{o,\,31\text{–}34,\,2019}}{N_{o,\,22\text{–}25,\,2010}}
```

Next-stage workers (aged 31–34) in 2032 and 2033 implied by the junior shortfall of 2023 and 2024,
if nothing else adjusts, in thousands; bands cross β₂'s 90% (95%) interval with π's SDR uncertainty.
2034 needs ACS 2025, not released.

| SOC major group | π | 2032 | 2032 90% band | 2032 95% band | 2033 | 2033 90% band |
|---|---|---|---|---|---|---|
| 15 Computer and mathematical | 3.02 | −97.0 | [−167.3, −31.6] | [−183.1, −23.3] | −95.8 | [−163.2, −31.7] |
| 13 Business and financial | 2.00 | −66.3 | [−106.7, −23.5] | [−115.5, −17.7] | −63.9 | [−102.9, −22.7] |
| 11 Management | 3.33 | −63.7 | [−101.3, −22.9] | [−109.3, −17.3] | −62.8 | [−99.7, −22.6] |
| 43 Office and administrative support | 0.87 | −52.7 | [−81.7, −19.5] | [−87.8, −14.7] | −54.3 | [−84.1, −20.1] |
| 41 Sales | 0.81 | −31.5 | [−49.3, −11.5] | [−53.0, −8.7] | −31.3 | [−49.1, −11.4] |
| 17 Architecture and engineering | 2.24 | −21.1 | [−34.9, −7.2] | [−38.0, −5.4] | −21.3 | [−35.3, −7.3] |
| 19 Life, physical and social science | 1.99 | −14.5 | [−28.0, −4.0] | [−31.2, −2.8] | −13.2 | [−23.9, −4.0] |
| 27 Arts, design, entertainment, media | 1.46 | −10.3 | [−16.9, −3.6] | [−18.3, −2.7] | −8.7 | [−14.2, −3.0] |
| 29 Healthcare practitioners | 2.44 | −8.0 | [−13.6, −2.6] | [−14.8, −1.9] | −8.3 | [−14.2, −2.7] |
| 23 Legal | 3.16 | −7.5 | [−13.2, −2.4] | [−14.5, −1.7] | −8.3 | [−14.6, −2.6] |
| 25 Education and library | 1.30 | −6.7 | [−11.0, −2.3] | [−12.0, −1.7] | −5.4 | [−8.9, −1.9] |
| 21 Community and social service | 1.86 | −1.8 | [−3.1, −0.6] | [−3.3, −0.4] | −1.9 | [−3.2, −0.6] |
| 39 Personal care and service | 0.82 | −0.9 | [−1.6, −0.3] | [−1.8, −0.2] | −0.9 | [−1.6, −0.3] |
| 33 Protective service | 1.32 | −0.8 | [−1.6, −0.2] | [−1.8, −0.1] | −0.8 | [−1.6, −0.2] |
| 31 Healthcare support | 0.96 | −0.5 | [−0.9, −0.2] | [−1.0, −0.1] | −0.5 | [−0.9, −0.2] |
| 35, 53 | 0.55, 1.17 | −0.0 | | | −0.0 | |
| 37, 45, 47, 49, 51 | | 0 | | | 0 | |

The groups at 0 have no occupation above mean exposure. The group centres sum to **−383,000 in 2032
and −378,000 in 2033**; the frozen record stores bands by group only, so the total has no band (the
sum of the group band ends, −631,000 to −132,000 at 90% in 2032, double-counts π's sampling error
and is wider than a joint band would be). π is a synthetic-cohort ratio, not a retention
probability: it exceeds 2 where people enter at later ages (management, legal, computer
occupations), which makes the projected next-stage shortfall larger than the junior shortfall it
comes from. The projection ignores re-entry, mid-career entry from other occupations and any change
in π, and it inherits H2's reading: in S6 the juniors in exposed occupations did not fall in
level; the projection is of the relative shortfall.

## Interpretation (section 17: every result with its label beside it)

- **H2 (confirmatory, *detected*, negative):** juniors' employment fell relative to seniors' by
  0.038 per sd of exposure, an estimate below the margin with an interval that reaches past it. It
  holds, between −0.018 and −0.056, across the 22–29 band and the senior-band, experience, window,
  2024, weighting, telework and rate-control variants (the next rung, 26–34, shows −0.002), and it
  has the same sign under four of five alternative exposure measures, but the
  placebo age band (55–64, −0.035) and the S6 levels say what moved: the 35–54 band grew in exposed
  occupations while juniors held level. The overall employment rate of 22–25-year-olds in 2023–2024
  is at its 2019 level (about 84%). The preregistered gate keeps the causal wording; the M̄ = 1
  interval includes zero.
- **H3 (confirmatory, *detected*, positive; also inside ±Δ):** no seniority-biased pay change; if
  anything juniors' pay rose by about 1% per sd relative to seniors', with composition (fewer,
  stronger juniors) a plausible upward bias. Telework absorbs most of it.
- **The central claim (section 2):** H2 is negative but H3 is not, which the preregistration
  defined as *weakening* the missing-juniors story: fewer juniors relative to seniors without a
  relative pay loss fits a demand shift on hiring or a cyclical freeze, not seniority-biased
  substitution. It is not the failure branch (H2 is not inside ±Δ or positive).
- **H1 (secondary replication, *inconclusive*):** junior hiring in exposed industries shows no
  tilt (+0.008), with an interval twice the planned width. It neither reproduces Tucker's fall nor
  rules it out; it agrees with Wu's small gradients.
- **S1 (*inconclusive*; QWI descriptive) and S2 (*inconclusive*):** as the no-power statement
  expected; their intervals span several margins.
- **S3 (secondary):** CPS employment of juniors in exposed occupations fell (−0.063, q 0.0002) with
  a quarterly path that keeps falling into 2026; entries into employment show no clear change.
- **S4, S5, S6:** the H2 fall is spread across sexes and regions, larger for less-educated,
  Hispanic and foreign-born juniors; S6 shows seniors up rather than juniors down.
- **M1 (no label):** if the relative shortfall persisted and nothing else adjusted, about 380,000
  fewer 31–34-year-olds in exposed occupations in 2032–2033, mostly in computer, business,
  management and office occupations.

**Hand-offs (section 17).** β₂ (−0.038 [−0.058, −0.014] at 90%), β₃ (+0.009 [+0.004, +0.015]) and
M1 by major group go to Paper 7 (pipeline-risk dimension, senior-supply path) and Paper 4b, with the
S6 and placebo-age caveats.

## Prior art (section 16 table, filled after the run)

Rule as above (agree / differ / not comparable). Their numbers as recorded in section 0.2 and 16.

| Paper | Their result | Ours | Reading |
|---|---|---|---|
| Brynjolfsson, Chandar and Chen (Canaries) | −13% top vs bottom quintile, firm-adjusted; Δ is 13% ÷ 2.8 ≈ 0.045 per sd | H2 −0.038 [−0.058, −0.014] | agree (−0.045 inside our 90% interval); smaller point estimate, as their own CPS/ACS comparison suggests |
| Hosseini Maasoum and Lichtinger | seniority-biased change at adopting firms (predicts H3 < 0) | H3 +0.009 | differ in sign; not directly comparable (firm adoption, not exposure) |
| Humlum and Vestergaard | early-career share in exposed occupations down; adopters explain little | H2 < 0; S4 has no adoption split | agree in sign; the adoption part is not testable here |
| Lodefalk et al. (Sweden) | 22–25 in high-exposure occupations −5.5% | H2 < 0 | agree in sign; not comparable in level (top quartile vs rest) |
| Facius and Iacono; Hernæs and Kostøl (Norway) | no robust displacement; an imprecise zero | H2 not inside ±Δ | differ |
| Chandar and Klein Teeselink | junior share falls because senior employment grows | S6: seniors +0.13 to +0.21 in Q3–Q5, juniors flat | agree |
| Lambert and Schindler | AI effect attenuates with teleworkability | robustness 10: H2 −0.054, H1 −0.064 (both further from 0) | differ |
| Mask (2026) | telework, not AI, predicts lower entry pay | robustness 10 moves H3 from +0.009 to +0.003 | agree for H3; differ for H2 |
| Atkinson and Yamco; Massenkoff and McCrory | exposed young employment share down; job-finding into exposed occupations about −14% | S3 employment −0.063; entries −0.021 [−0.077, +0.034] | agree in sign for employment; entries not comparable in level (per-sd vs group contrast), sign agrees, interval includes 0 |
| Fairlie and Wu | no relative rise in recent-graduate unemployment | overall 22–25 employment rate at its 2019 level | agree (consistent with reallocation) |
| Palladino et al. (France) | hires of 21–29 in the top quintile −28% vs −8% | H1 +0.008 | differ in the sign of the point estimate; not comparable in level |
| Kharazian, Simon and Stevens | entry-level headcount +12% at high AI spenders | H1 +0.008 | sign agrees, interval includes 0; not comparable (firm spending) |
| Bhatta (2026) | no shift in developers' CPS age composition | S1 ACS employment +0.066 [−0.234, +0.367] | 0 inside our interval; the row's condition (inside ±0.10) is not met, so inconclusive |
| Pérez Padauy (2026) | over-50 share of hires up in exposed occupations | S6 QWI senior hires +0.018 to +0.083 in Q3–Q5, intervals include 0 | sign agrees; not comparable (age band) |
| Iscenko and Curto Millet; Audoly, Guerin and Topa; Frank et al. | exposed work turned before ChatGPT | H1 pre-period gradient rising through 2015–2019; H2, H3 flat before | not comparable (postings); H1's pre-period movement is reported with it |

## The run, and what the record lacks

**Deviation 1 (logged before the run; docs/decisions.md, 2026-11-09, "Paper 4 post-freeze
deviation 1, 2014 ACS outcome types").** The first real launch (06:45 PT) grew to 94.5 GB because
the 2014 ACS extract stores WAGP and WKHP as text (text × integer repeats the string); it was
stopped at 06:51 before any estimate. The in-process watchdog (`p4_dryrun.start_mem_watchdog`,
SIGTERM below 40 GB MemAvailable) did not fire: the main thread held the interpreter lock inside
one long C call, so the watchdog thread never ran. The author approved a loader fix
(`p4_load.numeric_outcomes`: text outcome columns to numbers, blank to missing, any other text
raises) and a runner change that accepts a diff from the tag only if its sha256 is logged (commit
6c0559a; diff sha256 b19cb4ac…5203, recomputed and matching). The 2014 ACS enters only
robustness 7a of H2 and H3 (pre window from 2012) and the 2014 employment rate; the main
estimates, the placebo windows (2010–2013 against 2015–2017) and M1 do not use it.

**Protection of the run.** A second launch (07:18) under a kernel cap (`systemd-run --user
--scope`, MemoryMax=50G, MemorySwapMax=0) with an outside RSS guard (SIGABRT above 45 GB RSS or
below 42 GB MemAvailable) was stopped by the guard at 07:23 and its traceback located the cause.
The third launch (07:42), after the fix, ran to the end under the same cap and guard; the guard
never fired (peak RSS 31.9 GiB, lowest MemAvailable 59 GiB). The paper's methods will state that
the in-process watchdog cannot interrupt a C call and that an outside guard is needed.

**Warnings in the log ("divide by zero encountered in log").** 621 during the H1 robustness stage
and 3 during the H2 robustness stage, all from one line,
`p4_estimators.rate_sensitivity`: `np.log(g[1]) - np.log(g[0])`, the national junior–senior log
hires gap of step 1 of the rate control (robustness 9). A read-only check of the inputs (no
estimate) found 15 unit-quarters with zero national senior hires and 23 with zero junior hires in
2005Q1–2019Q4, all in two bridged units: NAICS 4821 rail transportation (27 of its 60 quarters)
and 4869 other pipeline transportation (2 of 60); 20 gaps are ±∞ and 9 are NaN (both zero). The
next line keeps only finite gaps (`s[np.isfinite(s.g)]`), so those quarters are dropped from that
unit's step-1 regression and no −∞ or NaN reaches ρ̂, ρ̃ or any estimate (both units keep at least
33 quarters; no unit falls back to a zero coefficient). The count of 624 is of the size expected
from step 1 being refitted on every pairs-bootstrap resample that contains one of the two units
(H1: 199 draws × two versions, the split-half version fitting step 1 three times; about 87% of
resamples contain one of them) plus the three step-1 fits of H2's row 9.
Section 6.5 does not say how a zero national count enters the log gap, so the dropping is an
unspecified handling choice, confined to the descriptive robustness 9 of H1 and H2 and to two
low-exposure units (E = −0.37 and −0.24). `findings.yaml` contains no null, NaN or error entry
(the writer turns non-finite numbers into null, and there are none).

**Present and complete.** Every estimand of sections 2 and 6–11 is in the record: H2, H3 with Holm;
H1, S1 (ACS employment), S2 with BH; S1 (QWI) descriptive; the event studies, pre-tests,
Rambachan–Roth intervals and gates of H1–H3; robustness rows 1–18 where they apply; the placebos;
the exposure measures with their BH family; S3–S6 with their BH families; the magnitudes, the
employment rate, the lifetime illustration and M1. No stage reported an error.

**Not in the record (the frozen code does not compute them; nothing was added):**
1. Missing jobs and pay **by group** (section 11, "who loses"; figure 7): only the S5
   coefficients are stored.
2. S6 levels for **pay** (section 4 says "for every H"; S6 covers QWI hires and ACS employment).
3. The S1 **placebo draws**: only five quantiles are stored, so figure 6's quantile dotplot is
   drawn as quantile ranges.
4. A **total band** for M1 (bands are by major group).
5. The two **exploratory** items of section 10 (the US timing test after Lodefalk et al. and the
   QWI event study with 2022Q2–Q4 quarter by quarter) and the other exploratory splits: not run;
   not run (author decision 2026-11-09: none of items 1–5 is run post-freeze; each is reported
   as "not computed by the frozen run").
6. Labels for S1 (ACS pay): it is in no family, so it has none.

**Notes on how the frozen code reads the preregistration** (not changed, reported): the measures
family of section 7 includes the two placebo treatments (21 tests); S2's label uses its wild p with
its CR1 90% interval; *detected* takes precedence over *no difference of practical size* (H3).

## Figures (post-freeze presentation, prereg. section 14)

Drawn after the run from `findings.yaml` only (`analysis/figures/make_inputs.py` writes tidy CSVs
to `figures/data/`, `analysis/figures/make_figures.R` draws them with `R/figures/theme_ailabor.R`;
no estimation). Intervals: 50/90/95% where the record stores an se (the method checked against
the stored 90/95% endpoints), 90/95% only for the inverted intervals of record (H1, H2, S1) and M1.
Grey shading: ±Δ from section 2.

1. Junior hires event study (H1):

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../figures/p4_es_h1-dark.png">
  <img alt="H1 quarterly event study: the gradient rises from −0.07 in 2015 to 0 in 2019 and sits 0 to 0.05 below 2019 after 2022" src="../figures/p4_es_h1-light.png" width="800">
</picture>

2. Junior employment and pay event studies (H2, H3):

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../figures/p4_es_h2_h3-dark.png">
  <img alt="H2 yearly event study flat before 2019 and −0.032, −0.055 in 2023–24; H3 flat before and +0.010, +0.006 after" src="../figures/p4_es_h2_h3-light.png" width="800">
</picture>

3. Levels by exposure quintile (S6):

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../figures/p4_levels_quintiles-dark.png">
  <img alt="S6: ACS senior employment rises 0.13–0.21 in exposure quintiles 3–5 while junior employment is flat; QWI hires show no pattern" src="../figures/p4_levels_quintiles-light.png" width="800">
</picture>

4. All estimates against their margins:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../figures/p4_estimates-dark.png">
  <img alt="Coefficient plot: H2 and H3 detected, H1, S1 and S2 inconclusive, against their margins" src="../figures/p4_estimates-light.png" width="800">
</picture>

5. Robustness and exposure measures, H1, H2, H3:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../figures/p4_robustness_h1-dark.png">
  <img alt="H1 robustness ladder" src="../figures/p4_robustness_h1-light.png" width="800">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../figures/p4_robustness_h2-dark.png">
  <img alt="H2 robustness ladder" src="../figures/p4_robustness_h2-light.png" width="800">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../figures/p4_robustness_h3-dark.png">
  <img alt="H3 robustness ladder" src="../figures/p4_robustness_h3-light.png" width="800">
</picture>

6. Software group against its placebo groups (S1):

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../figures/p4_s1_placebo-dark.png">
  <img alt="S1: the software statistic lies inside the placebo distribution for QWI hires, ACS employment and ACS pay" src="../figures/p4_s1_placebo-light.png" width="800">
</picture>

7. Who loses (S5 coefficients; jobs and pay by group are not in the record):

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../figures/p4_s5_groups-dark.png">
  <img alt="S5: H2 and H3 by education, sex, race and origin, nativity" src="../figures/p4_s5_groups-light.png" width="800">
</picture>

8. Pipeline projection (M1):

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../figures/p4_m1_projection-dark.png">
  <img alt="M1: projected next-stage shortfall by major group in 2032 and 2033, largest in computer, business, management and office occupations" src="../figures/p4_m1_projection-light.png" width="800">
</picture>
