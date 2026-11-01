# Paper 4 dry run: results (simulated data only, 2026-10-31/11-01)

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
