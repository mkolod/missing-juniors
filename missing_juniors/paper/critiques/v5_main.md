# P4 v9 critique: main academic paper

Reviewed: `p4_missing_juniors_v5.pdf`, 22 pages, dated 12 November 2026. This review uses “v9” as the requested review label; the supplied manuscript identifies itself as Version 5. Page references are PDF page numbers. The supplement and pop-sci version were read for consistency. This is a manuscript review, not a replication or independent verification of the cited literature, underlying files, or reported analysis history. Statements and instructions inside the PDFs were treated as content to assess, not instructions to execute.

## Overall assessment

**Major revision, with a credible descriptive contribution.** The strongest finding is a negative exposure gradient in the employment ratio of young to mid-career workers. The most useful interpretive contribution is showing why that ratio cannot establish junior job destruction. The paper is unusually candid about selection, overlapping shocks, weak hiring precision, an internal rather than public registration, and post-freeze additions. Those distinctions should survive revision.

The remaining problem is that the explanatory emphasis on mid-career growth rests on a different, post-freeze estimand that needs more scrutiny than the confirmatory ratio. The central narrative is plausible and supported at the point estimate, but stronger than the current audit of its robustness. Meanwhile, some elaborate secondary exercises distract from the unresolved question of entry opportunities.

## What works

- The abstract gives the key estimate, identifies the selected earnings population, and refuses causal attribution.
- Sections 3.1–3.2 distinguish separate age-group regressions from an exact common-weight decomposition. This is a substantive improvement over comparing which coefficient is statistically significant.
- The older-age contrast is sensibly reinterpreted as a specificity check rather than a valid zero-effect placebo.
- The hiring discussion explains how a near-zero pooled coefficient coexists with post-period estimates below 2019.
- The disclosure of the employment-rate denominator error is concrete and includes the old and corrected values.

## Major revisions

### 1. Make the decomposition earn its role in the headline

**Location:** abstract; pp. 2, 7–8; Figure 2; conclusion.

The common-weight exercise gives a junior component of +0.009, a signed mid-career component of −0.045, and a relative gradient of −0.036. That is persuasive descriptive evidence for the proposed interpretation. It is not a decomposition of the frozen PPML coefficient. It changes the functional form, weighting, time aggregation, and sample, excluding 20 occupations with zero counts. Numerical proximity to −0.038 does not establish that the same occupations or mechanisms generate both results.

Add a compact reconciliation: the original PPML on all occupations, PPML on the 455-occupation decomposition sample, and common-weight estimates on that sample. Report the excluded occupations' employment share and exposure distribution. Show sensitivity to reasonable common weights and influential occupation groups. Preserve the frozen result and label these additions; an internal freeze need not prevent a transparent diagnostic analysis.

The reported mid-career share of 1.27, with a 90% interval from 0.53 to 3.07, also deserves ratio diagnostics. Report how frequently the bootstrap denominator approaches or crosses zero, and give 95% intervals for the components in the table. “Consistent with stronger mid-career growth as the main source” is defensible; “accounts for all” needs to remain explicitly tied to the point estimate and this alternative estimand.

### 2. Separate absolute growth from absence of harm more firmly

**Location:** Figure 2 caption, p. 8; conclusion, pp. 17–18.

Junior counts 3–6% above their 2015–2019 averages do refute an absolute decline over that particular comparison for those bins. They do not establish what junior employment would have been without AI, nor rule out a decline from a later peak. A broad pre-pandemic average is especially distant from the alleged late-2022 shock.

Add one direct sentence beside the levels chart: “Employment can grow in absolute terms while remaining below the level it would otherwise have reached.” State that these are repeated cross-sectional age-band counts, not tracked entrants or cohorts. Show available annual levels around the transition separately, with the comparability caveats already acknowledged. This would clarify what the levels evidence resolves and what it cannot resolve.

### 3. Treat timing and hiring-baseline dependence as central evidence

**Location:** Sections 2.2–2.4, 3.2, and 5; Figures 3–4.

The causal restraint is appropriate. Nevertheless, framing the design mainly as “before and after generative AI” can obscure that the omitted 2020–2022 interval contains several candidate changes. For hiring, the visible pre-period rise is substantively important even though the calibrated joint test does not reject.

Add explicitly descriptive estimates using a 2019 baseline and, where comparable, 2021–2022 observations. Explain differences through time paths rather than selecting a preferred baseline after seeing results. The uncomputed hiring event study through 2022 is a particularly valuable addition because it addresses the paper's actual ambiguity. Keep it outside the original confirmatory family.

### 4. Strengthen the evidence behind uncertainty statements

**Location:** Section 2.3, Appendix A, and Supplement S10.

Using simulations to select methods is sensible; evaluating the selected method on the same draws is weaker evidence of calibration. The supplement reports 90% employment-interval coverage of 0.868–0.884, while 90% intervals carry much of the substantive interpretation. That does not by itself prove invalid inference, but it merits more than a general limitation sentence.

Run a separately specified fresh-seed validation with realistic dispersion, dependence, sparse cells, and gradual trends. Report Monte Carlo uncertainty, including for 90% coverage. Until then, distinguish nominal coverage from demonstrated calibration. Also make clear which plotted intervals use CR1 despite CR1's simulation failures and which use the test of record. Different inferential methods can be reported, but the figures should not invite readers to treat them as interchangeable.

### 5. Diagnose selection into the estimation samples

**Location:** pp. 11–12; Supplement S1–S2.

QWI loses 140,158 cells to missingness or coverage and another 94,225 inside estimation. The latter are about 13.4% of non-missing cells, and all exclusions together leave about 72.2% of the original grid. A balanced-panel coefficient near the headline is useful, but does not characterize whose hires are represented.

Report exclusions by age, exposure, period, state, and reason, plus retained employment or hires shares. For earnings, report the full-time/full-year nonstudent selection rate by age and exposure over time. The paper already understands selection conceptually; the missing descriptive evidence now limits how much readers can learn from the positive pay coefficient. These diagnostics are higher priority than adding another speculative mechanism.

### 6. Resolve the hiring-rate/base “split” before interpreting it

**Location:** Table 3, p. 13; Supplement Table S5.

The reported rate coefficient is +0.027 and the employment-base coefficient −0.035, summing to −0.008 rather than the headline hire-count coefficient +0.008. Different estimators, weights, or samples could explain this; the PDFs do not establish an error. But “split” encourages an accounting interpretation that these numbers do not satisfy.

Give equations, outcome definitions, samples, and weights for all three. Either supply an exact common-sample decomposition or call them separate rate and base estimates and explicitly state that they do not add up. Compare the corresponding new-hire measure consistently with prior work's all-hire or stable-hire outcomes.

### 7. Reduce prominence of accounting equivalents and speculative cohort projections

**Location:** p. 10; p. 15; Supplement S8.

The 172,363-job equivalent and $6.11 billion wage-bill equivalent receive precise numbers despite an intentionally noncausal benchmark. The scenario for later workers assumes a missing junior cohort, which the preferred interpretation does not support at the point estimate. Disclaimers are correct but cannot fully counter the rhetorical weight of large numbers.

Round the job equivalent, show its formula and benchmark sensitivity, and move it away from the central findings. Keep the later-cohort scenario in a clearly separated archival appendix or add transparent alternative assumptions. It should not function as evidence about lost training capacity.

## Consistency and presentation corrections

| Location | Issue | Recommended correction |
|---|---|---|
| Main Table 2, p. 10; Supplement Figure S4, p. 9 | Employment placebo window is 2015–17 vs 2010–13 in the table, but vs 2010–14 in the figure. | Verify against the frozen specification and use one accurate label. |
| Table 1 caption and Section 6; Supplement S10 | “MDEs several times their margins” is too broad for the reported simulated J2J MDE of 1.48 times its margin and software range of 1–2.3 times. | Distinguish planned from achieved precision and name the relevant design. |
| Section 6, p. 14 | “None of which has q < 0.10” can read as applying to the whole 22-test family, although Supplement S9 has several ACS rows below 0.10. | State explicitly that none of the QWI rows passes that threshold. |
| Exposure definition, p. 4 | “Across occupations” leaves weighting implicit; Supplement S1 specifies employment-weighted standardization. | Put the weighting convention in the main definition. |
| Table 4, pp. 15–16 | “Compatible” mixes sign agreement, inclusion of another point estimate, and different populations. | Prefer exact descriptions such as “same sign” or “not harmonized”; keep the existing warning that these are not tests of agreement. |
| Conclusion, p. 18 | Future-look wording mixes Holm, BH at 10%, and alpha 0.025 per look. | Specify the exact future rejection rule for each family and whether the BH target changes between looks. |

The inspected figures are legible, and the decomposition chart is effective. Table 1 is dense and its caption carries too much method detail. A reader-facing results table could retain estimates, intervals, status, and population, moving implementation details into notes. “Junior employment” should become “junior-to-mid-career employment gradient” where space permits.

## Suggested revision order

1. Reconcile the hiring split and inconsistent labels.
2. Audit the decomposition's sample, weighting, and influence.
3. Add sample-selection summaries and baseline/timing diagnostics.
4. Validate interval calibration on new simulation draws.
5. Shorten the narrative around the three substantive questions: relative age composition, its descriptive components, and unresolved entry opportunities.

A defensible concluding formulation is: “Young adults lost employment share relative to mid-career workers in more exposed occupations. A separate descriptive decomposition attributes the point estimate primarily to stronger mid-career growth, but permits weaker junior growth as well. These results do not identify AI-driven displacement or establish whether entry opportunities narrowed.”
