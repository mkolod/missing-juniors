# Paper 4 dry run: results (simulated data only, 2026-10-31/11-01)

*Re-checks after the author's decisions of 2026-11-01 and 2026-11-02: the last two sections.*

Author go-ahead 2026-10-31. Run as built (design.md: parts, scenarios, seeds, replications, pass
criteria and the 2-MCSE band rule of decision 4 unchanged). Every input is the simulated layout of
design.md section 1; no Paper 4 data file was downloaded or opened. Files: `summary.json`
(`p4_dryrun summarize`), `power9.json` (rule 9, `p4_power9`, from the stored replications).

**Run.** 56 jobs from design.md section 7 (`prepare` first, `mc` per cell with its seed, `rm`
for the event studies, `looks`), scheduled one per core on cores 0, 1, 16–19, with at most one
H3-type job (`prepare`, `h3`, `h3es`, `looks`) at a time. The in-code guard ran before each job;
tmux. Scheduler log `~/ai-labor-program/logs/p4_dryrun_sched_20261031.log`, job logs
`~/ai-labor-program/logs/p4_dryrun_20261031/`. 2026-10-31 19:34 to 11-01 04:54: **9.3 h wall;
about 60 core-hours** (projected 43 and 7.9 h). Cores 0 and 1 are the slower Cortex-A725 cores:
jobs placed there ran about 2.5–3× slower (`h1es` 48 s a replication against 19 s probed, and the
H1 Rambachan–Roth chunk on core 0 took 7.2 h against about 2 h on the X925 cores; a diagnostic
re-timing of its replications on fast cores gave 207–233 s each, so no replication was
pathological). The H3 event-study Rambachan–Roth batches were run in 6 chunks
(`rm --chunk i --of 6`) on cores 5–9 and 15 after Paper 7 finished, instead of the scheduler's
single-chunk jobs, which were stopped before writing output. The rows are identical either way
(each chunk is a subset of rows). Peak memory: 12.2 GB (H3 parts), 0.6–3.5 GB for the others. All
Paper 4 tests (70) passed first.

## Checks against the pre-set criteria

A band counts as missed only if the rate is more than 2 MCSE (at the nominal rate) outside it
(decision 4); the strict reading is given beside it.

| Check | Criterion | Result (MCSE) | Verdict |
|---|---|---|---|
| 1 H1 bias (10 cells, 200 reps) | \|bias\| ≤ 2.576 MCSE | all 10 | pass |
| 1 H1 95% coverage | 93–97% (2-MCSE rule: 0.899–1.001) | 0.920–0.975 | pass (strict: 3 of 10 outside) |
| 1 H1 RI size (null cells) | 4–6% (2-MCSE: 0.009–0.091) | φ 1: 0.035 (0.013); φ 3: 0.005 (0.005) | **FAILED** (φ 3; strict: both) |
| 2 H2 bias, coverage, RI size (500 reps) | as check 1 (coverage 0.910–0.989, size 0.020–0.080) | bias all pass; coverage 0.916–0.942; RI size 0.066 (0.011) | pass (strict: coverage 2 of 5 and size outside) |
| 2 H2 SDR vs cluster SE | reported | `summary.json` cells | reported |
| 2 H3 bias, coverage, RI size | as check 1 | coverage 0.932–0.960; RI size 0.060 (0.011) | pass (strict too) |
| 3 event study, gate, Rambachan–Roth | M̄ = 1 interval covers the true 0 in ≥ 93% in both λ cells | 100% in all six cells (H1, H2, H3 × λ 0, 1), **but the interval reached HonestDiD's grid edge (±20 sd) in 97–100% of replications at every M̄**, so the bound is unbounded within the grid and coverage holds by construction | pass as written; **uninformative** (author item 1) |
| 3 reported | Wald pre-test and share worded "descriptive" | no trend (λ 0): Wald rejects H1 0.490 (0.035), H2 0.144 (0.016), H3 0.114 (0.014); λ 1: 1.000 in all three; descriptive share = Wald rejection share in every cell (the M̄ = 1 interval always includes 0). M̄ = 0.5 coverage under the trend: H2 0.778, H3 0.104 | reported (author item 2) |
| 4 rate sensitivity (generated regressor) | 95% bootstrap-SE coverage 93–97% (2-MCSE: 0.899–1.001) in both cells | 0.780 (0.029; β = 0), 0.790 (β = −Δ); bias −0.015 and −0.018 (about −⅓ Δ; MCSE 0.001) | **FAILED** |
| 5 S1 randomisation | size at 0 in 4–6% (2-MCSE: 0.020–0.080) | ACS group RI 0.098 (0.013); the group's own PPML CR interval covers only 0.48–0.54 (CR p rejects 0.516 at 0) | **FAILED** |
| 5 S1, QWI | size from the H1 null cells | `s1q_p_ri` in the H1 files (`summary.json` does not tabulate it) | reported in power9/the files |
| 5 S2 wild score bootstrap | size at 0 in 4–6% (2-MCSE: 0.020–0.080) | 0.064 (0.011) | pass (strict: outside) |
| 6 magnitudes | exact (unit test) | passes | pass |
| 7 shape | real layout | not runnable before the layout check | not run |
| Section 15 looks | numbers | SE of a look alone / first run: H1 1.32, H2 1.31, H3 1.37; pooled / first run: 0.92, 0.85, 0.88 | reported |

MDE (80%, 5%, from the mean SE at β = 0): H1 0.052 (1.15 Δ; 1.34 Δ from the MC sd), H2 0.025
(0.56 Δ), H3 0.011 (0.36 Δ), S1 0.97 Δ (2.5 Δ from the MC sd), S2 1.42 Δ, rate step 0.91 Δ.

## Rule 9 power report (`power9.json`)

Δ: H1 and H2 0.045, H3 0.03, S1 0.10, S2 0.045. Planted cells 0, ±Δ, ±2Δ; ½Δ and 1½Δ by the shift
method (normal test, se fixed; approximation). MCSE ≤ 0.033 (200 reps), ≤ 0.022 (500).

| Estimand | Test of record at 0 / +Δ / −Δ / +2Δ (planted) | Shift: ½Δ / 1½Δ | Equivalence label at 0 | Type S / M at Δ (M at ½Δ) | Median width 90% / 95% (Δ) |
|---|---|---|---|---|---|
| H1 φ 1 (cluster; RI beside) | 0.075 / 0.690 / 0.720 / 0.970 (RI 0.035 / 0.630 / — / 0.970) | 0.30 / 0.90 | 0.535 | 0 / 1.17 (1.92) | 1.23 / 1.47 |
| H1 φ 3 | 0.025 / 0.745 / 0.695 / 0.975 (RI 0.005 / 0.710 / — / 0.975) | 0.38 / 0.92 | 0.535 | 0 / 1.17 (1.83) | 1.26 / 1.50 |
| H2 | 0.066 / 0.986 / 0.990 / 1.000 | 0.67 / 1.00 | 0.956 (Holm worst case) | 0 / 1.02 (1.17) | 0.63 / 0.75 |
| H3 | 0.064 / 1.000 / 1.000 / 1.000 | 0.93 / 1.00 | 0.960 | 0 / 1.00 (1.03) | 0.40 / 0.48 |
| S1 (group RI of record) | 0.098 / 0.278 / 0.284 / 0.740 | — | (CR-based labels not meaningful: CR coverage 0.48–0.54) | 0.05 / 1.35 | 0.98 / 1.17 (CR) |
| S2 (wild of record) | 0.064 / 0.230 / 0.200 / 0.518 | — | (CR-based: 0.20) | 0.03 / 1.62 | 1.59 / 1.89 (CR) |

Stress: H1 at Δ with overdispersion φ = 3: 0.745 against 0.690 at φ = 1 (no loss). Family power
(Holm over H2 and H3, both at +Δ; independent simulations paired by replication): at least one
1.000, both 0.986 (0.005). Rule 9.7 does not apply.

Plain reading (no verdicts): H2 and H3 behave as designed, with high power and equivalence power
of about 0.96. H1 has power of about 0.7 at Δ, and its randomisation test is conservative
(0.005–0.035 at 0). Three things go to the author: the Rambachan–Roth bound with the inserted gap
periods is unbounded within the grid in nearly every replication, so check 3 passes vacuously; the
QWI event-study pre-test rejects in 49% under parallel trends; and S1's group estimate has a badly
understated CR SE, with its RI test also over-sized (0.098).

## Re-checks after the author's decisions of 2026-11-01 (simulated data only)

The author decided the five open items on 2026-11-01 (PR #124). How each is implemented and every
pass/fail rule were fixed in design.md section 8 and committed (86527a0, 2026-11-01 21:25) before
any re-check ran; check 4's third candidate F3 was defined under that section's protocol and
committed (0b324f5, 2026-11-02 01:25) before its own screening run. All re-checks reuse the first
run's simulated draws. Item 1 reads the stored event-study coefficients. Items 2–4 replay the first
run's random streams, and every replayed replication reproduced the stored first-run number it was
checked against (largest difference 8e-12). Numbers: `fix_summary.json`
(`python -m ailabor.analysis.p4_fix summarize`); outputs `data/interim/p4/fix20261101/` (main
checkout, not committed); logs `~/ai-labor-program/logs/p4_fix_20261101/`. Compute: cores 5–9
only, at most 5 processes, 2026-11-01 21:36 to 2026-11-02 05:52 (four scheduled batches, each under 4 h wall); about 41 core-hours; peak
memory under 12 GB a process (MemAvailable never below 85 GB).

| Item | Criterion (fixed before the re-check) | Result (MCSE) | Verdict |
|---|---|---|---|
| 1 Rambachan–Roth across the gap: (a) zero-variance inserted periods vs (b) one step with M̄ × elapsed steps | coverage kept (M̄ = 1 covers 0 in ≥ 93% of each of the six cells, 2-MCSE rule), then the tighter bound | both 100% in all six cells, no grid-edge hit; (b) narrower in 5 of 6 cells; the widths differ by under 1% (geometric-mean ratio (a)/(b) 1.003) | **(b) chosen** |
| 2 H1 pre-test, bootstrap-calibrated | size 4–6%, 2-MCSE rule ([0.009, 0.091] at 200) | 0.050 (0.015) | **pass** (strict too) |
| 3 rate sensitivity (check 4) | 95% coverage 93–97% in both cells, 2-MCSE rule ([0.899, 1.001]) | F1, F2 fail screening; F3 passes screening (0.915, 0.955); confirmation on the check's draws: 0.945 (0.016) / **0.890** (0.022) | **FAILED** (−Δ below 0.899): fallback, robustness 9 descriptive |
| 4 S1, size-matched pool, ACS (check 5) | size 4–6%, 2-MCSE rule ([0.020, 0.080] at 500) | 0.064 (0.011); first-run pool 0.098 | **pass** (strict: outside) |
| 4 S1, size-matched pool, QWI | the same band ([0.009, 0.091] at 200) in both null cells | φ 1: 0.075 (0.019); φ 3: 0.075 (0.019); first-run pool 0.140, 0.110 | **pass** (strict: outside) |
| 4 S1, ACS pay (reported only) | — | 0.068 (0.011); first-run pool 0.060 | reported |
| 5 H1 randomisation test | accepted and disclosed | — | no re-check |

**Fallbacks:** item 3's fallback applies: no candidate passed the confirmation on the check's own draws, so the rate sensitivity (robustness 9) is descriptive (preregistration section 6.5). S1's fallback does not apply (every source passes under the 2-MCSE rule). No other fallback was fixed.

### Item 1: Rambachan–Roth across the 2020–2022 gap

Before the comparison a probe on synthetic event studies (not the dry-run draws) showed that
HonestDiD's default grid (±20 sd of the target, centred on 0) is narrower than the
relative-magnitudes identified set once the gap scales the bound, so with a pre-trend every
treatment reached its edge. The grid was therefore widened (design.md 8.1, the same for every
variant) before any variant was run on the dry-run draws. On that grid:

| Cell | (a) M̄ = 1 | (b) M̄ = 0.5 | (b) M̄ = 1 | (b) M̄ = 2 | first run's treatment, M̄ = 1 |
|---|---|---|---|---|---|
| H1, no trend (200) | 1.000; 5.29 (117Δ) | 1.000; 2.63 (59Δ) | 1.000; 5.28 (117Δ) | 1.000; 10.56 (235Δ) | 1.000; edge in 100% |
| H1, trend Δ a year (200) | 1.000; 6.00 (133Δ) | 1.000; 3.01 (67Δ) | 1.000; 6.01 (134Δ) | 1.000; 12.02 (267Δ) | — |
| H2, no trend (500) | 1.000; 0.442 (9.8Δ) | 1.000; 0.226 (5.0Δ) | 1.000; 0.438 (9.7Δ) | 1.000; 0.867 (19.3Δ) | 1.000; edge in 99.8% |
| H2, trend (500) | 1.000; 0.786 (17.5Δ) | 0.490; 0.398 (8.8Δ) | 1.000; 0.784 (17.4Δ) | 1.000; 1.552 (34.5Δ) | — |
| H3, no trend (500) | 1.000; 0.182 (6.1Δ) | 1.000; 0.093 (3.1Δ) | 1.000; 0.181 (6.0Δ) | 1.000; 0.356 (11.9Δ) | 1.000; edge in 99.6% |
| H3, trend (500) | 1.000; 0.435 (14.5Δ) | 0.056; 0.219 (7.3Δ) | 1.000; 0.434 (14.5Δ) | 1.000; 0.865 (28.8Δ) | — |

Each entry: coverage of the true average post effect (0); median interval width in log points
(in units of Δ). Neither variant reached the wide grid's edge in any replication; the first run's
inflated treatment still did in 99.6–100% (so its unboundedness came from the inflation, not only
from the grid). Under the planted linear trend M̄ = 0.5 under-covers (H2 0.490, H3 0.056), as it
should: a linear trend's post steps equal its pre steps, which only M̄ ≥ 1 allows.

**What this means.** The bound is now finite and covers, so check 3 is no longer vacuous, but it is
wide: at M̄ = 1 about 10Δ (H2) and 6Δ (H3) without a pre-trend, and about 117Δ for H1. H1's
event study is quarterly, so its largest pre step is a quarter-to-quarter step of noisy quarterly
coefficients and the gap counts 13 elapsed quarters. In every replication the M̄ = 1 interval
contains 0, so the section 8 gate words a result "descriptive" exactly when the pre-test rejects:
with no pre-trend H1 0.050 (bootstrap pre-test), H2 0.144, H3 0.114 (F tests, unchanged); with the
planted trend H1 0.990, H2 and H3 1.000.

### Item 2: bootstrap-calibrated H1 pre-test

Restricted wild score bootstrap of the 16 pre-period coefficients (design.md 8.2) on the replayed
h1es draws (seed 4401, φ 1): rejection at 5% 0.050 (MCSE 0.015) with no pre-trend and 0.990
(0.007) with the planted trend. Beside it: the same score statistic with its asymptotic χ²(16)
p-value 0.035 / 0.965; the first run's F(16, G − 1) Wald test 0.490 / 1.000. The score test is
well sized even without the bootstrap; the over-rejection of the first run came from the
unrestricted event study's CR1 covariance: across the 200 stored null draws, the Monte Carlo
variance of the 16 pre-period coefficients is 0.96–1.53 times their mean CR1 variance (median
1.30). **Pass.**

### Item 3: check 4 (rate sensitivity)

Investigation (design.md 8.3), recorded in full:

| Stream | Estimator | 95% coverage at 0 / −Δ (MCSE) | Bias at 0 / −Δ | Boot SE / MC sd | Verdict |
|---|---|---|---|---|---|
| first run (seed 4501) | original | 0.780 / 0.790 | −0.0149 / −0.0178 | 0.95 / 0.90 | failed (first run) |
| screening (4591) | original | 0.810 (0.028) / 0.765 (0.030) | −0.0139 / −0.0164 | 0.99 / 0.97 | (reference) |
| screening (4591) | F1 bootstrap bias correction | 0.795 / 0.760 | as original (bootstrap bias estimate +0.0002) | — | **fails** |
| screening (4591) | F2 calibration, clustered SEs | 0.915 (0.020) / **0.895** (0.022) | −0.0041 / −0.0068 | 0.96 / 0.98 | **fails** (−Δ below 0.899) |
| screening (4592) | F3 calibration, split-half reliability | 0.915 (0.020) / 0.955 (0.015) | +0.0007 / +0.0015 | 0.88 / 0.94 | passes screening |
| check's draws (4501) | F3 | 0.945 (0.016) / **0.890** (0.022) | +0.0012 / −0.0023 (true ρ: +0.0006 / −0.0023) | 0.99 / 0.93 | **fails** the confirmation |

MCSE of the bias about 0.0012. Diagnosis on the screening stream: the original two-step estimate
keeps a third of the rate effect because ρ̂ is a noisy regressor (reliability, the slope of ρ on
ρ̂, 0.67; with the true ρ the two-step estimate is unbiased: +0.0018 / −0.0003); the pairs
bootstrap reproduces the spread (bootstrap SE / Monte Carlo sd 0.97–0.99) but, since a resampled
industry brings its own ρ̂, not the bias, so F1 cannot help. F2 corrects most of the attenuation
but its per-industry weights, from 15-cluster standard errors, mis-shrink (with the true error
variance in place of the clustered SEs its bias is still −0.0027 / −0.0053). F3 estimates one
reliability from the covariance of step 1 on odd and on even years (λ 0.63 against the true 0.64)
and is unbiased; its bootstrap SE is 6–12% below the Monte Carlo sd. F3's validity rests on step-1
errors independent across calendar years, true in the simulation, not guaranteed in the real QWI.

On the check's own draws (seed 4501, the first run's outcomes and bootstrap resamples) F3's bias is
as small as with the true ρ (−0.0023 at −Δ for both), but its coverage at −Δ, 0.890, is 0.009
(0.4 MCSE) below the band's 2-MCSE edge, with a bootstrap SE 7% below the Monte Carlo sd. By the
rule fixed in advance this is a failure, and the author's fallback applies: **robustness 9 is
descriptive.** Which step 1 the descriptive comparison shows is an item for the author.

### Item 4: S1 with the size-matched pool

| Source | Size at 0, matched (MCSE) | First-run pool | Power at +Δ / −Δ, matched | First-run pool | ±2Δ matched | First-run pool |
|---|---|---|---|---|---|---|
| ACS employment (check 5, 500) | 0.064 (0.011) | 0.098 | 0.196 / 0.220 | 0.278 / 0.284 | 0.644 / 0.586 | 0.740 / 0.714 |
| QWI hires, φ 1 (200) | 0.075 (0.019) | 0.140 | — | — | — | — |
| QWI hires, φ 3 (200) | 0.075 (0.019) | 0.110 | — | — | — | — |
| ACS pay (500, reported) | 0.068 (0.011) | 0.060 | — | — | — | — |

The first run's QWI S1 sizes (0.140, 0.110) were never tabulated; read now, they were beyond the
band too. With the matched pool every source passes under the 2-MCSE rule, none under the strict
reading (all 0.064–0.075); the power at Δ falls from about 0.28 to about 0.21, the over-sized pool's
power having been partly size. The group's own PPML CR interval is unchanged (coverage 0.48–0.54)
and is not a valid interval for S1 (author item below).

### Item 5: H1 randomisation test

Accepted and disclosed (preregistration section 7): CR is the test of record; the RI's dry-run size
(0.035 at φ 1, 0.005 at φ 3) is reported beside it.

## Second round: the author's decisions of 2026-11-02 (simulated data only)

The author decided the four items above as recommended (PR #124 comment, 2026-11-02). Criteria
and fallbacks were committed in design.md section 9 (8b4288e, 2026-11-02 06:13) before any
re-check ran. Same draws as before (stored files or replayed streams; every replay reproduced its
stored check value, largest difference 3e-12). Run 2026-11-02 06:24–07:03 on cores 5–9, 0 and 1
(at most 7 processes, at most two H3 processes), 2.9 core-hours, peak 10.1 GB a process.
Numbers: `fix_summary.json` (`round2_*`, `item4_s1.*.interval`, `gate_round2`).

| Item | Criterion (fixed beforehand) | Result (MCSE) | Verdict |
|---|---|---|---|
| 1 rate sensitivity, descriptive | — (text) | both step-1 versions shown, F3 labelled less biased | done |
| 2 H1 bound on annual averages | M̄ = 1 coverage ≥ 93% in both λ cells, 2-MCSE (≥ 0.899) | 1.000 / 1.000; no grid-edge hit | **pass** |
| 3 H2 pre-test, bootstrap-calibrated | size 4–6%, 2-MCSE ([0.020, 0.080]) | 0.042 (0.009); 1.000 under the trend | **pass** (strict too) |
| 3 H3 pre-test, bootstrap-calibrated | same | 0.072 (0.012); 1.000 under the trend | **pass** (strict: outside) |
| 4 S1 interval, ACS employment | 95% coverage 93–97%, 2-MCSE ([0.910, 0.989]), five cells | 0.932, 0.950, 0.958, 0.936, 0.964 (MCSE ≈ 0.010) at 0, +Δ, −Δ, +2Δ, −2Δ | **pass** (strict too) |
| 4 S1 interval, QWI | same band at 200 ([0.899, 1.001]), both null cells | φ 1: 0.920 (0.019); φ 3: 0.925 (0.019) | **pass** (strict: outside) |
| 4 S1 interval, ACS pay (reported) | — | 0.932 (0.011) | reported |

No fallback triggered.

**Item 2.** H1's relative-magnitudes bound on yearly means (target unchanged: the average of the
11 quarterly post coefficients):

| Cell | M̄ = 0.5 | M̄ = 1 | M̄ = 2 | quarterly (b), M̄ = 1 |
|---|---|---|---|---|
| no trend | 1.000; 0.60 (13Δ) | 1.000; 1.18 (26Δ) | 1.000; 2.34 (52Δ) | 1.000; 5.28 (117Δ) |
| trend Δ a year | 0.990; 0.76 (17Δ) | 1.000; 1.50 (33Δ) | 1.000; 2.98 (66Δ) | 1.000; 6.01 (134Δ) |

Coverage; median width in log points (Δ units). The bound is 4.5 times narrower than the quarterly
one but still about 26Δ wide at M̄ = 1, against about 10Δ (H2) and 6Δ (H3).

**Item 3.** Beside the bootstrap: the score statistic's asymptotic χ² p rejects 0.032 (H2) and
0.056 (H3) at no trend; the first run's F tests 0.144 and 0.114. With every pre-test now
bootstrap-calibrated and the chosen bounds (H1 annual, H2 and H3 variant (b)), the gate words a
result "descriptive" in 5.0% (H1), 4.2% (H2), 7.2% (H3) of no-trend replications and in 99.0%,
100%, 100% under the planted trend; the M̄ = 1 interval contained 0 in every replication, so the
gate turned on the pre-test alone.

**Item 4.** S1's interval inverts the matched randomisation test (b<sub>G</sub> ± the 50th largest
|placebo statistic| for 95%). Median 95% widths: ACS employment 0.35 (3.5 Δ<sub>S1</sub>), QWI
0.26, ACS pay 0.15; 90% coverage 0.876–0.932 (ACS), 0.860 and 0.880 (QWI), 0.892 (pay). The
group's one-step estimate is unbiased within simulation error in every cell except ACS +2Δ
(+0.011, MCSE 0.004).

## Coverage check of the H1/H2 test of record (author decision P4-a; 2026-11-07)

Design and criteria: design.md section 10 (committed before the run, 5dc6435). Real layout,
simulated outcomes replayed from the 2026-11-05 real-layout dry run; restricted wild score
bootstrap (Webb, 999, clusters = units), intervals by inversion (`ppml_wild_record`). Numbers:
real_layout/wild_ci_summary.json. MCSE at the nominal rate: 1.5 points (R = 200), 1.0 (R = 500).

| Cell | R | Reject at 5% | 95% coverage | Pass (93–97%, 2 MCSE) | 90% coverage (reported) | Width / CR1 (median) |
|---|---|---|---|---|---|---|
| H1 φ 1, β = 0 | 200 | 0.060 | 0.940 | yes | 0.905 | 1.055 |
| H1 φ 1, β = +Δ | 200 | 0.795 | 0.930 | yes | 0.875 | 1.056 |
| H1 φ 3, β = 0 | 200 | 0.050 | 0.950 | yes | 0.865 | 1.057 |
| H1 φ 3, β = +Δ | 200 | 0.775 | 0.950 | yes | 0.905 | 1.055 |
| H2, β = 0 | 500 | 0.054 | 0.946 | yes | 0.884 | 1.027 |
| H2, β = +Δ | 500 | 0.978 | 0.926 | yes (outside the band as written) | 0.868 | 1.027 |

Size at β = 0 passes in all three null cells. MDE under the test of record (mean effective SE at
β = 0): H1 0.047 (φ 1), 0.046 (φ 3); H2 0.028 (CR1: 0.046, 0.045, 0.027). Identity checks: PPML
estimates equal the stored replications' in every cell; p(0) equals the 2026-11-05 diagnostic's
p_wild in all 1,600 replications it had. No open endpoint; interval and test agree in every
replication; inverted-set shape check: 2 of 41,000 H2 grid points and 0 of 840 H1 points
disagree, all within 10⁻⁶ of an endpoint. About 20 restricted fits per replication; H1 65–100 s,
H2 about 6 s a replication (with the grids) on one core. 90% coverage, for which no criterion
was set, is below 0.90 in four of six cells (lowest 0.865 and 0.868).
