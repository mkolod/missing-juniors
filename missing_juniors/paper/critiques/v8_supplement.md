# Critique of the supplement — v8

Reviewed: `missing_juniors_v8_supplement.pdf`, version 8, 16 November 2026, in conjunction with the academic paper and popular-science version.

## Overall assessment and scope

The supplement is a serious attempt to make the analysis auditable. Its best features are the detailed sample-flow tables, exact decomposition definition, clear separation of frozen and exploratory results, candid simulation failures, and documented denominator correction. It is substantially more informative than a collection of robustness tables.

It is not yet a complete replication specification. The most important remaining work concerns the simulation data-generating processes, CPS construction and inference, exposure crosswalks, sampling uncertainty, and recovery of the frozen computational environment. This review assesses what the PDFs establish; I have not downloaded or run the repository, verified hashes, or checked that the stated code produces the tables. Selected external checks are cited below.

## Major technical comments

### 1. S13 documents decisions better than it specifies a reproducible experiment

**Location:** pp. 14–15, S13; main Appendix A.

The sequence of failures and method changes is valuable. But a reader cannot reconstruct the simulation from reported overdispersion values, replication counts, coverage, and rejection rates alone. Specify how means, fixed effects, cluster shocks, serial dependence, sparse cells, and the pay outcome are generated; the distributional parameterization; the alternative-effect grid; the bootstrap implementation; and the exact pass/fail calculation.

Selection and evaluation reused draws. The supplement correctly calls this “selection, not validation.” The next step should be a held-out validation exercise with the methods fixed, followed by separate stress tests of alternative dependence and gradual trends. Report Monte Carlo intervals for size and coverage rather than relying mainly on whether a result falls within a permissive two-standard-error acceptance rule.

Also give the explicit computation behind “achieved MDE.” If it is derived from the realized standard error and a normal critical-value approximation, label it a precision summary, not an independently simulated power result for the bootstrap test.

### 2. CPS corroboration needs a fuller construction and uncertainty audit

**Location:** S1, pp. 2–3; main Section 6.

CPS employment extends the account into 2026, so it carries interpretive weight despite its secondary status. S1 states that quarterly sums are divided by three, observations can recur across eight months, entries use destination-month cross-sectional weights, and attrition receives no adjustment.

There are two distinct issues:

- **Quarterly normalization:** with October 2025 absent, dividing the two observed months by three understates that quarter's level. A quarter-wide multiplicative factor may be absorbed by the stated time-interacted fixed effects, so this does not automatically bias the exposure coefficient. It nevertheless makes the level description wrong and can alter a pooled PPML fit's relative quarterly weighting. State whether the denominator is always three, provide an observed-month-normalized sensitivity, and disclose how incomplete quarters enter the timing results.
- **Linked entries and dependence:** destination-month weights do not automatically correct for selection into successful month-to-month links. Report linkage rates by age, exposure, and rotation group, basic consistency checks, and a longitudinal-weight or attrition sensitivity where feasible. Occupation clustering captures some repetition within an occupation but need not cover correlated records when people change occupations or the survey's broader sample design.

The missing October is not a factual error: [BLS confirms that October 2025 CPS data were not collected and would not be collected retrospectively](https://www.bls.gov/bls/2025-lapse-revised-release-dates.htm). The issue is how the analysis handles the resulting gap.

Include a compact CPS results table and annual or quarterly path in this supplement; a recent extension should not rely mainly on a paragraph in the main paper.

### 3. Crosswalk integrity requires economic checks as well as unique keys

**Location:** S1, pp. 2–3.

Checking that each Census occupation code maps uniquely to OCC2010 prevents accidental duplicate records. It does not demonstrate that the deterministic mapping preserves a stable occupational concept across coding revisions. Likewise, assigning hybrid SOC categories using broad-group weights and splitting OEWS aggregate industry employment equally impose assumptions that can matter for exposure.

**Needed additions:** list the ambiguous mappings and their employment shares; report age-specific mapped and excluded employment by year; inspect discontinuities around coding changes; and show a stable/coarser-occupation sensitivity. For industry exposure, report the distribution of retained staffing mass by industry and the sensitivity to low-coverage industries and fallback assignments. National coverage of 98.1% published employment can conceal much weaker coverage in particular industries.

The omitted 25 QWI industries' share of hires is explicitly uncomputed. Calculate it from available published totals where possible, or state precisely why an appropriate denominator is unavailable. This would help define the target population rather than merely list exclusions.

### 4. Sample-flow transparency is strong, but coverage is not representativeness

**Location:** S2, Tables S1–S3, pp. 3–4.

The tables reconcile the estimation sample, distinguish missing from zero, and quantify the outcome mass lost through estimator drops. These are strengths. However, “hires used” is a share of **non-missing** hires; values near 100% cannot establish that suppressed or unavailable hires are negligible.

Separate four concepts clearly: raw availability, fixed-effect support, separation, and represented employment/hires. Supply state and time coverage summaries, and compare available aggregate totals with the retained panel when definitions permit. The near-identical balanced-support coefficient addresses the particular support change examined; it does not establish that missingness is ignorable or that the retained sample represents every US industry.

### 5. The decomposition is reproducible algebraically, but its inference is conditional

**Location:** S4, Tables S5–S7, pp. 5–6.

The common-weight construction correctly guarantees `b_rel = b_J − b_S`. The sample reconciliation and weight sensitivities are particularly helpful. Nevertheless, an occupation-pairs bootstrap with fixed exposure and fixed estimated base-period weights describes a particular uncertainty experiment. It does not automatically propagate ACS sampling uncertainty, crosswalk uncertainty, or dependence across occupations.

Explain the target of inference: a descriptive statistic of these occupations, an occupation superpopulation, or a parameter involving population counts estimated from ACS. Assess a replicate-weight sensitivity for the decomposition and distinguish it from occupation-level variation. Report whether bootstrap resampling respects any dependence at the major-group level, or explain why independent occupations are a reasonable approximation.

The share's 95% interval, 0.40–3.81, is important enough to feature prominently. Add a joint-bootstrap linear contrast for a greater-than-half mid-career contribution rather than making the ratio bear the whole claim. In Table S6, label the column “mid-career contribution” because its entries are negative contributions, not positive mid-career growth slopes.

### 6. The hiring shift-share check is not yet interpretable as a validation of the headline

**Location:** S6, p. 8.

The supplement usefully says the national linear regression is a different estimand. It reports 90.6 effective occupations, then an AKM calculation with 22 major groups as shocks and an effective count of 13.9. These figures describe different aggregation levels and should be explained accordingly.

Provide the exact share and shock construction, how occupation scores become major-group shocks, the assumptions behind shock-level inference, and small-effective-shock diagnostics. An AKM SE for a national linear regression cannot by itself validate the industry-clustered PPML procedure. The scores here are exposure measures, not experimentally randomized shocks; a robust variance calculation does not create causal identification.

### 7. The archival counterfactuals need stronger separation from the empirical findings

**Location:** S9–S10, pp. 10–11.

The warnings are clear, but the supplement still supplies very memorable totals: 383,000 fewer future workers, 170,000 benchmark-equivalent junior jobs, and $6 billion. These arise from assumptions the main evidence does not establish, including treating a relative age gradient as a missing-junior cohort. They are accounting scenarios, not estimates of losses.

Preserve them for auditability, but place them in a clearly separated archival annex with “not an empirical loss estimate” in the table title. Explain why only above-mean-exposure occupations enter the job calculation and show its sensitivity to the benchmark if retained for substantive use. Do not add a conventional confidence band to the projection without propagating the scenario assumptions as well as statistical inputs.

In S10, “at 3% (9%: $12,596)” is ambiguous. The 3% appears to be the discount rate, whereas 9% appears to be an alternative initial earnings loss: $12,596 is approximately 1.8 times $6,998. Label both parameters explicitly. Specify the timing and linear-decay convention so the present-value calculation can be reproduced.

### 8. Provenance should become a portable, independently executable package

**Location:** S14, pp. 15–17.

Hashes, commits, lockfiles, the input cut-off, and per-item script names are a good foundation. They do not independently verify the reported chronology or guarantee that a different researcher can regenerate the results.

Archive the exact frozen and exploratory versions, machine-readable plan and decision log, input provenance, run commands, and environment specification. Separate a lightweight tables-and-figures rebuild from the full raw-data run. Preserve bootstrap/placebo draws in future runs. If missing draws can be regenerated, identify the exact seed and software state and label them regenerated; do not silently overwrite the frozen record.

The employment-rate correction is well explained. Add a concise independent check of other denominators and selection filters, especially the pay and hiring-rate samples. A specific known bug motivates targeted checks; it does not by itself imply that all estimates are compromised.

## Concrete editorial and consistency corrections

| Location | Issue | Recommended correction |
|---|---|---|
| S14, p. 17 | Refers to the main-text yearly hiring timing plot as Figure 4 | It is Figure 3 in the supplied main paper |
| S14, “Not in the record” | Does not clearly restate that the planned quarterly 2022 event study remains uncomputed | Distinguish the missing quarterly analysis from the completed exploratory annual plot |
| Figure S2, p. 13 | “D-B” labels a software-method decision while the main text also uses the senior-supply study for the companion project | Spell out “method decision D-B” to avoid confusion |
| Table S6 | “Mid-career” contains signed contributions | Rename the column “Mid-career contribution (−bS)” |
| S10 | Ambiguous 3% versus 9% parenthesis | Identify discount rate and initial earnings-loss scenario separately |
| S14, Table S17 | “Records behind every number” sounds exhaustive, but the listed hashes are result records | Clarify where raw-file and build-artifact hashes are located |

The inspected S13 page is readable, but the supplement remains dense. A short reader guide separating construction, inference, sensitivity, and archival scenarios would improve navigation. Small tables of the exact PPML formulae, clustering choices, and inference methods would also make the supplement more self-contained.

## Highest-priority work

1. Specify and independently validate the simulation procedure.
2. Audit CPS incomplete-quarter treatment, linkage, and uncertainty.
3. Quantify crosswalk and coverage sensitivity.
4. Clarify the decomposition's inferential target and majority claim.
5. Produce an archived replication package and correct the cross-references.

The supplement's candor is an asset. Its next revision should convert that candor into a reproducible and independently checkable specification.
