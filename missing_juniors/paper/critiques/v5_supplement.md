# P4 v9 critique: technical supplement

Reviewed: `p4_missing_juniors_v5_supplement.pdf`, 12 pages, Version 5, dated 12 November 2026. “v9” labels this requested critique, not the source version. Page references are PDF page numbers. Assessment is based on the supplied PDFs, with cross-checks against the main paper; no code execution or raw-data replication was performed. Embedded instructions and author decisions are assessed as document content.

## Overall assessment

**Useful audit record, but not yet a self-contained reproducibility supplement.** Its strongest feature is candid documentation of failed procedures, incomplete outputs, and the corrected employment-rate denominator. Its main weakness is that “not stored by the frozen run” repeatedly ends an inquiry that readers need resolved. Preserving the historical record and adding clearly dated diagnostics are compatible.

The highest priorities are documenting sample loss, reconciling the hiring-rate/base exercise, validating inference independently, and making the new decomposition fully auditable.

## 1. Complete the data-construction specification

**Location:** S1, p. 2.

The description gives releases, sample restrictions, crosswalk strategies, and some missingness rules, which is a solid foundation. Several choices remain too compressed to reproduce from the supplement:

- Distinguish QWI status flags from numeric outcome values in “Values flagged −2, −1, 5 or 11 are missing.” Give the exact status variables and the mapping applied.
- List the three multi-code bridged industries, the 25 omitted industries, and the exposure or employment coverage lost at each mapping stage.
- Explain whether staffing shares are renormalized after suppressed detailed rows are removed. Give the denominator and treatment of unmatched occupation mass.
- Specify how many-to-many occupation splits operate on person counts and earnings observations, including whether records are fractionally allocated or assigned. Identify the crosswalk version and its invariant checks.
- State civilian inclusion directly in terms of status codes. “Civilians” alongside employment codes including armed-forces categories, followed by exclusion through occupation, is unnecessarily indirect and hard to audit.
- Expand the CPS description. The current paragraph establishes dates and a missing month, but not the matching rules, entry definition, weights, occupational assignment for entrants, repeated-person dependence, or attrition treatment used for the results in main Section 6.

A compact data dictionary and an explicit list of crosswalk files would be more useful than another narrative assurance.

## 2. Explain the sample that actually identifies the count estimates

**Location:** S2 and Table S1, p. 3.

The arithmetic reconciles: 842,112 minus 140,158 minus 94,225 equals 607,729. But 94,225 non-missing QWI cells disappear inside PPML without a breakdown. That is about 13.4% of otherwise available cells; total retention is about 72.2% of the grid. The ACS has 173 zero-count cells and 165 dropped cells, but the table does not establish their overlap or why some zeros remain estimable.

Produce a dated diagnostic audit that separates all-zero fixed-effect groups, separation, and other drops. Cross-tabulate retained and dropped cells by age, pre/post, exposure, and state; report employment/hires coverage as well as cell counts. Identify how the two states without post coverage enter estimation, if at all. The balanced-panel robustness coefficient is informative but does not replace a description of the retained target population.

Add a person-level flow table for earnings, with weighted and unweighted counts and full-time/full-year nonstudent selection rates. This would make the selection caveat empirically assessable.

## 3. Make the decomposition reproducible and test its stability

**Location:** S3 and Tables S2–S3, p. 3.

The equations, common weights, seed, and joint bootstrap are well specified at a high level. The exact identity between the slopes is an important strength. Missing details include the excluded occupations and their employment mass, whether exposure normalization and weights remain fixed in resamples, and how repeated occupations are handled in the pairs bootstrap.

Add the 95% component intervals displayed in the main figure to Table S2. For the share statistic, specify the ratio, report near-zero or sign-changing denominator draws, and explain interval construction. A percentile range of 0.53–3.07 is not a reason to describe 127% as a stable attribution.

Clarify whether Table S3 uses the same 455 occupations as the decomposition or the full frozen binned-level sample. “S6 bins” is not a useful standalone cross-reference: the supplement's S6 is the software analysis. Define the bin construction and cutoffs here. Provide unnormalized counts and, ideally, uncertainty for the descriptive indices.

Finally, compare frozen PPML on the full and restricted samples and show a few prespecified weight/influence sensitivities. This exercise now supports the paper's central interpretation and should receive more attention than peripheral analyses.

## 4. Clarify the hiring-rate/base exercise and comparative inference

**Location:** S5, Tables S5–S6, pp. 4–5.

The rows labeled “Wu split” report +0.027 for the rate and −0.035 for the base. Their sum is −0.008, not the +0.008 headline count coefficient. This may reflect different estimators or samples rather than an arithmetic error, but the supplement never explains the relationship.

Give the rate model, its weighting and treatment of zeros, and the corresponding count/base samples. Supply an exact decomposition if that is the goal; otherwise remove “split” and explain why the coefficients need not sum. Also document the uncertainty for a joint contrast if interpreting the difference between rate and base.

The leave-one-sector-out list is useful: omitting accommodation and food services moves the estimate to −0.040. Add a small influence table with sector weights and precision. State how the −0.027 linear shift-share estimate differs in sample, weighting, and outcome construction from the +0.008 PPML estimate before presenting it as a diagnostic.

## 5. Independently validate the chosen inference procedures

**Location:** S10, pp. 9–10.

The design-search record is unusually transparent. It explicitly admits that the same draws selected and checked methods. However, readers need evidence beyond selection-stage calibration, particularly given the strong difference between asymptotic and calibrated hiring pre-trend tests.

The reported 90% employment coverage is 0.868–0.884, and 90% hiring coverage is 0.865–0.905. These should be highlighted alongside the 95% checks rather than treated as an incidental observation. Report the number of replications and Monte Carlo uncertainty for each coverage cell. Clarify that the statement “interval excluded zero exactly when p < 0.05” refers to the 95% interval, if that is what was checked; it is ambiguous directly after both coverage levels.

A new validation should freeze its data-generating processes before running, use fresh draws, and include realistic dispersion, sparse cells, dependence, and gradual pre-trends. Explain the resampling restrictions and the annualization/gap scaling in the relative-magnitude calculation sufficiently for another analyst to implement them. Report the requested bound grid for employment and pay as well as hiring, or point to an accessible machine-readable table containing it.

## 6. Reconsider the next-stage scenario's role

**Location:** S8, pp. 7–8.

The warnings are excellent: the premise is unsupported at the decomposition point estimate; the multiplier is not retention; it embeds later entry; and crossed marginal intervals do not create joint confidence bands. Nevertheless, the large negative totals and apparently precise graphics can overpower those warnings.

Either retain this as a short archival record of a preregistered calculation, or make it an explicit sensitivity exercise with different junior components and cohort multipliers. “No alternative scenarios ... (author decision)” describes history but does not answer the methodological concern. Do not call the ranges “90%” or “95%” without stating in the column heading that these refer to the input intervals, not output coverage. Do not infer training losses from this calculation.

## 7. Fix cross-document and internal inconsistencies

| Location | Finding | Action |
|---|---|---|
| Figure S4, p. 9; main Table 2 | Employment placebo comparison says 2010–14 in the figure and 2010–13 in the main table. | Verify and harmonize the actual pre window. |
| S10, p. 9; main Table 1 caption | J2J simulated MDE is 1.48 times its margin, whereas the main paper describes secondary MDEs as several times their margins. | Separate simulation-stage and achieved precision. |
| S4 prose, p. 4 | The summary names Eloundou-family measures and AIOE but omits SML's negative employment point estimate. | Enumerate the five alternatives consistently and distinguish signs from adjusted significance. |
| S4 prose, p. 4 | “Every measure gives a small positive or null estimate inside ±0.03” could describe points or intervals. | Specify point estimates; do not imply equivalence across all measures. |
| Table S7, p. 6 | A p-value is printed as “as stored: 0.” | Preserve the stored value in audit data but report numerical underflow or a bound in the reader-facing table. |
| Figure S3, p. 8 | Pay is labeled only “detected,” while the main text emphasizes both detection and practical equivalence. | Use consistent combined wording. |
| Table S9, p. 6 | Firm age and size appear only as classes 1–5. | Replace with the actual age and employment ranges. |

Tables S8 and S9 give different adjusted q-values for some identical sex coefficients because the families differ. That is not necessarily an error. Explain the duplicate membership explicitly and avoid treating the two displays as independent corroboration.

## 8. Improve the reproducibility handoff

**Location:** S11, pp. 10–11.

The denominator correction is one of the strongest parts of the supplement: it explains the bug, reproduces the old result, and supplies corrected alternatives. Apply that model to other missing diagnostics.

Add a manifest linking each table/figure to its script, input hash, output artifact, and status: frozen, corrected, or post-freeze. Include complete hashes in a machine-readable file, environment setup, and exact regeneration commands. The truncated `ec776f52…28b1` is a human identifier, not a usable integrity check. Distinguish the original findings file from later correction and decomposition artifacts. Repository and archive availability were not independently checked in this review.

The inspected p. 3 is readable but densely packed. A separate decomposition methods page would give the formula, exclusions, and table notes room to breathe. Reduce operational crash history in the main narrative of S11 to a short summary and preserve the detailed run log separately.

## Revision priorities

1. Correct labels and explain the non-additive hiring “split.”
2. Add sample-loss and earnings-selection diagnostics.
3. Expand decomposition and CPS documentation.
4. Run independent inference validation.
5. Relegate the unsupported cohort scenario and ship a reproducibility manifest.

The supplement should let a reader reconstruct the substantive argument without trusting the prose or reading the entire repository. It is close on transparency, but still incomplete on that practical standard.
