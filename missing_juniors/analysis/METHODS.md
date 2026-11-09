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

## Real-data pipeline (written before the freeze, 2026-11-05)

Mapped to preregistration sections; code in `src/ailabor/analysis/`, config `config/p4_prereg.yaml`.

| Section | What | Code | Tests |
|---|---|---|---|
| 3.1, 0.1 step 2 | Pulls (sha256 in data/provenance.jsonl) | `ailabor.ingest.p4` | runner input check (`test_p4_prefreeze`) |
| 0.1 step 2 | Layout check: structure, flags, sample-person counts, staffing coverage; no value column read | `p4_layout` | `test_structure_reads_never_request_value_columns` |
| 1.3, 5 | Exposure on OCC2010 (Eloundou human beta, OEWS May 2021 weights), alternatives, placebos, teleworkability | `p4_load.exposure_occ`, `teleworkability_occ` | |
| 3.2 [Q6] | OEWS May 2019 staffing over OCC2010; E<sub>i</sub> on bridged NAICS units | `p4_load.oews_staffing`, `oews_members`, `naics_units` | `test_naics_bridge_components_and_oews_members` |
| 3.2, 4 | QWI and J2J cells: bands, flags, bridge, balanced grid, FE codes | `p4_load.qwi_frame`, `j2j_frame`, `panel_cells` | `test_panel_cells_band_and_unit_missingness`, `tests/unit/test_p4_qwi_cells.py` |
| 3.2, 4 | ACS persons (22–64, not group quarters), OCC2010 by code vintage, H2 sample, H3 sample, replicate weights | `p4_load.acs_extract`, `acs_persons`; `p4_analysis.build_acs` | `test_acs_structure_drops_outcomes_and_synthetic_redraws` |
| 6.1, 7, 8 | H1: PPML with three-way effects, CR1 by unit, RI, binned effects, event study, bootstrap-calibrated pre-test, Rambachan–Roth on annual averages, gate, shift-share diagnostics | `p4_analysis.h1_main`, `event_study_ppml`, `rm_bound`, `h1_shift_share` | `tests/estimators/test_p4_*` |
| 7 (P4-a) | H1 and H2 test of record: restricted wild score bootstrap (Kline–Santos, Webb, 999, clusters = units) p of β = 0 and 90/95% intervals inverting it (same draws at every b0, Brent root of \|t\| − c<sub>α</sub>); CR1 reported beside; magnitudes, M1 and the labels use it | `p4_estimators.ppml_wild_record` (`wild_draws`, `score_wild_crit`, `wild_invert`); `p4_analysis.wild_record`, `of_record` | `tests/estimators/test_p4_wild_invert.py` (S2-bootstrap identity, analytic score interval, size, power, coverage, test–interval agreement); coverage on the real layout `p4_realdry wildci` (design.md section 10) |
| 6.2, 6.3 | H2 (PPML, CR1, SDR) and H3 (WLS, CR3, SDR, unweighted, RIF median), RI, event studies | `h2_main`, `h3_main`, `h3_event_study` | as above |
| 6.4, 10 | S1 matched placebo pools and inverted interval (ACS employment and pay, QWI); S2 restricted wild score bootstrap; S3 CPS; S4; S5; S6 | `s1_group`, `s2`, `s3`, `h1_s4`, `acs_s4`, `acs_s5`, `s6_levels_panel` | as above |
| 9 | Robustness 1–18 and placebos | `h1_robustness`, `h2_robustness`, `h3_robustness`, `acs_variants`, `h1_rate`, `h2_rate` | |
| 7 | Holm (H2, H3); BH families (secondary: H1, S1 ACS employment, S2; S1 QWI descriptive, P4-b) | `families`, `bh_family` | `tests/estimators/test_p4_randinf.py` |
| 11 | Magnitudes, lifetime illustration, M1 | `magnitudes`, `m1_projection` | `tests/estimators/test_p4_magnitudes.py` |
| 13.7 | Shape check (synthetic outcomes on the real files) | `p4_analysis.shape_check` | |
| 12, 13 | Dry run on the real layout (precision of record) | `p4_realdry` | |
| 0.1 step 6 | Guarded runner | `p4_run` | `tests/unit/test_p4_prefreeze.py` |
