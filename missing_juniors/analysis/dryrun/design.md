# Paper 4 dry run: design note (build and timing; full run 2026-10-31/11-01, results in RESULTS.md)

**Author decisions 2026-10-29 on PR #98 (before the freeze and before any dry-run replication):**
(1) the QWI event-study reference is the four quarters of 2019; (2) the Rambachan–Roth bound
treats the excluded years as unobserved periods, so it scales with elapsed time; (3) the H1 AKM
SE uses the 22 major occupation groups as shocks, with 1/HHI beside it; (4) the pass bands stay
as written and a band counts as missed only beyond 2 Monte Carlo SE; (5) all six implementation
readings below are accepted. They are applied in the code and in
preregistration/p4_missing_juniors.md (sections 6.1, 6.5, 7, 8, 11, 13), and logged in
docs/decisions.md.

Written and committed 2026-10-29 **before any dry-run replication is run**. Implements section 13
of preregistration/p4_missing_juniors.md (approved text, not yet frozen). **Nothing in this PR is
the dry run:** the code is built and tested, and a few replications were run to measure time and
memory (`timing.json`, section 6 below). The full Monte Carlo is scheduled by the author.

## 1. What is simulated, and what is not real

**No Paper 4 data file was downloaded, opened or read, and no real Paper 4 outcome was used.**
The layout check (section 0.1 step 2) has not been done, so every input the preregistration asks
to take from the real layout is **simulated** here (`src/ailabor/analysis/p4_sim.py`), and section
13 must be re-run on the real layout after the layout check, as for Paper 6:

| Real input named in section 13 | Simulated stand-in (assumption, not data) |
|---|---|
| QWI state x NAICS 4-digit cells | 51 states x 300 industries x {22-24, 35-54} x 31 quarters (2015Q1-2019Q4, 2023Q1-2025Q3) = 948,600 cells; lognormal sizes (state sd 0.9, industry sd 1.3, cell sd 0.6), median 25 junior new hires per cell-quarter, senior/junior ratio 2.8 (sd 0.5 by industry) |
| QWI suppression pattern (status-flag counts) | cells with expected count below 2 suppressed with probability 0.7, plus 1% at random: 37,337 cells, 5.6% of junior cells |
| Exposure (Eloundou beta, OEWS weights) | 476 occupations in 22 major groups (group sd 1.2 before scaling), standardised to employment-weighted mean 0, sd 1 |
| OEWS May 2019 staffing shares | Dirichlet(0.08) over major groups per industry; industry exposure sd 0.44 (section 12 assumed 0.4-0.6) |
| ACS OCC2010 x year sample counts | 476 occupations x {22-25, 35-54} x 2015-2019, 2023-2024; median 100 sample juniors per occupation-year (lognormal sd 1.2), seniors 5x; 1% sample, PWGTP lognormal (sd 0.4) |
| ACS replicate weights | ACS factors 1 + 2<sup>−3/2</sup>(a + b), a, b Rademacher (values 0.29, 1, 1.71): per person for H3; for H2 cell counts the replicate total drawn as N + N(0, Σw²/4) per cell |
| J2J state x sector cells | 51 states x 20 sectors x {25-34, 35-54} x 31 quarters |
| 2-year Treasury yield | a stylised path (not FRED data): about 4.3% 2005-2007, falling to 0.3% by 2009, flat 1.5 in 2015-2019 and 4.3 after 2023, so check 4 has a clean truth |

**Noise assumptions (they set every MDE).** H1: unabsorbed industry x age x year shocks sd 0.07
(common to all states, so they cluster by industry), industry x age x quarter sd 0.03, cell sd
0.05, plus negative-binomial counts. H2: unabsorbed occupation x age x year shocks sd 0.085,
which gives a pre-post change in the junior-senior gap with sd 0.10 (section 12's "true shocks of
sd 0.10"), plus ACS sampling. H3: occupation x age x year wage shocks sd 0.03, person log-wage
noise sd 0.5. S2: sector x age x year sd 0.05. None of these is estimated from data; like Paper 6,
**the MDEs rest on these assumed variances** and are re-measured on the real layout.

**Reading of "overdispersion φ ∈ {1, 3}" (accepted 2026-10-29).** Counts are gamma-Poisson with
variance φ × mean (φ = 1 is Poisson).

## 2. Estimators (all on simulated data; tests in section 5)

Code: `src/ailabor/analysis/p4_estimators.py`, `p4_dryrun.py`, `src/ailabor/build/p4_samples.py`,
`R/p4_honestdid.R`.

- **H1, H2 (PPML):** pyfixest `fepois` with the preregistered three-way effects and CR1 by industry
  (H1) or occupation (H2); 90/95% intervals from pyfixest's reference distribution.
- **H3 (person WLS, CR3):** `NestedFEWLS`. Occupation x age and occupation x year are nested in the
  occupation clusters, so they are partialled out and the leave-one-occupation-out estimates
  follow exactly from the partialled data; the CR3 equals pyfixest's CRV3 (test; scaling
  G/(G − 1)(N − 1)/(N − k − 1) on the jackknife sum, accepted 2026-10-29), and the jackknife sum
  equals R fixest refitted once per occupation (cross-check; clubSandwich's CR3 is singular with
  cluster-nested effects). Age x year x education, sex, race/Hispanic origin
  and state enter as dummies. Weighted by PWGTP; the unweighted estimate is computed in the same
  replication (robustness 14).
- **SDR replicate SEs (section 7):** H2 refits PPML on each of 80 replicate counts; H3 uses exact
  replicate operators (β<sub>r</sub> = c<sub>r</sub>′y for a fixed person file, built once per layout and cached).
- **Randomisation inference (section 7, 999 draws):** permutation of exposure across industries
  (H1) or occupations (H2, H3). **Implementation choice (accepted 2026-10-29):** the statistic is the
  one-step score estimate b(E) = Σ<sub>u</sub> E<sub>u</sub> s<sub>u</sub> / Σ<sub>u</sub> E<sub>u</sub>² h<sub>u</sub> from one restricted fit
  (β = 0); s_u is the exact score of unit u, h_u its within-unit information. Any statistic
  gives an exact test under the sharp null; this one needs one restricted fit instead of 999
  refits (999 PPML refits of H1 would take about 2 hours per replication). The one-step estimate
  is within one CR1 standard error of the PPML estimate in the H1 test and within 0.01 for the
  S1 group estimate (its information term ignores the effects that cross units). Test inversion (`ri_invert`) is implemented and
  tested for H3; for PPML it needs one restricted fit per grid point.
- **S1:** the same one-step statistic summed over the software group against 999 random placebo
  groups of the same size from the pool (occupations, or industries, whose 2019 junior employment
  exceeds the group's median member); the group's own PPML estimate is fitted beside it (ACS).
  The QWI S1 test (two simulated software industries) uses the H1 restricted fit.
- **S2:** restricted wild **score** bootstrap (Kline-Santos 2012) with Webb six-point weights over
  the about 20 sector clusters, 999 draws. **Implementation choice:** section 7 names the "wild
  cluster restricted bootstrap"; for PPML there is no WCR in pyfixest or fwildclusterboot, and
  the score bootstrap is its PPML analogue (accepted 2026-10-29).
- **Event studies and the gate (section 8):** event dummies, joint Wald test F(k, G - 1) with the
  cluster-robust vcov, Rambachan-Roth relative magnitudes (R HonestDiD, M̄ 0.5, 1, 2; target =
  average post coefficient), gate = descriptive if Wald p < 0.05 and the M̄ = 1 interval
  contains 0. The excluded years (ACS 2020–2022: 3; QWI 2020Q1–2022Q4: 12) enter the bound as
  unobserved post periods (coefficient 0, variance 10⁴ times the largest estimated one,
  uncorrelated, weight 0 in the target), so the bound scales with elapsed time (decision 2;
  `R/p4_honestdid.R`, test `tests/estimators/test_p4_rm_gap.py`: a planted linear trend through
  the gap is covered at M̄ = 1 in at least 90% of 30 draws with the gap and in at most 50% without).
  **Finding (decided 2026-10-29: all of 2019 is the reference):** with cell x age x calendar-quarter
  effects, the QWI event study is not identified with one reference quarter (2019Q4): the dummies
  of each calendar quarter sum to a term those effects absorb, so three dummies are collinear and
  pyfixest silently drops three post-period quarters (test
  `test_event_study_needs_a_reference_year`). The code uses all four quarters of 2019 as the
  reference set (approved). The ACS yearly event studies are unaffected (reference 2019).
- **Generated regressor (robustness 9, check 4):** step 1 per industry: OLS of the national
  junior-senior log hires gap on the 2-year yield and calendar-quarter dummies, 2005Q1-2019Q4
  (no trend term; accepted 2026-10-29); step 2: H1 with ρ̂ × Post × J added; pairs
  bootstrap over industries refitting both steps (duplicated industries become new units).
  Occupation analogue for H2 = 2019 industry mix x ρ̂.
- **Shift-share diagnostics (section 6.1):** 1/HHI of shock weights; AKM SE (Python, checked
  against R ShiftShareSE). AKM needs more units than shocks (full column rank of the share
  matrix); H1 has about 300 industries and 476 occupation shocks, so the occupation-level AKM is
  not identified. **Decision 3:** `akm_major_groups` uses the 22 major groups as shocks on the
  linear form of H1 (`h1_industry_change`: industry-level pre-to-post change in the log
  junior–senior gap of national hires on E<sub>i</sub>), with the effective number of group shocks
  (1/HHI) beside it; tested for coverage on simulated data and against ShiftShareSE.
- **Magnitudes and M1 (section 11):** missing jobs, hires and wage bill with intervals from the
  coefficient's interval; lifetime PV (loss in year t = L(10 − t)/9 for t = 1, …, 10, discounted
  to year 1 at 3%; accepted 2026-10-29); M1 with π from 2010 and 2019 and the band crossing β's interval
  with π's SDR uncertainty.
- **Labels and multiplicity:** Holm (H2, H3), BH (secondary families), section 2 labels.

## 3. Checks, scenarios, replications, seeds and pass criteria (fixed now)

Every replication file is `data/interim/p4/dryrun/mc_<part>_<scenario>_s<seed>[...].parquet` in
the main checkout (not committed). The random stream of a job is
`default_rng([seed, scenario index, part index, 10φ, 10⁴ pretrend])`, so every cell below has
its own stream. Scenarios: null (0), plus (+Δ), minus (−Δ), plus2 (+2Δ), minus2
(−2Δ). Δ: H1 0.045, H2 0.045, H3 0.03, S1 0.10, S2 0.045 (section 2).

| Check (section 13) | Part | Scenarios | Reps per cell | Seeds | Pass criteria (numeric; every band read with the 2-MCSE rule of decision 4) |
|---|---|---|---|---|---|
| 1. H1 PPML | `h1` | 5 × φ ∈ {1, 3} = 10 cells | 200 | 4101 (φ = 1), 4103 (φ = 3) | in every cell: abs(bias) ≤ 2.576 × MCSE of the mean; 95% coverage in [0.93, 0.97]; randomisation-test rejection at 5% in [0.04, 0.06] in both null cells. MDE (80% power, 5% two-sided) = 2.80 × mean CR1 SE at β = 0 (also with the MC sd); power at Δ = rejection rate over the ±Δ cells |
| 2. H2 PPML | `h2` | 5 | 500 | 4201 | as check 1 (one null cell); SDR SE computed in every replication and its ratio to the cluster SE reported (ES: the cluster SE should be at least the SDR SE) |
| 2. H3 WLS | `h3` | 5 | 500 | 4301 | as check 2; unweighted and RIF-median estimates recorded in the same replications |
| 3. Event study, gate, Rambachan-Roth | `h1es` (φ = 1), `h2es`, `h3es` | β = 0 with planted linear pre-trend λ ∈ {0, 1} × Δ per year (H1: per year, applied quarterly); CLI `--pretrend 0` and `--pretrend 1` | 200 (H1), 500 (H2, H3) | 4401, 4402, 4403 | the gate's logic is exact (unit test); the M̄ = 1 interval covers the true average post effect (0) in at least 93% of replications in both λ cells; M̄ = 0.5 and 2 coverage, the Wald rejection rate and the share worded "descriptive" are reported |
| 4. Generated regressor | `rate` (national sums, 300 industries) | β ∈ {0, −Δ}, φ = 1 | 200 | 4501 | 95% coverage of the bootstrap-SE interval in [0.93, 0.97] in both cells; bootstrap SE / MC sd of β̂ and percentile-interval coverage reported; B = 199 |
| 5. S1 randomisation | `s1` (ACS) | β<sub>S1</sub> ∈ {0, ±Δ<sub>S1</sub>, ±2Δ<sub>S1</sub>}, β<sub>2</sub> = 0 | 500 | 4601 | rejection at 5% in [0.04, 0.06] at 0; power curve recorded. QWI S1: size from the H1 null cells (same band) |
| 5. S2 wild bootstrap | `s2` | 5 | 500 | 4701 | rejection at 5% in [0.04, 0.06] at 0; power curve recorded |
| 6. Magnitudes and M1 | tests | toy panel | - | - | exact equality with hand-computed values (`tests/estimators/test_p4_magnitudes.py`; passes) |
| 7. Shape check | - | - | - | - | **not runnable:** needs the layout check |
| Section 15 looks | `looks` | β = 0 | 40 | 15 | none (numbers for section 15: SE of a look alone and pooled, relative to the first run) |

Why these settings: section 13 fixes 200 replications (H1) and 500 (H2, H3) and the effect grid;
for checks 3-5 it fixes none, so 500 is used where a replication is cheap and 200 where it is not
(H1 event study, check 4). The section 13 rule "if one fit takes over 60 s, H1's replications drop
to 100" is not triggered (one H1 fit takes about 4 s here).

**Operating characteristics of the criteria (stated before any run).** For an exactly valid
procedure, the chance of landing inside a band by Monte Carlo error alone is:

| Band | 200 reps | 500 reps |
|---|---|---|
| 95% coverage in [0.93, 0.97] | 0.86 | 0.97 |
| size in [0.04, 0.06] | 0.58 | 0.74 |

So with 10 H1 cells at 200 replications, a perfect estimator lands inside all ten coverage bands
with probability about 0.22, and inside both null-cell size bands with about 0.34. **Decision 4
(2026-10-29, fixed before the run):** the bands and replications stay as written; a band counts
as missed only if the estimated rate lies more than 2 Monte Carlo SE outside it, the MCSE taken
at the nominal rate, √(π₀(1 − π₀)/R) (`p4_dryrun.in_band`): at 200 replications the coverage
band becomes [0.899, 1.001] and the size band [0.009, 0.091]; at 500, [0.910, 0.989] and
[0.020, 0.080]. The strict reading (inside the band as written) is reported beside it.

## 4. Planned analyses: code and tests

| Preregistered analysis | Code | Test |
|---|---|---|
| H1 PPML triple difference (6.1) | `est.ppml`, `p4_dryrun.h1_rep` | `test_p4_ppml_ddd::test_h1_recovers_beta`; crosscheck `test_h1_fepois_against_fixest` |
| H1 event study (6.1, 8) | `est.event_columns` (2019 reference year), `est.ppml`, `est.wald_pre` | `test_event_study_needs_a_reference_year`, `test_wald_pre` |
| H2 PPML (6.2) and event study | `est.ppml`, `h2_rep` | `test_h2_recovers_beta`, `test_event_study_recovers_planted_pretrend` |
| H3 WLS with CR3, weighted and unweighted (6.3, 7, rob. 14) | `est.NestedFEWLS`, `est.h3_design`, `h3_rep` | `test_p4_wage_gap`; crosscheck `test_h3_cv3_against_clubsandwich` |
| SDR replicate SEs (7) | `est.sdr_se`, `est.sdr_factors`, `operator_rows`, `h2_rep` | `test_sdr`, `test_sdr_operator_matches_refit` |
| Randomisation p-values, 999 draws (7) | `est.onestep_units`, `est.ri_permutation`, `est.ri_invert`, `est.ppml_restricted` | `test_p4_randinf`, `test_restricted_fit_solves_fe_equations`, `test_score_is_exact_at_the_estimate`, `test_onestep_close_to_estimate` |
| Pre-trend Wald, Rambachan-Roth with the gap as unobserved periods, gate (8) | `est.wald_pre`, `est.rm_intervals` + `R/p4_honestdid.R`, `est.pretrend_gate` | `test_pretrend_gate`, `test_p4_rm_gap`; crosscheck `test_honestdid_script_nests` |
| Holm, BH, labels (2, 7) | `est.holm`, `est.bh`, `est.decide` | `test_holm_and_bh_match_statsmodels`, `test_decide_labels` |
| S1 software group (6.4) | `est.ri_group`, `h2_rep(s1_fit)`, `h1_rep` (QWI) | `test_s1_group_test_size`, `test_s1_onestep_matches_refit` |
| S2 ladder, wild bootstrap (7) | `est.score_wild_bootstrap`, `s2_rep` | `test_s2_wild_score_size`, `test_s2_wild_score_power`, `test_webb_weights` |
| Rate sensitivity (6.5, rob. 9) | `est.rate_sensitivity`, `two_step_fit`, `two_step_bootstrap`, `occupation_rate_sensitivity` | `test_p4_generated_rate` |
| Binned level effects, S6 levels (5, 10) | `est.weighted_quantile_bins`, `est.bin_columns` | `test_binned_level_effects`, `test_quantile_bins` |
| Median gap (rob. 13) | `est.rif_quantile` | `test_rif_median` |
| Wu's split (rob. 18) | `est.ppml(offset=)` | `test_offset_gives_rate` |
| Leave-one-sector-out (rob. 16) | `est.leave_one_out` | `test_leave_one_out` |
| National sums (rob. 3) | `est.national_fe` | used in `test_p4_generated_rate` |
| Balanced panel (rob. 2), QWI bands, flags, NAICS bridge | `p4_samples.qwi_cells`, `naics_bridge`, `never_suppressed` | `tests/unit/test_p4_qwi_cells.py` |
| ACS samples, WKW/WKWN, ADJINC, OCC2010 (3.2, rob. 6) | `p4_samples.acs_*`, `map_occ2010`, `potential_experience`, `cell_counts` | `tests/unit/test_p4_acs_sample.py` |
| Industry exposure, 1/HHI, AKM with major-group shocks (3.2, 6.1) | `est.industry_exposure`, `shock_effective_n`, `akm_se`, `group_shares`, `h1_industry_change`, `akm_major_groups` | `tests/unit/test_p4_industry_exposure.py`, `test_p4_shiftshare.py`; crosschecks `test_akm_against_shiftsharese`, `test_akm_major_groups_against_shiftsharese` |
| Magnitudes, lifetime PV, M1 and its band (11) | `est.missing_jobs`, `wage_bill`, `magnitude_interval`, `lifetime_pv`, `pipeline_m1`, `m1_band` | `test_p4_magnitudes` (check 6) |
| Dry-run summary, MDE, power, check 3 | `p4_dryrun.mc_summary`, `pass_checks`, `rm_chunk` (command `rm`, chunked over cores), `rm_summary`, `summarize` | `test_mc_summary_and_pass_checks` |
| Section 15 expected tightening | `p4_dryrun.looks` | timed only |

Robustness checks 1, 4, 5, 7, 8, 11, 12, 15 and 17 and the placebo date, age and treatments
(section 8) are the same estimators on other windows, bands, outcomes or exposure measures; they
need loaders, not new estimators.

**Still without code (listed for the author):**
1. Real-data loaders and ingest for QWI, J2J, ACS PUMS, CPS monthly, OEWS May 2019, FRED (DGS2,
   CPI) and Dingel-Neiman; `config/p4_prereg.yaml`; the guarded runner `ailabor.analysis.p4_run`;
   the findings.yaml writer. Section 0.1 requires the loaders before the tag.
2. **S3 (CPS monthly):** the quarterly employment event study can reuse the H2 code, but the
   monthly entry-flow (non-employment to employment in exposed occupations) regression is not
   specified in enough detail to code (unit, exposure of the destination, estimator).
3. **S4 and S5** subgroup runs (firm age and size, sex, region; education, race, nativity): same
   estimators on subsets plus BH; the subset loaders do not exist yet.
4. The overall employment rate of 22-25s shown beside H2 (section 11): descriptive, not coded.
5. The section 14 figures (presentation; R scripts not written).
6. Check 7 (shape check) and the real-layout re-run of checks 1-5 (need the layout check).

## 5. Tests run in this PR

All Paper 4 tests pass on core 17 (simulated data only): tests/unit/test_p4_*.py,
tests/estimators/test_p4_*.py and tests/crosscheck/test_p4_fixest.py (R fixest, ShiftShareSE,
HonestDiD). The cross-check found that clubSandwich's CR3 is singular when fixed effects are nested
in the clusters (occupation x age, occupation x year), so the R reference for the H3 jackknife is
fixest refitted once per occupation; it agrees with `NestedFEWLS` to 1e-5.

## 6. Run time and memory (measured on core 17; projection for the full dry run)

Measured 2026-10-29 on **core 17 only** (one of the machine's fast Cortex-X925 cores), one thread,
with the idle-core and memory checks in code (`timing.json`; logs in
`~/ai-labor-program/logs/p4_dryrun_*`). Only timing replications were run (2-3 per part, at
planted values), never a dry-run cell.

| Part | Seconds per replication | Setup | Peak memory per worker | Cells x reps | Core-hours |
|---|---|---|---|---|---|
| `h1` (fit 3.7 s + restricted fit and both RI tests 3.3 s) | 7.0 | - | 1.7 GB | 10 × 200 | 3.9 |
| `h1es` (event study, 27 coefficients) | 19.2 | - | 3.4 GB | 2 × 200 | 2.1 |
| Rambachan-Roth, H1 (R HonestDiD, 16 pre + 12 unobserved + 11 post, 3 M̄) | 203 (83 before decision 2) | - | small (R) | 400 | 22.6 |
| `h2` (with 80 SDR refits, 2.4 s) | 2.64 | - | 1.2 GB | 5 × 500 | 1.8 |
| `h2es` + Rambachan-Roth (14.4 s with the gap) | 0.18 + 14.4 | - | 1.2 GB | 2 × 500 | 4.0 |
| `h3` (CR3, SDR, unweighted, RIF, RI) | 1.96 | 56 s per job; 38 min once (`prepare`, SDR cache) | 11.2 GB (14.2 GB in `prepare`) | 5 × 500 | 2.1 |
| `h3es` + Rambachan-Roth (14.4 s, as H2) | 0.90 + 14.4 | 62 s per job | 12.2 GB | 2 × 500 | 4.3 |
| `s1` | 0.17 | - | 1.2 GB | 5 × 500 | 0.1 |
| `s2` | 0.42 | - | 1.2 GB | 5 × 500 | 0.3 |
| `rate` (B = 199) | 16.0 | - | 1.0 GB | 2 × 200 | 1.8 |
| `looks` | about 20 | about 75 s | 16.8 GB | 40 | 0.2 |

**Projection for the full dry run (re-timed 2026-10-29 after decision 2): about 43 core-hours;
about 7.9 hours wall on 6 cores** (fast cores; +10% for imbalance), provided the H1
Rambachan-Roth batch (22.6 core-hours, the largest single item) is split into at least 6 chunks
(about 3.8 h each); unsplit it alone takes 22.6 h. Before decision 2 the projection was 26
core-hours and 4.8 h. Slow Cortex-A725
cores were not measured (core 17 only was allowed) and will be slower. **Peak memory:** H1, H2,
S1, S2 and check 4 need under 3.5 GB per worker; the H3 parts 11-12 GB, `looks` 17 GB and
`prepare` 14 GB. Rule for the scheduled run: `prepare` first, alone; then at most two of
{`h3`, `h3es`, `looks`} at once (worst case about 47 GB for 6 workers, typical about 32 GB),
which keeps MemAvailable above 40 GB on this machine (about 90 GB available when measured).
Section 13 estimated 10-55 core-hours; the H1 fit is about 4 s (under the 60 s that would cut H1 to
100 replications).

**Seen in the timing replications (single draws at planted values; not results):** the H1
relative-magnitudes interval at M̄ = 1 was [-0.64, 0.64] with a planted pre-trend, symmetric
and possibly at the edge of HonestDiD's default grid (the dry run should record grid-edge hits,
as Paper 6 did for conformal sets); for H2 with a planted linear pre-trend of Δ per year and
no effect, the M̄ = 1 interval was [0.046, 0.375] and excluded the truth (0). This is the
expected consequence of the excluded years 2020-2022: HonestDiD treats the event-study
coefficients as consecutive, so the step from 2019 to 2023 (four years of trend) is compared with
one-year pre-period steps. **Decided 2026-10-29:** the gap years now enter as unobserved periods
(section 2); the simulated test shows the planted linear trend covered at M̄ = 1. Re-timed: the
three inserted (ACS) or twelve (QWI) periods change the per-replication HonestDiD time as shown in
`timing.json` (`rm_*_gap`). In the same re-timing replication the H2 M̄ = 1 interval with the
gap was [−0.26, 0.47] and covered the truth. **Open observation:** the H1 intervals were ±0.637 at
every M̄, before and after the change, which looks like the edge of HonestDiD's default grid; the
dry run's summary should count such edge hits (the reported interval is then a lower bound on
the true width), as Paper 6 did for its conformal sets. Done: `R/p4_honestdid.R` now passes
HonestDiD's default grid (±20 sd of the target) explicitly and marks intervals that reach it
(`edge`); `rm_summary` reports the share of edge hits per M̄. No setting changed.

## 7. Compute rules for the scheduled run

Order: `prepare` (alone), then the `mc` jobs (one per cell, `--seed` as in section 3), the `rm`
chunks for the three event-study parts (H1 in at least 6 chunks), `looks`, then `summarize`.

Cores chosen by the author (6 workers, one per core, `taskset`); before each job the driver
checks in code that at least 3 cores stay idle machine-wide and MemAvailable is at least 40 GB,
and a watchdog stops the job if MemAvailable falls below 40 GB; single-threaded BLAS and numba;
tmux; logs in `~/ai-labor-program/logs/`.

## 8. Author decisions 2026-11-01 on the dry run: re-check design (fixed before any re-check run)

The author decided the five open items of the dry run on 2026-11-01 (PR #124, last comment).
This section fixes how each is implemented and re-checked, and every pass/fail rule, **before any
re-check is run**. Simulated data only; Paper 4 is not frozen. The criteria are the original plan's
(section 3 above, decision 4's 2-MCSE rule, the strict reading beside) or the author's; none is
changed after a result. Code: `src/ailabor/analysis/p4_fix.py` (re-checks), the new estimators
in `p4_estimators.py` (`score_wild_wald`, `partial_out_on`, `matched_pools`, `ri_group_matched`,
`calibrate_rho`, `rate_sensitivity(return_se=True)`, `two_step_bootstrap(calibrate, picks)`), the
`mode` and `grid` arguments of `R/p4_honestdid.R`; tests `tests/estimators/test_p4_fixes.py` and
the HonestDiD cross-check in `tests/crosscheck/test_p4_fixest.py`.

**Same draws.** Item 1 reads the stored event-study coefficients and covariances of check 3
(`mc_*es*.es.parquet`). Items 2-4 replay the first run's random streams (same `default_rng` key,
the same calls in the same order: the outcome draw, then the randomisation draws), so replication
r has the identical simulated outcome; every replayed job checks that it reproduces a stored
first-run number (`verify_*`, expected 0). New random numbers (bootstrap weights, matched placebo
groups) come from separate streams keyed by replication with the suffix 20261101.

### 8.1 Item 1: Rambachan-Roth across the 2020-2022 gap

Variants (author decision): **(a) "zero"**: the excluded periods stay inserted (ACS 3, QWI 12)
but without the variance inflation: coefficient 0 and variance 0, so HonestDiD's free post-period
nuisance parameters absorb them and the trend in each gap period is bounded only by the
relative-magnitudes restriction. **(b) "step"**: no inserted periods; the step from the reference
to the first observed post period is one step bounded by M̄ × (n_gap + 1) (ACS 4, QWI 13
elapsed quarters), every later post step by M̄; the constraint matrix is HonestDiD's with a
per-step bound, passed to HonestDiD's own C-LF routine (reproduces HonestDiD exactly with no gap;
cross-check).

**Grid (found before the comparison, on synthetic event studies, not on the dry-run draws).** In a
probe with a planted linear trend of 0.045 a year and coefficient sd 0.01 (ACS shape), both
variants and the first run's treatment reach the edge of HonestDiD's default grid, ±20 sd of the
target centred on 0: the relative-magnitudes identified set with the gap spans about
avg(β<sub>post</sub>) ± M̄ × (n_gap + (n<sub>post</sub> + 1)/2) × (largest pre step), wider
than that grid. Without a pre-trend, (a) and (b) are bounded and the first run's inflated
treatment is not. So the first run's edge hits had two causes: the inflation (no pre-trend) and
the grid (pre-trend). **Fixed now, for both variants and for the real run:** the grid is the union
of HonestDiD's default grid and centre ± (max M̄ × K × (largest |pre step| + 3 × the largest sd of
a pre step) + 20 sd of the target), with centre the average observed post coefficient and
K = n_gap + (n<sub>post</sub> + 1)/2, 1000 points (`grid = "wide"`). It contains the default grid,
so it can only widen a reported interval. Edge hits are still counted.

**Draws.** The six check-3 cells: H1 (200 replications) and H2, H3 (500) × λ ∈ {0, 1}. Both
variants at M̄ = 1 (the primary value). M̄ = 0.5 and 2 are then computed for the chosen variant
only and reported.

**Choice rule (fixed now; author decision: coverage kept, then the tighter bound).**
1. *Coverage kept:* a variant keeps coverage if in **each** of the six cells its M̄ = 1 interval
   covers the true average post effect (0) in at least 93% of replications (check 3's criterion),
   read with decision 4's 2-MCSE rule at the nominal 95% (missed only below 0.899 at 200
   replications, 0.910 at 500); the strict reading is reported beside.
2. *Then the tighter bound:* if both keep coverage, the variant with the smaller median M̄ = 1
   interval width in more of the six cells is chosen; a 3-3 tie is broken by the geometric mean
   over the six cells of the ratio of the two median widths. If only one keeps coverage, it is
   chosen. If neither does, nothing is chosen and the item returns to the author.
3. Reported beside, not part of the rule: coverage, mean width and edge share of both variants,
   and the first run's treatment ("inflate") on the same wide grid for the λ = 0 cells. If the
   chosen variant still reaches the wide grid's edge in more than half of the replications of a
   cell, that is reported (it does not change the choice).

Compute (probe on core 5, synthetic, M̄ = 1): (a) H1 52 s and ACS 4.3 s a replication, (b) 26 s
and 3.2 s. The comparison is 400 × 78 + 2000 × 7.5 s ≈ 12.8 core-hours, about 2.8 h wall on 5
cores; the chosen variant's M̄ = 0.5 and 2 then 9.4 (b) or 16.4 (a) core-hours, 1.9 or 3.3 h.

### 8.2 Item 2: bootstrap-calibrated QWI pre-test

The author chose "a bootstrap-calibrated Wald (Paper 6's decision B)". Paper 6's decision B
(2026-10-28) fixes the calibration but has no code yet: its re-run waits for Paper 6's layout check
and uses the restricted wild cluster bootstrap of its decision A, an OLS method. The PPML analogue
of that bootstrap in Paper 4 is the restricted wild score bootstrap already accepted for S2
(2026-10-29, `score_wild_bootstrap`); it is extended here to the joint null of the 16 pre-period
coefficients (`score_wild_wald`; with one restriction it is identical to S2's, tested).

- Restricted model: the H1 event study with the 16 pre coefficients set to 0 (fixed effects and
  the 11 post dummies free), PPML. Pre regressors partialled on everything free under weights
  μ<sub>0</sub>; industry score sums S<sub>g</sub>; statistic LM = S′(Σ S<sub>g</sub>S<sub>g</sub>′)⁻¹S
  (the score form of the cluster-robust Wald test); Webb weights, 999 draws; p = share of LM* ≥ LM.
- It replaces the asymptotic F(16, G − 1) Wald test in H1's gate (section 8 of the
  preregistration). H2 and H3 keep their Wald tests (the decision covers the QWI pre-test).
- Re-check on the first run's h1es draws (seed 4401, φ 1), replayed: λ = 0 (size) and λ = 1
  (rejection under the planted trend, reported), 200 replications each.
- **Criterion:** size at λ = 0 in the plan's size band 4-6%, read with the 2-MCSE rule
  ([0.009, 0.091] at 200 replications). The author fixed no fallback; a failure is reported and
  returns to the author.

### 8.3 Item 3: check 4 (rate sensitivity)

The first run's numbers already show where the failure is: the bootstrap SE matches the Monte
Carlo sd (0.0146 against 0.0153 at β = 0; 0.0148 against 0.0165 at −Δ), and the estimate is biased
by about −⅓Δ, against −Δ without the control. Protocol, fixed now:

1. *Diagnosis* (no pass/fail), on a **screening stream** (seed 4591, keyed by replication;
   independent of the check's draws): bias; bootstrap SE against the Monte Carlo sd; the bootstrap's
   own bias estimate (mean draw − estimate); the two-step estimate with the **true** ρ (oracle);
   step-1 reliability (slope of ρ on ρ̂; error-variance share).
2. *Candidates, in this order:* **F1** the bootstrap bias correction, β̂ − (mean β* − β̂), with the
   bootstrap SE, from the same draws (expected not to help: a resampled industry brings its own
   ρ̂, so the pairs bootstrap does not reproduce step-1 error); **F2** regression calibration of
   step 1: ρ̂ replaced by E[ρ | ρ̂, E] under a normal linear model (ρ̂ regressed on E across
   industries; reliability λ<sub>u</sub> = s<sub>v</sub>² / (s<sub>v</sub>² + se<sub>u</sub>²) with
   se<sub>u</sub> the step-1 CR1 standard error clustered by calendar year, s<sub>v</sub>² the
   residual variance minus the mean se<sub>u</sub>²), refitted in every bootstrap resample.
3. *Screening:* both on the screening stream with check 4's design (β ∈ {0, −Δ}, 200 replications
   each, B = 199, the same B industry resamples for every candidate) and the **original
   criterion**: 95% bootstrap-SE interval coverage in [0.93, 0.97] in both cells, 2-MCSE rule
   ([0.899, 1.001]).
4. *Confirmation:* the first candidate in the order F1, F2 that passes screening is run **once** on
   the check's own draws (seed 4501, replayed, the first run's bootstrap resamples) and judged by the
   original criterion. If neither passes screening, at most one further candidate F3 may be defined
   from the diagnosis, written into this section and committed before its screening run.
5. **Fallback (author decision):** if no candidate passes the confirmation, the rate sensitivity
   (robustness 9) becomes descriptive: β̂ with and without the control shown, its bootstrap
   interval labelled as failing check 4, no label.

Compute: about 35 s a replication for both candidates (two bootstraps) on a fast core; screening
400 replications ≈ 3.9 core-hours; confirmation the same.

**Screening result (2026-11-02, seed 4591; recorded before F3 is defined).** Neither F1 nor F2
passes. 95% coverage at β = 0 / −Δ: original 0.810 / 0.765; F1 0.795 / 0.760 (the bootstrap's
mean bias estimate is +0.0002, so the correction does nothing, as expected); F2 0.915 / **0.895**
(MCSE 0.020 / 0.022; the band's lower edge is 0.899, so −Δ fails). Bias: original −0.0139 /
−0.0164, F2 −0.0041 / −0.0068, oracle with the true ρ +0.0018 / −0.0003 (MCSE about 0.001).
Bootstrap SE / Monte Carlo sd: original 0.99 / 0.97, F2 0.96 / 0.98. Step-1 reliability (slope of
ρ on ρ̂) 0.67; error share of var(ρ̂) 0.33, of which the year-clustered SEs capture 0.30.

**Diagnosis behind F3 (screening stream only, two-step point estimates without bootstrap, 200
draws per cell).** F2's residual bias is not only its noise level: with the true error variance
in place of the clustered SEs its bias is still −0.0027 / −0.0053, so the per-industry weights from
noisy 15-cluster SEs also mis-shrink. A common reliability estimated from split halves (step 1 on
the odd and on the even calendar years of 2005–2019, whose errors are independent when the
unabsorbed shocks are independent across years) gives bias +0.0026 / −0.0007 (oracle +0.0018 /
−0.0003); its λ is 0.630 / 0.638 against the true 0.643 / 0.639. A leave-one-year-out jackknife
SE overstates the error variance by 30% (CR1 by year understates it by 8%), so it was not taken.

**F3 (defined 2026-11-02, committed before its screening run):** regression calibration with a
common split-half reliability (`calibrate_rho_split`): e, e<sub>a</sub>, e<sub>b</sub> the
residuals of ρ̂ (all years), ρ̂<sub>a</sub> (odd years), ρ̂<sub>b</sub> (even years) on (1, E)
across industries; s<sub>v</sub>² = mean(e<sub>a</sub>e<sub>b</sub>) (floored at 0);
λ = min(s<sub>v</sub>² / (Σe² / (n − 2)), 1); ρ̃ = fit + λ(ρ̂ − fit), refitted in every bootstrap
resample. Its validity rests on step-1 errors independent across calendar years, which the real
QWI need not satisfy (serially correlated errors would overstate λ and leave some attenuation);
that caveat goes with it. **Screening on a fresh stream** (seed 4592, so F3 is not screened on
the draws that suggested it), check 4's design and the original criterion; if it passes, the one
confirmation on seed 4501 (step 4); otherwise the fallback (step 5). No further candidate.

### 8.4 Item 4: S1 size-matched placebo pool

- **Pool:** for each software member, the M = 20 units outside the group nearest to it in log
  2019 junior size (ACS: 2019 junior employment of the occupation; QWI: 2019 junior hires of the
  industry); each placebo group takes one unit from each member's pool, uniformly, no unit twice;
  999 draws; the same one-step group statistic and p-value. M = 20 is fixed now (up to 8,000
  distinct ACS groups of three, 400 QWI groups of two). It replaces "2019 junior employment above the
  software group's median member" (section 6.4 of the preregistration).
- **Re-check** on the first run's draws, replayed and verified: check 5's ACS S1 (seed 4601, five
  scenarios × 500, size at 0 and the power curve); the QWI S1 (H1 null cells, seeds 4101 φ 1 and
  4103 φ 3, 200 each; design.md check 5: "size from the H1 null cells (same band)"; the first run
  did not tabulate it: its sizes, read now from the stored files, are 0.14 and 0.11, also beyond
  the band); the ACS pay S1 (H3 null cells, seed 4301, 500), reported only.
- **Criterion:** size at 0 in 4-6%, 2-MCSE rule ([0.020, 0.080] at 500, [0.009, 0.091] at 200):
  ACS on check 5's null cell, QWI in both null cells.
- **Fallback (author decision):** if a source still fails, S1 from that source becomes descriptive
  (ACS: employment and pay, which share the group and pool; QWI: hires).

Compute: under 1.5 core-hours in all.

### 8.5 Item 5: H1 randomisation test

Accepted and disclosed (author decision): the cluster-robust test stays the test of record for
H1; the randomisation p-value is reported beside it with its measured size from this dry run
(0.035 at φ = 1, 0.005 at φ = 3; conservative). No re-check.

### 8.6 Compute rules for the re-checks

Cores 5-9 only (`taskset`), at most 5 processes; the in-code guard (3 idle cores machine-wide,
MemAvailable ≥ 40 GB) before each job and the memory watchdog; tmux; logs in
`~/ai-labor-program/logs/p4_fix_20261101/`; outputs in `data/interim/p4/fix20261101/`
(gitignored), copied to the main checkout at the end. A single run projected over 6 h wall on 5
cores is not started.

## 9. Author decisions 2026-11-02 (second round): re-check design (fixed before any re-check run)

The author decided the four items of the first round's report on 2026-11-02 (PR #124 comment),
all as recommended. As in section 8: simulated data only, the first run's draws (stored files or
replayed streams, verified against stored numbers), new random numbers from streams keyed by
replication with the suffix 20261101, criteria from the plan with decision 4's 2-MCSE rule (the
strict reading beside), nothing loosened after a result. Code: `p4_fix.py` (`rmannual`, `acspre`,
and the S1 commands now also write the interval), `p4_estimators.py` (`annualize_qwi_es`,
`wls_pretest_scores`, `ri_group_interval`), `R/p4_honestdid.R` (target weights); tests in
`tests/estimators/test_p4_fixes.py` (round 2 block).

### 9.1 Item 1: the descriptive rate comparison (no re-check)

Robustness 9 (descriptive since section 8.3) shows both step-1 versions: the preregistered ρ̂
and F3's calibrated ρ̃ (`two_step_fit(calibrate="split")`), F3 labelled as the less biased one
(in the dry run its bias equalled the true-ρ estimator's), each with its two-step pairs-bootstrap
interval labelled as failing check 4, no label.

### 9.2 Item 2: H1's Rambachan–Roth bound on annual averages

- The 27 quarterly H1 event-study coefficients become 7 yearly means (2015–2018; 2023, 2024 of
  four quarters, 2025 of three), b<sub>A</sub> = Ab, V<sub>A</sub> = AVA′; reference 2019; gap
  2020–2022 = 3 years, so the 2019→2023 step is bounded by M̄ × 4 (variant (b), section 8.1); the
  target stays the average of the 11 quarterly post coefficients (yearly weights 4/11, 4/11, 3/11);
  the wide grid of 8.1 with these weights.
- Draws: the stored H1 event-study files of check 3 (seed 4401, λ ∈ {0, 1}, 200 each); M̄ 0.5, 1
  and 2.
- **Criterion:** check 3's: the M̄ = 1 interval covers the true average post effect (0) in at
  least 93% of replications in both λ cells, 2-MCSE rule (≥ 0.899 at 200). Widths and edge shares
  reported beside the quarterly bound's.
- **Fallback (author):** if it fails, H1's bound is reported as uninformative (the quarterly
  variant-(b) bound shown, labelled so).

### 9.3 Item 3: bootstrap-calibrated H2 and H3 pre-tests

- H2 (PPML): as H1's (section 8.2): restricted fit with the pre-period coefficients (2015–2018)
  at 0 and the post coefficients and fixed effects free, pre regressors partialled under
  μ<sub>0</sub>, occupation score sums, LM statistic, Webb weights, 999 draws.
- H3 (WLS): the same test in its linear form (`wls_pretest_scores`): restricted residual of the
  event-study WLS without the pre columns (nested effects partialled, post columns and controls
  free), pre columns partialled on everything else under the weights, score
  Σ w x̃ r by occupation; Webb weights, 999 draws.
- Draws: the first run's h2es (seed 4402) and h3es (seed 4403) streams replayed, λ ∈ {0, 1}, 500
  each.
- **Criterion:** size at λ = 0 in 4–6%, 2-MCSE rule ([0.020, 0.080] at 500), separately for H2
  and H3; rejection at λ = 1 reported.
- **Fallback (author):** a hypothesis whose test fails keeps its F pre-test, disclosed with its
  dry-run size (H2 0.144, H3 0.114).

### 9.4 Item 4: S1 interval by inverting the matched randomisation test

- For each b0 the sharp null β<sub>S1</sub> = b0 is tested with the shifted one-step statistic
  b<sub>G</sub> − b0 against the matched placebo statistics (999, as section 8.4), which hold no
  group unit and do not move with b0; b0 is kept when p > α. The 95% (90%) interval is
  b<sub>G</sub> ± the 50th (100th) largest |b<sub>placebo</sub>| (`ri_group_interval`). Exact for
  the linear pay model; for PPML it ignores the restricted fit's response to the offset (a
  first-order reading, which the coverage check below tests). The labels of S1 then use this
  interval in place of the group's CR interval.
- Draws: as section 8.4 (replayed; the matched draws are the same, so the p-values reproduce
  section 8.4's): ACS employment five scenarios × 500 (seed 4601), QWI null cells φ 1 and 3 × 200,
  ACS pay null × 500.
- **Criterion:** 95% coverage of the true group effect in 93–97%, 2-MCSE rule: ACS employment in
  each of its five cells ([0.910, 0.989] at 500); QWI in both null cells ([0.899, 1.001] at 200);
  ACS pay reported (it shares the ACS group and pool and follows the ACS employment verdict).
- **Fallback (author):** a source that fails reports S1's p-value only, with no interval-based
  label (ACS: employment and pay; QWI: hires).

### 9.5 Compute

Estimate before running (from the section 8 runs): annual bound about 10 s a replication for three
M̄ values (400: 1.1 core-hours); H2 pre-test about 1 s (1,000: 0.3); H3 about 2 s plus 2 min setup
and 12 GB a process (1,000: 0.6); S1 re-runs 1.1. About 3–4 core-hours, under 1 h wall. Cores 5–9
and 0–1 (the slow Cortex-A725 pair) only, at most 7 processes, at most two H3 processes at once,
the guard and memory watchdog as before; nothing left running.

## 10. Author decision P4-a (2026-11-05): coverage check of the H1/H2 test of record (fixed before the run)

The author made the restricted wild score bootstrap of section 7 (Kline–Santos, Webb six-point
weights, B = 999, clusters = the units: 258 bridged NAICS units for H1, 475 OCC2010 cells for H2)
the test of record for H1 and H2, with intervals that invert it, their coverage checked on the real
layout before the tag. Written 2026-11-07, committed before any replication of this check was run.

- **Interval (`p4_estimators.ppml_wild_record`).** For a null value b0 the PPML restricted fit
  has offset b0 x and every fixed effect free; x is partialled on all fixed effects under the
  restricted means; t(b0) = Σ S<sub>g</sub> / √(Σ S<sub>g</sub>²) from the cluster scores; the
  same B × G weights at every b0. b0 is kept when p(b0) ≥ α, i.e. |t(b0)| ≤ c<sub>α</sub>(b0),
  the ⌈αB⌉-th largest |t*| (the 50th of 999 for 95%, the 100th for 90%). The set is taken to be an
  interval around the PPML estimate (where t = 0), as Paper 3b's inverted interval; each endpoint is
  the root of |t| − c<sub>α</sub> by Brent's method to 10<sup>−5</sup>, bracketed by probes that
  start at the CR1 Wald endpoint and grow by 1.5× out to ±6 CR1 SE (beyond that the side is open
  and reported as such). The test's p is p(0) with the same draws, so the 95% interval excludes 0
  exactly when p < 0.05.
- **Draws.** The real-layout dry run's simulated outcomes, replayed (the outcome is the first
  draw of replication i's stream, as `p4_realdry.mc` and the 2026-11-05 diagnostic `wild_rep`);
  bootstrap weights from the diagnostic's stream, so p(0) must reproduce its p_wild. Cells: H1
  β ∈ {0, +Δ} × φ ∈ {1, 3}, 200 replications each (the diagnostic had no φ = 3, +Δ cell; it is
  added here); H2 β ∈ {0, +Δ}, 500 each. Nothing else is simulated and no setting is chosen by
  the result.
- **Criterion (section 13 as written, 2-MCSE rule):** 95% coverage of the true β in 93–97% in
  every cell: [0.899, 1.001] at R = 200 (H1), [0.910, 0.990] at R = 500 (H2). Size at β = 0 in
  4–6% under the same rule is re-reported (it is the diagnostic's, which passed). Bias is a
  property of the PPML estimate, unchanged and already passed.
- **Reported, no criterion:** 90% coverage with its MCSE (section 13 sets no band for it); power
  at +Δ; open endpoints; the median width relative to the CR1 interval; and, for precision under
  the test of record (section 12 is recomputed under it, author decision P4-a), the MDE
  (z<sub>0.975</sub> + z<sub>0.80</sub>) × the mean effective SE, the effective SE being the 95%
  inverted interval's width / (2 z<sub>0.975</sub>) at β = 0, beside the CR1 version.
- **Shape check of the inverted set (reported):** for every H2 replication and the first 10
  replications of each H1 cell, p(b0) on 41 (H2) or 21 (H1) equally spaced b0 over the estimate ±
  1.5 × the 95% half-width; points where {p ≥ 0.05} disagrees with the interval are counted.
- **Identity checks (must hold; a failure is a code error, fixed and the check re-run):** the
  PPML estimate equals the stored replication's; p(0) equals the diagnostic's p_wild.
- **If a cell fails:** the choice returns to the author (options listed in docs/decisions.md);
  no other interval or setting is tried first.
- **Compute (estimate before the run):** H1 about 20 restricted fits a replication at about
  2.4 s plus the full fit, about 55 s; 800 replications ≈ 12 core-hours plus about 0.4 for the
  shape check; H2 about 2 s a replication with its 41-point check, 1,000 ≈ 0.6 core-hours. Ten
  H1 workers on cores 5–9 and 15–19, H2 on cores 0 and 1, one BLAS thread each, tmux, logs
  logs/p4_wildci_*; MemAvailable ≥ 40 GB guard and watchdog as before; about 1.3 h wall.
