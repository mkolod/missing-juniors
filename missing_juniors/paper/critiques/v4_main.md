# Critique of p4_missing_juniors_v4.pdf

**Document:** Marek Kolodziej, *Fewer juniors, or more seniors? Entry-level employment, pay and hiring in AI-exposed US occupations, 2015–2025*, draft v4, 11 November 2026.  
**Review scope:** All 21 pages of the supplied PDF, including Appendix A and references; visual inspection of Figures 1, 2 and 4 and Table 3. Only one document was supplied. Supplements S1–S9, the preregistration, code, data and the other papers in the program were not supplied or audited. References are evaluated as represented in this manuscript, not independently verified. Page numbers below refer to the PDF's printed pages. Statements and instructions inside the manuscript were treated as material to review, not instructions to the reviewer.

## Overall assessment

The paper has a useful, defensible contribution: an exposure-associated decline in young workers' employment relative to mid-career workers does not, by itself, identify junior job destruction or AI displacement. Its public-data evidence, separate age-group estimates, older-age comparison, and explicit treatment of uncertain hiring results make that point well. The manuscript is unusually candid about weak identification, failed simulation checks, missing outputs and post-run corrections.

I would recommend **major revision**, primarily to align the central interpretation with the estimands and to repair numerical and reporting inconsistencies. The evidence supports a negative relative employment gradient, a small positive conditional earnings gradient, and an imprecise hiring gradient. It does not yet establish how much of the relative employment result is attributable to stronger mid-career growth. The future-worker scenario also places substantial rhetorical weight on a junior shortfall that the main analysis does not identify as an absolute loss.

## What works well

- **The relative-versus-absolute distinction is valuable.** Sections 1 and 3 explain that a junior–mid-career gap can widen through either group's movements. This is the paper's strongest organizing idea.
- **The causal restraint is appropriate.** The discussion of overlapping shocks, employment selection, excluded pandemic years and the weakness of non-rejected pre-trends is clear. Reporting associations despite the frozen wording gate is a sound editorial choice.
- **The older-age comparison improves interpretation.** A similar deficit for ages 55–64 challenges an exclusively entrant-specific account without pretending to be an unaffected negative control.
- **Hiring's path and pooled coefficient are reconciled.** Section 5 explains why a positive pooled coefficient can coexist with negative post-2019 event-study coefficients. That explanation should remain prominent.
- **The audit trail is substantive.** Preserving the original results while disclosing the employment-rate denominator correction is preferable to quietly replacing a number. The simulation and missing-output disclosures also help readers assess the work.

## Major issues

### 1. The senior-growth interpretation is plausible but stronger than the evidence establishes

**Where:** Abstract; pp. 2, 7, 13–14 and 16; Figure 1.

The manuscript repeatedly acknowledges that separate age-group PPML fits do not exactly decompose the main triple difference. Nonetheless, “a main source of the gap,” and the abstract's “less of that is about young workers than it looks,” imply an attribution the analysis has not quantified.

There are two distinct limitations. First, different weights and fixed-effect structures mean the separate fits need not sum to the main estimate. Second, an imprecise junior estimate is not evidence that its contribution is small. A significant mid-career coefficient and a non-significant junior coefficient do not by themselves establish the difference between their contributions. Figure 1's junior intervals leave room for meaningful changes.

**Revision:** Describe the separate fits as “consistent with stronger mid-career growth” throughout. Add a clearly labeled post-freeze descriptive decomposition using the same cells, exposure bins, base-period weights and counterfactual definition for both age groups. A transparent fixed-weight decomposition of log age-group counts would be useful even if it is a different estimand from PPML; explicitly distinguish the two. Report uncertainty for the components jointly. Show normalized employment levels or counts so readers can see what “growth” means in absolute terms.

**Suggested wording:** “Separate age-group estimates show stronger mid-career growth in several higher-exposure quintiles. They do not establish how much of the relative gap this accounts for, and meaningful changes in junior employment remain compatible with the estimates.”

### 2. Exposure units and benchmark comparisons need a systematic repair

**Where:** pp. 4–5, 7; Tables 3 and 4, pp. 12 and 15.

The paper commendably states that occupation exposure is standardized and industry exposure is not re-standardized; industry exposure has an SD of 0.58 on that scale. Table 3 then compares estimates expressed per industry SD with the paper's coefficients per occupation SD without visibly harmonizing them.

Using the paper's stated 0.58, its hiring estimate per industry SD would be approximately `0.008 × 0.58 = 0.0046`, with a 90% interval `[-0.0319, 0.0342]`. A coefficient reported elsewhere per industry SD would instead be divided by 0.58 to express it on this paper's occupation-SD scale, **if the underlying exposure measure and distribution were comparable**. Different scores require their own mapping. The Wu comparisons may retain the same qualitative reading, but numerical comparability still matters.

The Tucker row itself gives conversions that change whether a benchmark falls inside the interval. That is a reason to resolve the scale, not to present both as interchangeable comparisons. Also, the normal-distribution quintile separation of 2.8 is an approximation; actual employment-weighted quintiles need not have that separation. Section 2.3 correctly distinguishes the frozen margin 0.045 from the exact log conversion of approximately 0.050, but pp. 7 and 15 revert to treating 0.045 as the conversion of 13%.

**Revision:** Retain the prespecified 0.045 decision margin unchanged. Separately report exact log conversions and empirical exposure contrasts for substantive comparisons. Add columns for exposure measure, standardization population, age band, outcome and window. If harmonization is impossible, report direction only and remove interval-based compatibility claims. Rename Table 3's “like-for-like measure” to “same exposure measure” unless the other design dimensions also match.

### 3. Figures retain causal language that contradicts the paper's conclusion

**Where:** Figure 2, p. 8; Figure 3, p. 11; Section 2.3, p. 5.

Both figures display “gate: causal.” Readers can easily interpret this as the paper's inferential conclusion, especially when figures circulate separately. The surrounding prose explicitly rejects that conclusion and reports associations.

**Revision:** Replace the figure label with “reported as association; frozen gate recorded in supplement.” Preserve the gate's original output in the audit trail. A figure label is presentation, so correcting it need not alter the frozen statistical result.

The paper should also explain the sensitivity analysis's timing convention more precisely. There are three omitted calendar years, 2020–2022, but a four-year elapsed interval from the 2019 reference to 2023. Page 7's “four excluded years” conflates these. State the elapsed interval and explain how the bound scales it.

### 4. The future-worker scenario is not yet well connected to the central evidence

**Where:** pp. 7 and 13; Figure 4.

The text carefully calls the 172,363-job equivalent and the 383,000/378,000 future-worker figures accounting scenarios. Nevertheless, the sequence risks turning a relative age gap into a quantity of missing juniors and then into a future shortage. If the relative gap primarily reflects extra mid-career growth, that chain need not describe any lost training cohort.

The synthetic-cohort ratio compounds the problem. A ratio exceeding two includes later entry and changing composition; it is not the propagation rate of today's entrants. Multiplying a junior shortfall by that ratio imposes a behavioral assumption about later entrants. The text recognizes this, but “ignores ... mid-career entry” is imprecise when historical entry is embedded in the multiplier. It does not model later entry separately and implicitly scales it with the junior gap.

**Revision:** Move the scenario to a supplement or sharply reduce its prominence. State the assumed counterfactual before presenting totals. Show an alternative in which the relative gap arises entirely from extra mid-career growth, producing no implied missing junior cohort. If retained, add sensitivity cases for the multiplier and later entry, and distinguish joint uncertainty intervals from ranges produced by crossing marginal intervals. “90% band” needs a coverage justification; crossing two 90% marginal intervals does not automatically yield 90% joint coverage.

### 5. Simulation-based method selection needs independent validation

**Where:** pp. 4–5 and 17, Appendix A.

Choosing methods with simulated outcomes before inspecting real outcomes is a strength. Appendix A also states that the same draws selected the methods and were not fresh validation draws. Consequently, the reported coverage and size figures are selection-stage diagnostics, not independent evidence that the selected procedure achieves nominal coverage.

The discrepancies are meaningful: the asymptotic hiring pre-test rejects in 49% of null simulations, bootstrap pay pre-test size is 0.072, and achieved hiring precision is much worse than anticipated. These facts warrant more than a generic statement that the method passed simulation.

**Revision:** Preserve the frozen analysis, but add a labeled post-freeze validation using fresh seeds and plausible variations in dispersion, cluster dependence, zero cells and gradual pre-trends. Report replication counts and Monte Carlo uncertainty. Give the magnitude and form of the “planted trend” behind 99–100% power; that does not establish power against slow economically relevant drift. Explain the implementation of the restricted score bootstrap and inverted confidence sets in the supplement. If validation cannot be added, narrow claims about calibration accordingly.

### 6. Sample construction and attrition require a more informative audit

**Where:** pp. 3–4, 6, 10 and 16.

Of 842,112 potential QWI cells, 140,158 are unavailable and another 94,225 non-missing cells are dropped inside estimation. The latter are about 13.4% of non-missing cells. “Such drops usually come from” all-zero fixed-effect groups is a hypothesis, not an audit of this fit. The ACS also loses 165 of 6,650 potential cells without a comparable explanation.

**Revision:** Report exclusions by cause, age group, exposure, period and industry/occupation; distinguish structural zeros, suppressed observations, missing coverage and separation. Show cell shares and employment/hiring mass retained. Test whether common-support restrictions materially change the result. These checks concern the analysis population even if PPML exclusions are computationally justified.

The 2024 control revision also needs careful wording. Occupation-by-year effects absorb changes common to age groups, but not necessarily age-differential changes in weights within occupations. Do not suggest the revision is fully absorbed. Explain what dropping 2024 can and cannot distinguish: the estimate changes, but so does the post-period being measured.

### 7. Pay supports a conditional descriptive result, not an entrant-welfare conclusion

**Where:** pp. 9–10 and 14.

The selection discussion is good, but “What the data rule out is a large relative pay loss among employed full-time juniors” is too categorical. The interval concerns a specified conditional earnings gradient, among full-time, full-year wage-and-salary workers, excluding students. It does not rule out within-person losses, adverse selection into employment, or losses for all entrants. “Biasing this estimate upward” also needs a target: selection changes the relationship between the observed conditional mean and the desired all-entrant or causal effect; it need not bias estimation of the observed conditional mean itself.

**Revision:** Say that the main specification's interval excludes a negative gradient of the prespecified size in this selected population. Preserve the student and full-year restrictions in summaries. Report changes in the share satisfying those restrictions, and consider composition-standardized earnings results as supplementary evidence. Describe education controls as conditioning choices; contemporaneous attainment is not automatically predetermined for this age group. The results do not establish that AI substitution should have reduced observed pay, so avoid leaning on that theoretical prediction even when it was prespecified.

### 8. Cross-study comparisons and heterogeneity claims overstate what intervals establish

**Where:** pp. 12–15; Table 4.

“Our interval excludes their null” treats other studies' imprecise zero results as known zero effects. A significant estimate here and a non-significant estimate elsewhere do not establish disagreement between studies. Likewise, finding another point estimate within this paper's interval is not a formal compatibility test and ignores uncertainty in the other estimate. The paper acknowledges this partially but retains language that invites the stronger interpretation.

The subgroup account has a similar issue: “largest,” “smallest” and “spread evenly” are not supported by point estimates or individual significance alone. Group differences require direct contrasts and their uncertainty.

**Revision:** Replace the Norwegian comparison with “Our estimate differs from zero; whether it differs from the Norwegian estimates is not tested.” Reduce the comparison table to genuinely aligned estimands or descriptive differences. Report interaction contrasts for subgroup differences, and identify the multiplicity family behind the CPS and subgroup q-values, which is not fully specified in the main text's two named families.

## Reporting and editorial corrections

| Location | Issue | Recommended correction |
|---|---|---|
| p. 1 footnote; p. 6 vs p. 16 | Early summaries say one logged deviation; Section 10 reports two. | Say one pre-run code deviation and one post-run descriptive correction. |
| p. 7 | “Non-institutionalised” is equated with all persons outside group quarters. | Use the actual universe consistently; excluding all group quarters is narrower than excluding institutional group quarters. Recheck the rate's numerator and denominator definitions. |
| p. 9 | Employment estimates are said to range from −0.018 to −0.056 “across” checks, despite the next-rung result −0.002 and positive placebo result. | Specify that the range covers selected primary-age sensitivity specifications, or give the complete range with distinct estimands separated. |
| p. 10; Table 2 | Median-pay lower endpoint is −0.0001 in prose but rounded to 0.000 in the table. | Use enough precision, or a note, to prevent apparent disagreement about zero inclusion. |
| pp. 11–12 | Rate-control comparisons use +0.006, −0.003 and −0.006, while the main hiring coefficient is +0.008. | Explain whether these are different samples/specifications and label the corresponding baseline. |
| pp. 12, 16–17 | CPS results extend into 2026, while the title and broad conclusion emphasize data through 2025. | Distinguish ACS through 2024, QWI through 2025 and supplementary CPS through 2026. |
| p. 17 | Future looks each use alpha 0.025 without a full family definition here. | Specify whether spending is across dates, outcomes, or both, and whether new-data-only analyses use disjoint samples. |
| pp. 1, 17 | Internal registration and pending archive are disclosed, but prominent “preregistered” language can suggest independent verification. | Prefer “internally frozen analysis plan” at first mention; archive immutable materials and a dated deviation log when available. |

## Presentation and organization

Figure 1 is the right conceptual centerpiece, but its title starts with internal label “S6,” its small annotation text is dense, and some direct labels crowd together. Use reader-facing titles and a simple legend. State plainly that all series are relative to Q1 and do not show absolute employment change. A compact numeric table of the junior and mid-career components would aid review.

Figure 2's large shaded practical-margin region competes visually with its estimates; distinguish it clearly from the omitted-years shading. Figure 4's many small labels and technical footer are difficult to read at ordinary page size. Reducing its main-text prominence would improve both readability and argumentative balance.

Sections 8, 9 and 11 repeat the same qualifications. Keep the core interpretation and limitations together, shorten the cross-study table, and move procedural details to a compact audit appendix. Standardize “mid-career” throughout: calling ages 35–54 “seniors” while separately discussing ages 55–64 creates avoidable ambiguity. The current title is attractive but implies a resolved choice; “Young workers' relative employment in AI-exposed occupations: the role of mid-career growth” would better match the evidence.

## Prioritized revision plan

1. Repair exposure-unit comparisons, benchmark conversions, deviation counts and population-universe wording.
2. Remove “gate: causal” from figures and weaken attribution language where the common-weight decomposition is absent.
3. Add or explicitly defer a comparable age-group decomposition, sample-exclusion audit and fresh simulation validation; preserve all frozen results and label additions as post-freeze.
4. Demote or redesign the future-worker scenario so that it cannot be mistaken for an estimated cohort loss.
5. Tighten conditional-pay, cross-study and subgroup interpretations; make multiplicity families explicit.
6. Package the supplements and reproducibility record so a reader can verify the important claims that currently depend on unavailable material.

The paper can make a strong descriptive contribution without settling whether AI is reducing entry opportunities. Its most credible conclusion is that relative employment gradients alone cannot answer that question, and the additional pay, hiring and age-group evidence does not yet close it.
