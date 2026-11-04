# Paper 4 methods as implemented (dry-run stage)

Started at the dry run (2026-11-01); to be completed section by section of
`preregistration/p4_missing_juniors.md` before the freeze. design.md section 2 describes every
estimator in the code; where this file and the preregistration differ, the preregistration governs.

Code: `src/ailabor/analysis/p4_estimators.py`, `p4_sim.py`, `p4_dryrun.py`, `p4_power9.py`
(rule 9 report), `src/ailabor/build/p4_samples.py`, `R/p4_honestdid.R`. Tests:
`tests/unit/test_p4_*.py`, `tests/estimators/test_p4_*.py`, `tests/crosscheck/test_p4_fixest.py`
(70; all pass).

## Methods exercised by the dry run

- **H1, H2 (6.1, 6.2):** pyfixest PPML with the three-way effects, CR1 by industry (H1) or
  occupation (H2); SDR replicate SEs for H2; randomisation by the one-step score statistic, 999
  permutations.
- **H3 (6.3):** person-level WLS with nested effects partialled out, CR3 (pyfixest scaling),
  exact SDR operators, unweighted and RIF-median beside it.
- **S1 (6.4):** the software group's one-step statistic against 999 random placebo groups; S2:
  restricted wild score bootstrap with Webb weights.
- **Event studies and the gate (8):** pre-trend Wald F(k, G − 1); Rambachan–Roth relative
  magnitudes with the excluded years as unobserved periods (decision 2), HonestDiD grid ±20 sd
  with edge flags.
- **Rate sensitivity (rob. 9):** two-step generated regressor with an industry pairs bootstrap
  (B = 199).
- **Rule 9:** `p4_power9` (power at planted cells and by the shift method, labels, type S/M,
  widths, stress, Holm family power).

## Dry-run results (2026-11-01)

`dryrun/RESULTS.md`, `summary.json`, `power9.json`. H2 and H3 pass. H1 passes bias and coverage,
but its RI size fails at φ = 3. **FAILED:** check 4 (rate step coverage 0.78–0.79) and S1 (RI size
0.098; CR coverage 0.48–0.54). Check 3 passes only vacuously: the Rambachan–Roth intervals reach
the grid edge in 97–100% of replications. The QWI pre-test rejects in 49% under parallel trends.
