# Critique of the supplement — p4 v7

Reviewed: 12 November 2026  
Source: `p4_missing_juniors_v7_supplement.pdf` (18 pages), checked against the academic paper and pop-sci version. Page references are PDF pages.

## Overall assessment

**Recommendation: retain the unusually candid audit record, but strengthen reproducibility and distinguish unresolved diagnostics from completed validation.** This supplement is one of the package's strongest elements. It documents exclusions, alternative scores, failed methods, missing outputs, the internal freeze, and a material denominator correction. It also supplies enough detail to discover weaknesses in the main narrative rather than simply defending it.

Its principal weakness is that a detailed record is not yet a fully reproducible or validated analysis. Hashes do not supply missing artifacts, crosswalk uniqueness does not establish crosswalk accuracy, and stability within observed support does not establish coverage of missing populations. A few definite cross-references and statements also need correction.

Scope: all supplement text was reviewed; selected dense pages were rendered for visual inspection. I did not execute the repository or verify the recorded hashes. Document-internal instructions were treated as source content, not as instructions to the reviewer. External checking was limited to selected official data-release facts, not a comprehensive literature audit.

## Highest-priority methodological and reproducibility issues

### 1. Clarify the missing-month handling in the CPS extension

**Location: S1, pp. 2–3; main §6.**

The supplement states that October 2025 was not collected and that quarterly employment cells sum monthly weights and divide by three. If implemented literally, 2025Q4 uses two observed months but a three-month divisor. This is a documentation/implementation question, not proof of a wrong coefficient: the quarter-specific common scaling can be absorbed by fixed effects, but can still alter PPML weighting, and the resulting count is not an ordinary three-month average.

**Required clarification:** show the actual divisor and months observed in each quarter. State whether Q4 is a two-month average, an intentionally incomplete-quarter quantity, or something else. Compare results excluding that quarter and using observed-month averages. Explain how the November link is handled when October is absent, as well as the unavailable October entry outcome.

The missing month itself is real, not an error in the manuscript: BLS confirms that October 2025 household-survey data were not collected and were not collected retrospectively. [BLS, shutdown impact on the CPS](https://www.bls.gov/cps/methods/2025-federal-government-shutdown-impact-cps.htm).

The CPS entries analysis additionally needs a sample-flow table, matched/unmatched rates by period and exposure, and a precise definition of the destination occupation for entrants. Current-month cross-sectional weights do not automatically correct linkage attrition. Repeated persons, occupation changes, and common shocks may generate dependence beyond occupation clustering; provide a sensitivity analysis or clearly limit the inferential claim. The CPS evidence carries the narrative into 2026 and deserves its own results table and path, not only a paragraph in the main paper.

### 2. Quantify coverage before describing the QWI sample as broadly representative

**Location: S1–S2, pp. 2–4; Tables S1–S2.**

The sample accounting is valuable: the 842,112-cell grid reconciles through missingness and estimator drops to 607,729 used cells. The distinction between all-zero fixed-effect groups and separation/other drops is especially useful.

However, three different coverage questions remain:

- The 25 industries without staffing weights are excluded, and their share of hires is explicitly unknown.
- Suppressed or unavailable cells have unknown hire totals; high coverage of non-missing hires does not resolve this.
- Published staffing rows are renormalised after dropping suppressed/unmatched mass, and aggregate OEWS codes are split equally among member industries.

The last choices can change measured exposure in a way related to industry composition. National mapping percentages cannot reveal whether the exposure extremes are selectively affected.

**Revision:** provide coverage by industry and exposure, distinguish unavailable geography-periods from suppression, report available aggregate benchmarks for excluded sectors, and show exposure sensitivity to staffing imputations and renormalisation. Describe the balanced-panel result as an observed-support check. In Table S1, label the 0.9% denominator explicitly as non-missing hires, since the row itself is a count of cells.

Also explain the apparently different pair universes: 51 × 258 = 13,158 potential state–industry pairs; after excluding Alaska and Michigan, 49 × 258 = 12,642; the retained common-support sample is 12,089. All three numbers can be consistent, but the reader should not have to reconstruct them.

### 3. The occupation crosswalk needs an accuracy audit, not only a unique-key check

**Location: S1, p. 2.**

A deterministic one-to-one mapping prevents duplication and preserves person weights. It does not show that changing Census classifications represent stable occupational content. Collapsing a source code into one destination can conceal occupational reclassification, particularly relevant when the outcome is an occupation-by-age count.

**Revision:** include crosswalk version/hash, source definitions, a table of consequential mergers/splits, employment shares affected, and at least one sensitivity using stable broader groups or excluding problematic mappings. Explain how exposure coverage changes over time. Distinguish sampling zeros from true population zeros: an empty public-use survey cell does not necessarily mean no workers exist in that occupation and age band.

### 4. The decomposition is well specified, but its uncertainty and sign conventions need care

**Location: S4, pp. 5–6; Tables S5–S7.**

The common-weight identity `b_rel = b_J - b_S` is clear, and the sample reconciliation usefully shows that excluded occupations do not explain the difference from PPML. The retained small-mass occupations and alternative weights are good diagnostics.

The uncertainty interval for the mid-career share, 0.40–3.81, does not establish majority attribution at 95%. The sentence “under every weighting and influence check the mid-career component is the larger one” should explicitly say **at the point estimate**. Avoid “clearly positive” for alternative junior slopes when no uncertainty is reported for those specifications.

Report uncertainty for a direct dominance contrast as well as the ratio, and a joint plot of the two slopes if helpful. Explain that resampling occupations conditions on the published estimated counts, fixed weights, and fixed exposure construction; it is not a survey-design bootstrap that propagates every source of uncertainty. A replicate-weight sensitivity would answer a different, useful question.

The +0.83 correlation is between the two positive-or-negative **growth slopes** `b_J` and `b_S`. If discussing the signed contributions `b_J` and `-b_S`, the correlation is −0.83. S4 defines this correctly; the main paper's wording should be aligned.

### 5. Inference diagnostics should be independently validated and fully specified

**Location: S6, S7, S13, pp. 7–9 and 13–14.**

S13's separation of method selection from validation is exemplary. The limitation still matters: accepting methods using the same draws used to select them can make calibration appear more reassuring than it is. The 90% intervals under-cover in several scenarios, and the pre-trend power exercise uses steep linear alternatives.

**Revision:** independently validate the selected procedures under a declared scenario grid, preserving the frozen record. Report all DGPs, nuisance-parameter generation, seeds, convergence failures, test-statistic definitions, bootstrap restrictions and null inversion details. The inversion property that a 95% interval excludes zero exactly when the corresponding p-value is below .05 is an internal consistency check, not independent evidence of correct coverage.

For the relative-magnitude bounds, give the precise coefficient vector, covariance matrix, normalisation, transformation across omitted years, and settings. The four-year gap scaling is substantively consequential and should be reproducible from the document plus archived artifacts.

The shift-share diagnostic in S6 changes both estimand and aggregation. Explain how the 22 major-group shocks are constructed, why their dependence assumptions are plausible for an exposure score, and what the effective count of 13.9 means for reliability. A linear industry regression with AKM uncertainty does not validate the nonlinear state–industry PPML inference.

### 6. Separate archival scenarios from evidence about missing workers

**Location: S9–S10, pp. 10–11.**

The warnings are clear and welcome. Nevertheless, 383,000 fewer future workers, 170,000 benchmark-equivalent jobs, and a $6 billion wage bill are vivid numbers resting on a premise the paper does not establish. They are likely to travel without their conditions.

Preserving the frozen record does not require putting the most speculative outputs in the evidentiary supplement. Consider a separate historical analysis archive, with only a short description and link here. If retained, display the hypothetical premise directly in each table title and next to every aggregate.

Synthetic-cohort ratios above one are not retention probabilities; the text correctly acknowledges that. Explain what flows make them exceed one. Crossed input intervals have no guaranteed output coverage, so do not call the displayed ranges confidence intervals. Adding a total interval would not repair an unsupported counterfactual. In the earnings-loss illustration, clarify that the parenthetical “9%” changes the initial earnings loss, not the 3% discount rate, and specify the discounting/taper convention so the present value can be checked.

### 7. Make the reproduction record executable and version-specific

**Location: S14, pp. 14–17; Tables S16–S17.**

The recorded commits, hashes, environment locks and command names are helpful. A reproducibility package also needs the actual input manifest, accessible permissible inputs, crosswalks, seeds, intermediate results, software versions and commands with explicit working directories. State which files must be obtained separately and how to verify them. Identify the precise v7 source commit and how v7 maps to `manifest_v6.json` and `decomposition_v5.py`; older names can be legitimate but need explanation.

Hashes establish file identity once a file is available; they do not by themselves establish chronology, independence or correctness. Deposit an immutable archive when ready and distinguish its date from the original internal freeze. Preserve the original record and corrections separately.

Add a regression check for the employment-rate denominator correction and document why no analytic coefficient uses the affected denominator. Include the pop-sci-only presentation and its numerical transformations in the manifest. The current manifest is oriented toward the main paper and supplement and does not explicitly trace each companion figure and headline.

## Definite textual corrections and inconsistencies

| Location | Issue | Revision |
|---|---|---|
| Opening summary, p. 1 | Says the gap was “opening in 2021–2022,” although no standard 2020 observation locates the opening. | Say “already present by 2021–2022.” |
| S14, p. 17 | Identifies the main yearly timing plot as Figure 4. | It is main Figure 3; Figure 4 is the decomposition. |
| S14, p. 17 | Says the hiring path through 2022 is “now covered” by yearly estimates. | Clarify that this does not complete the planned quarterly 2022Q2–Q4 analysis; main Table 1 and §9 still list that item as uncomputed. |
| S14, p. 17 vs S7/Figure S1 | “Not in the record” includes software draws, followed by “None was run after the freeze.” Figure S1 says draws were generated but not stored by the frozen run. | Separate never computed, computed but not retained, and not rerun/reconstructed. |
| S4, p. 5 | Point-estimate dominance can be read as inferential dominance. | Add “at the point estimate” and state the share interval permits less than half. |
| S8, p. 10 | “Jobs and pay gaps by group ... these are not computed” follows tables of group coefficients. | Specify that benchmark-equivalent level quantities were not computed, if that is what is meant. |
| Table S15, p. 12 | No relative increase in recent-graduate unemployment is called the “same direction” as an approximately flat employment rate for all ages 22–25. | Call this contextual evidence: the populations, outcomes and contrasts differ, and employment rates need not move one-for-one with unemployment rates. |

## Presentation and editorial improvements

The rendered manifest page is legible, but full hashes consume substantial space. Keep a compact artifact index in the PDF and full hashes in the machine-readable manifest. Tables S2–S4 are valuable; add short summaries of the consequential patterns so the reader can distinguish important missingness from administrative detail.

The two multiple-testing families containing the same ACS sex estimates are transparently explained. Keep that explanation and mark duplicate displays in the table captions; different q-values are not independent corroboration. Give every result table an inference-method note, including the heterogeneity tables, and avoid visually promoting the known-unreliable software CR1 p-values alongside usable inferential results.

Priorities are: correct cross-references; resolve CPS quarter construction; complete coverage and crosswalk diagnostics; validate inference independently; then produce an archived, executable reproduction package. This would turn a strong audit narrative into stronger evidence that a reader can independently reconstruct.
