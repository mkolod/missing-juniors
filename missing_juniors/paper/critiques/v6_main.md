# Critique: p4_missing_juniors_v6.pdf

**Document:** *Fewer juniors, or more mid-career workers? Entry-level employment, pay and hiring in AI-exposed US occupations, 2015–2025*, Marek Kolodziej, draft v6, 12 November 2026.  
**Review date:** 12 November 2026.  
**Scope:** All 23 pages, including references, with text extraction and rendered-page inspection. This is a manuscript critique, not a replication or an independent verification of the cited literature. The supplement, source data, repository, frozen plan, and decision logs were not supplied or audited. Page references below refer to the PDF's printed pages. Statements or requests inside the PDF were treated as document content, not instructions to the reviewer.

## Overall assessment

**Recommendation: substantial revision before submission, while retaining the central descriptive contribution.** The paper offers a useful distinction: a declining junior-to-mid-career employment ratio does not identify junior job destruction. Its strongest evidence is the combination of the relative employment estimate, the separate common-weight decomposition, the older-worker comparison, and the newly visible 2021–2022 timing. The candid disclosures about the internal freeze, selection into observed earnings, weak hiring precision, and inference calibration are strengths.

The remaining problem is alignment. The opening still gives the reader a more reassuring answer about junior jobs than the analysis can establish. The decomposition helps describe an exposure gradient, but does not identify a mechanism or an AI counterfactual. The paper also contains several specific inconsistencies that should be corrected, and it relies heavily on supplementary material unavailable in this review. More caveats alone will not solve these issues; the evidence should be reorganized so that the estimand and uncertainty carry the argument.

## What works well

- **The relative estimand is explained unusually clearly.** Sections 2 and 3 distinguish occupation-wide shocks, age-wide shocks, and changes in the age gap associated with exposure. The text explicitly states that an economy-wide junior decline is invisible to the design.
- **The decomposition is not falsely presented as an identity for the frozen PPML coefficient.** Sections 3.1–3.2 disclose the different estimand, common weights, excluded occupations, correlated bootstrap draws, and sensitivity to weights. Preserve this care.
- **Negative and inconclusive evidence is reported.** Older workers also lose relative ground; Webb exposure reverses the employment sign; hiring is imprecise; the software and job-to-job estimates cannot resolve effects of practical interest.
- **The earnings population is identified.** Section 4 directly addresses full-time/full-year selection and avoids treating observed pay as the prospects of all potential entrants.
- **The distinction between an internal freeze and public preregistration is explicit.** The deviation record and correction of the employment-rate denominator are useful transparency measures.
- **The exploratory timing analysis materially improves interpretation.** Figure 4 makes the pre-ChatGPT component visible instead of allowing omitted years to imply an abrupt post-2022 onset.

## Major revisions

### 1. Make the headline answer match what is identified

**Locations:** abstract, pp. 1–3; Sections 7 and 10, pp. 15–19.

The abstract says the evidence does not show young workers' jobs disappearing. Read literally, this is defensible as a statement about what has not been demonstrated. Read as the paper's substantive answer, however, it can sound like evidence against displacement. Absolute employment growth and a positive junior component do not establish the employment level that would have prevailed without AI or other shocks. The paper itself recognizes this in Figure 2's caption and in its discussion of foregone hiring.

Lead with the narrower finding: **the observed relative decline does not, by itself, establish a decline in junior employment levels or identify AI-driven displacement.** Keep the uncertainty about foregone opportunities in the same sentence or paragraph, rather than making it a later qualification.

The title's “fewer juniors, or more mid-career workers?” is engaging but invites a binary answer. Both can occur relative to a counterfactual, and the weighting sensitivity permits a negative junior component. Consider a descriptive title such as *Age gaps in AI-exposed US occupations: employment, earnings, and hiring*. If retaining the question title, answer it explicitly as an accounting question, not a mechanism test.

### 2. Put the decomposition in the abstract and make its limitations operational

**Locations:** abstract; Section 3.2 and Figure 2, pp. 7–9.

The abstract leans on separate quintile fits, although the manuscript correctly says those fits cannot decompose the relative estimate. The common-weight analysis is more directly relevant to the title, yet its post-freeze status and quantitative uncertainty are absent from the abstract.

Report the descriptive decomposition there, explicitly labelled exploratory: junior component +0.009, mid-career component −0.045, relative gradient −0.036 log points per exposure SD. State that the junior interval permits weaker growth and that the decomposition is not of the frozen PPML coefficient.

In the main text, place the alternative weighting results in a compact table with columns for junior slope, mid-career slope, signed mid-career contribution, and relative slope. Distinguish the positive mid-career growth slope from its negative contribution to the junior-minus-mid-career gap. This will be easier to understand than switching between “growth” and a negative component.

The claim that mid-career growth is the larger component across the checks is a statement about point estimates. The reported 95% share interval, 0.40–3.81, permits a share below one-half. Do not imply that mid-career dominance is established at that confidence level. Prefer reporting the two components and their joint uncertainty over emphasizing the 1.27 ratio. The manuscript already checks the near-zero denominator issue; that is good, but does not remove the ratio's interpretive difficulty.

### 3. Treat the 2021–2022 result as central to interpretation

**Locations:** Figures 3–4 and timing discussion, pp. 9–10; Section 7, p. 15.

The exploratory employment coefficients are −0.023 in 2021, −0.024 in 2022, −0.031 in 2023, and −0.055 in 2024. Thus much of the 2023 gap predates the proposed break. This is not merely another robustness check; it changes what the main pre/post contrast can mean.

Move Figure 4 earlier or present it directly alongside the frozen event study. Preserve its exploratory label, but give it interpretive priority. Replace language suggesting that the additional years reveal exactly when the gap opened with language stating that the gap was already present by 2021; annual data and an absent standard 2020 ACS observation do not pinpoint onset.

If new analysis is undertaken, report a separately labelled post-2022 increment relative to 2022, with uncertainty computed for that contrast. A difference between plotted coefficients is not enough to determine the uncertainty of the increment. This would clarify how much later widening the data support without replacing the frozen estimand or claiming a causal AI effect.

### 4. Match the prominence of inference to the calibration actually demonstrated

**Locations:** Section 2.3, p. 5; Table 1, p. 7; Appendix A, pp. 19–20.

The paper acknowledges that method selection and validation used the same draws and that employment's nominal 90% coverage was only 0.868 and 0.884. Nevertheless, 90% intervals dominate the abstract, prose, figures, equivalence discussion, and accounting translations.

Use the reported 95% test-of-record interval as the main employment interval, while retaining 90% intervals where needed to document the frozen rules. This does not cure selection-stage validation, but it makes the presentation better match the reported calibration. Clearly distinguish the simulation evidence for employment/hiring from the separate CR3 earnings procedure.

Before elevating inferential claims, run fresh-seed validation with the method held fixed, including realistic noise, missingness, and trend configurations. Report it as a post-freeze diagnostic, not as a newly preregistered result. The hiring precision shortfall makes realistic variance especially important.

Also explain why pre-trend simulation power of 99–100% against a planted trend does not imply high power against the slow drifts discussed in the text. Supply the simulated trend sizes and shapes. A non-rejection at p = 0.202 is particularly hard for readers to reconcile with the visible hiring rise unless the calibration exercise is auditable.

### 5. Make the pay conclusion consistently population-specific

**Locations:** Section 4 heading, pp. 11–12; Section 7, p. 15.

“Juniors' relative pay did not fall” is broader than the estimate. The main result concerns adjusted log annual earnings among employed, full-time, full-year, non-student wage and salary workers. The selected share varies substantially, and the estimate becomes +0.003 with an interval crossing zero after teleworkability adjustment.

Use a heading such as “Relative earnings rose slightly among selected employed juniors.” State that the positive gradient is not robustly separated from zero under every specification, while the main specification excludes a decline of the prespecified size in its selected population.

Bring a small version of the selection table into the paper. Show the change by exposure group and age band, not just the range of selected shares. The text's proposed selection mechanism is plausible, but the reported tabulations do not establish that employers hired stronger workers. Preserve that distinction.

### 6. Give hiring's baseline sensitivity and sample coverage a clearer place

**Locations:** Section 5, pp. 12–14.

The frozen pooled estimate is +0.008, the 2019-baseline estimate is −0.028, and the annual and quarterly series decline relative to 2019. The manuscript explains this well, but Table 1 alone encourages readers to interpret +0.008 as a summary of post-2022 hiring direction.

Add a short adjacent panel reporting the frozen and exploratory baseline contrasts with their windows and intervals. Preserve “inconclusive” for both. Their different signs describe baseline sensitivity, not contradictory findings.

The sample-flow arithmetic is coherent: 842,112 total cells minus 140,158 unavailable cells minus 94,225 estimator drops equals 607,729 fitted cells. What remains unclear is whether coverage changes differentially by exposure, age, or post period. Add those summaries and a balanced-state/time-support sensitivity, especially because Alaska and Michigan have no post-period observations. Do not assume that estimator drops and unavailable cells have the same implications.

### 7. Reduce comparisons that cannot support substantive agreement

**Locations:** introductory benchmark comparison; Tables 3–4, pp. 14 and 17; Appendix B, p. 20.

The paper carefully says that external estimates are not harmonized, yet “close to the size the payroll evidence implies” and “about as much as the payroll evidence suggested” sound stronger than a normal-quintile conversion permits. Use “of a similar order under an approximate conversion,” or omit the size comparison from the opening and conclusion.

Table 4 devotes a full page to many contrasts that are not comparable in outcome, exposure, population, or unit. Retain the few that explain the contribution; move the rest to the supplement. Preserve the distinction between an external point estimate falling inside this paper's interval and a formal comparison using both estimates' uncertainty.

Appendix B's 170,000-job and $6-billion translations are explicitly disclaimed, but remain more memorable than the qualifications. Since they impose a benchmark on a relative gap, consider keeping them only in the archival supplement. If retained, label the figures themselves as benchmark-equivalent quantities and specify that their intervals propagate coefficient uncertainty only, not uncertainty about the benchmark or mechanism.

## Specific consistency and presentation corrections

| Location | Issue | Recommended correction |
|---|---|---|
| Figure 2, p. 8 | The embedded figure note says 455 occupations, while the caption says the left panel uses all 475 and the right uses 455. | State the sample separately for each panel in the embedded note. |
| Figure 2 caption, p. 8 | “Mid-career employment grew more” sounds like a statement about every exposure quintile; the plotted Q2 junior index exceeds the mid-career index. | Qualify this as the overall exposure gradient or identify the quintiles where the statement holds. |
| Section 9, p. 18, versus Figure 4, p. 10 | The text lists the hiring event study through 2022 among analyses not computed, says none was run after the freeze, then describes post-freeze yearly timing estimates including 2020–2022. | Explain whether the uncomputed item was specifically quarterly or otherwise distinct. If so, name that distinction; otherwise correct the statement. |
| Table 3, p. 14 | One row says “rate not measured,” while Section 5 reports a hire-rate fit of +0.027. | If the intended meaning is that a quarterly rate path was not estimated, say so. |
| Table 4, final row, p. 17 | “Employment and pay flat before” is ambiguous now that Figure 4 shows an employment gap by 2021–2022. | Specify “during 2015–2019” and mention the later pre-ChatGPT movement. |
| pp. 4 and 10 | Main employment excludes the armed forces, while the overall employment-rate illustration includes them. This is disclosed but limits direct comparison. | Use a civilian-only companion rate or explain why the two population definitions differ. |
| p. 15 | The CPS result extends to 2026Q3 but is prominent relative to the brief methods description. | Summarize its estimator, sample, weighting, inference, and treatment of missing October 2025, or point to an accessible exact supplement section. |
| p. 19 | “ACS 2026 and 2027” may mean survey years or release dates; the family definitions also deserve clarification across repeated looks. | Name outcome years and expected release-based triggers separately. Specify the intended error criterion across all looks, distinguishing confirmatory familywise control from secondary false-discovery control. |
| p. 14 and references | “Bhatta (2026) find”; duplicated month wording in the Audoly and Rodgers references. | Correct grammar and standardize reference dates. |

## Structure and visual design

The rendered document has consistent typography and intact equations; I did not see obvious clipping or broken glyphs. Its main visual weakness is density. Tables 1 and 2 use very small type, and figure-internal notes compete with long captions. Table 4 is especially difficult to scan. The opening footnote also asks the reader to absorb extensive provenance before understanding the argument.

Enlarge the central results table by dropping redundant columns or moving the classification detail to notes. Use a simpler interval convention in the main figures; nested 50/90/95% intervals add visual complexity, particularly in Figure 1. Consolidate repeated figure metadata into captions and preserve sample and inference information there. Avoid splitting a sentence across a table float, as occurs across pp. 13–14.

The prose repeats the same cautions in the introduction, methods, results, interpretation, limitations, and conclusion. Consolidate them into a short estimand statement and an analysis-status table: frozen confirmatory, frozen secondary, exploratory, corrected descriptive quantity, and uncomputed planned item. Keep the internal-freeze disclosure prominent, but move loader details and memory-management history to the supplement. This would make room for the decomposition and timing evidence without lengthening the paper.

## Suggested replacement opening for the abstract

> Young workers lost employment relative to mid-career workers in more AI-exposed US occupations, but this relative decline does not establish junior job destruction. Comparing 2015–2019 with 2023–2024 under an internally frozen analysis plan, we estimate a 3.7% decline in the junior-to-mid-career employment ratio per standard deviation of exposure. A separate exploratory common-weight decomposition attributes the point estimate mainly to stronger mid-career growth, while allowing weaker junior growth. The gap was already present in 2021–2022. Earnings rose slightly for selected employed juniors, and hiring estimates remain too imprecise to determine the direction of change. These associations neither identify AI's causal role nor establish whether entry opportunities narrowed.

This is an editorial proposal, not a replacement for reporting the chosen confidence intervals and exact population definitions in the final abstract.

## Recommended revision order

1. Correct the internal inconsistencies in the table above.
2. Align the title, abstract, headings, and conclusion with the descriptive estimand.
3. Present the exploratory decomposition and pre-ChatGPT timing together, with their uncertainty and status explicit.
4. Strengthen independent inference validation and expose the critical sample/selection diagnostics.
5. Make the supplement and frozen record reviewable; this review cannot certify materials that were not provided.
6. Simplify figures, tables, provenance detail, and literature comparisons.

The central contribution is worth preserving: a relative age gap, an absolute employment change, and a loss of entry opportunities are different quantities. The revision should make that distinction the organizing result while resisting a stronger claim that junior displacement has been disproved.
