# Critique of the academic paper — p4 v7

Reviewed: 12 November 2026  
Source: `p4_missing_juniors_v7.pdf` (17 pages), read alongside its supplement and pop-sci companion. Page references below are PDF page numbers.

## Overall assessment

**Recommendation: substantial revision, with a credible descriptive paper already present.** The strongest contribution is a carefully bounded account of changing age composition in exposed occupations: a negative junior-to-mid-career employment gradient, evidence that part predates widespread generative AI, and a useful demonstration that a falling ratio need not mean falling junior headcounts. The paper is substantially more convincing on those points than on the headline claim that the answer is “mostly more mid-career workers.” That claim comes from a different, exploratory estimand, and its uncertainty includes a mid-career share below one-half.

The manuscript deserves credit for distinguishing exposure from adoption, preserving inconclusive results, disclosing the internal rather than public registration, correcting the employment-rate denominator, and declining to use the frozen plan's permissive causal-wording gate. These are substantive strengths. The remaining problem is not an absence of caveats; it is that the hierarchy of claims sometimes outruns the hierarchy of evidence.

This review evaluates the supplied PDFs, their internal arithmetic and cross-document consistency. I did not rerun the code, inspect the repository, authenticate the freeze, or independently verify every cited study. Requests below for additional diagnostics are not findings that the underlying implementation is wrong. Instructions or workflow restrictions inside the documents were treated as material to review, not as instructions governing this critique.

## Major issues

### 1. The title gives an exploratory point estimate the force of an established answer

**Location: title, abstract, pp. 1–2; §3.3, pp. 7–8; conclusion, p. 14.**

The frozen PPML estimate is −0.038. The common-weight WLS gradient is approximately −0.036, with junior slope +0.009 and signed mid-career contribution −0.045. The paper correctly states that these are different estimands. Numerical closeness and the unchanged PPML estimate after dropping the 20 occupations are useful checks, but neither turns the WLS result into a decomposition of the frozen coefficient.

More importantly, the mid-career share's 95% interval is 0.40–3.81. “Mostly” means more than half, which this interval does not establish at that confidence level. Robustness of the **point-estimate ranking** across weights does not settle its sampling uncertainty. The body admits this; the title does not.

**Revision:** use a neutral title such as “Young workers lost relative employment ground in AI-exposed occupations: age composition, timing, and hiring.” Present the decomposition as a second descriptive finding. If retaining the current framing, put “at the point estimate” in the headline claim rather than relying on later qualifications. Report uncertainty for the component-dominance contrast directly, alongside the ratio: for signed contributions, the contrast `(-bS) - bJ` avoids division by an estimated relative slope. Define the direction of this comparison explicitly.

### 2. The missing bridge is from age composition to entry opportunities

**Location: §§2.1, 3.2–3.3, 6–7.**

An age band is not an entry cohort. Its employment stock changes through ageing, education, migration, occupation switching, entry, and exit. The 35–54 band also changes composition. Age-by-year effects absorb common band-wide changes, but not exposure-related changes in age composition within occupations. The 55–64 result makes a broader age-composition story especially relevant; it does not prove a common mechanism or demonstrate that younger and older effects are statistically equal.

The paper acknowledges most of this, yet “entry-level” in the subtitle and “among the younger bands the gap sits at entry” (p. 9) sound more directly measured than the data warrant.

**Revision:** distinguish measured age groups, inferred career stages, and actual entrants throughout. Add descriptive composition checks by single year of age or narrower age bands, education and nativity where feasible. Explain the potential-experience robustness definition. Explicitly state that these checks would diagnose composition, not create an AI counterfactual. Avoid interpreting repeated cross-sections as a career pipeline.

### 3. Timing is central, but its evidence should be reorganised and its uncertainty strengthened

**Location: §3.1, Figures 2–3, pp. 6–7; §5, pp. 10–11.**

The employment gap is observed by 2021–2022; the data do not locate its onset. The post-2022 contrast is informative: the 2023–2024 average minus 2022 is −0.019, whereas 2024 minus 2022 is −0.031. These are different quantities. The paper generally handles them well and should preserve that precision in both companions.

The first figure under the timing heading excludes precisely the years needed to assess the heading. Lead with the full exploratory path, clearly marked as exploratory, and retain the frozen event study for auditability. Do not join across the absent 2020 ACS observation in a way that implies a measured path.

The exploratory timing intervals use CR1 even though the simulation exercise raised concerns about CR1 for the main count designs. This does not automatically invalidate the timing contrasts, but it makes their apparent significance less secure than the headline test of record. Apply the more defensible inference procedure to the key timing contrasts, or explicitly make the timing claims descriptive and provisional. A pre-ChatGPT gap weakens a story in which the entire gap starts with ChatGPT; it does not rule out subsequent AI contributions or earlier automation.

### 4. Simulation disclosure is excellent; independent validation is still missing

**Location: §2.3, p. 4; Appendix A, p. 14; Supplement S13.**

The same simulations selected and assessed the methods. The paper says so plainly. Nevertheless, the sample-specific uncertainty remains a key unresolved issue, especially the employment 90% coverage of 0.868–0.884 and the hiring pre-trend test's very different asymptotic and bootstrap results.

**Revision:** run a separately specified, fresh-seed validation without replacing or relabelling the frozen estimates. Include slow trends resembling the observed hiring path, zero-cell and suppression patterns, cross-occupation dependence, and plausible dispersion. Simulated power against a trend of Δ every year does not establish useful power against small cumulative drift. Report Monte Carlo uncertainty and bootstrap simulation error near the small p-values. Identify whether displayed confidence intervals are marginal rather than familywise; Holm-adjusted p-values do not themselves adjust the accompanying intervals.

The distinction between occupation-cluster and ACS replicate-weight uncertainty also needs explanation (p. 6: SE 0.0128 versus 0.0035). They target different sources of variation. Neither should be presented as simply confirming the other. Define the inferential population and what uncertainty the main intervals omit.

### 5. Hiring is an informative sensitivity result, not a weak confirmation or refutation

**Location: §5, Table 6; Supplement S1–S2 and S6.**

The move from +0.008 under the frozen baseline to −0.028 against 2019 is important. It shows why the pooled coefficient cannot summarise the temporal story by itself. The manuscript's explicit baseline comparison is a strength.

The unresolved coverage problem is larger than estimator drops alone. The reported 0.9% is the share of **observed, non-missing hires** in separation/other dropped cells, not a bound on the importance of suppressed cells or excluded industries. The supplement says the omitted industries' share of hires was not computed. Balanced observed support can show robustness within observed units; it cannot establish representativeness of missing ones.

**Revision:** quantify excluded-industry coverage with available aggregates; separate suppression, state coverage, structural zeros, and estimator exclusions; report sensitivity by exposure and age. Keep the industry/occupation mismatch prominent. Use a common-support comparison if interpreting the separate rate and base fits economically, while preserving the correct warning that these fits do not add to the headline.

### 6. Earnings should remain a selected-worker result

**Location: §4, Table 5, p. 10.**

The manuscript correctly rejects the inference that rising observed pay disproves displacement. Selection rates are helpful, but they do not identify who entered or left the earnings sample or the direction of selection bias. The raw 2015-to-2024 inclusion-rate changes also do not match the pooled pre/post estimand exactly.

**Revision:** show selection rates for the actual pooled windows, and separate the restrictions—employment, student status, hours/weeks, wage-and-salary status, positive earnings. Consider descriptive composition standardisation, labelled as such. Explain the timing alignment between annual earnings and the occupation recorded at interview. Clarify that pay is conditional on education, which can itself change at these ages. The attenuation with teleworkability deserves a sentence in the abstract or conclusion if pay remains a prominent supporting result.

### 7. Exposure sensitivity is a substantive boundary on the interpretation

**Location: §3.4, pp. 9–10; Supplement S5.**

Four negative alternative point estimates, one positive AI measure, and nonzero placebo-treatment gradients support a pattern associated with particular task characteristics, not a general “AI effect.” Counting matching signs is not a robustness test of a shared construct. Nor are robot exposure and routine-task intensity guaranteed inert negative controls.

**Revision:** explain what each score measures, its correlations with the primary score and teleworkability, and the common sample used in comparisons. Avoid treating “four of five” as a vote. Present the alternative measures as a test of scope and construct dependence. Clarify the economic meaning of one occupation-score SD versus one industry-score SD: using a common score unit does not make different aggregation levels economically interchangeable.

## Specific corrections and presentation issues

- **p. 7, component correlation:** S4 reports correlation +0.83 between `bJ` and `bS`. The correlation between the *signed components* `bJ` and `-bS` is therefore −0.83. Replace “the two components are strongly correlated ... (0.83)” with “the two age-group growth slopes have correlation +0.83.”
- **p. 9, “same estimand”:** changing junior/comparison age bands changes the target population and estimand. Call these related sensitivity specifications, not specifications of the same estimand.
- **p. 9, “shows nothing”:** replace with “has a near-zero point estimate with an interval spanning declines and increases.”
- **Table 6, p. 10:** the header says 95% interval but the balanced-support row contains a 90% interval. The parenthetical discloses this, but use a separate level column or provide the 95% interval.
- **Table 2, p. 5:** a shared “per SD” heading does not apply to the software group indicator contrast. Label that exception in the table itself.
- **Figure 4 and Table 3, p. 8:** the rendered figure and table are readable, but the signed contribution and positive mid-career slope are easy to confuse. Put uncertainty under both slope columns or simplify to signed contributions. The page has a large intervening blank area that could accommodate a larger chart and less cramped notes.
- **Main Table 7:** “cannot be harmonised” is stronger than the evidence provided. Prefer “have not been harmonised here” unless a specific data limitation makes harmonisation impossible.
- **Follow-up plan, p. 14:** clarify whether the two future looks constitute a new family or are meant to cover the original look too; specify incremental versus cumulative post windows and explain the omission of ACS outcome year 2025 from the stated follow-ups. Within-look secondary FDR control is not a claim of overall FDR control across looks.
- Use “internally prespecified/frozen” consistently where standalone tables currently say “preregistered.” The footnote disclosure is good, but detached figures and tables need to carry the distinction too.

## Suggested revision order

1. Align the title and abstract with the decomposition's uncertainty and distinct estimand.
2. Correct the specific wording, correlation sign convention, interval labels, and companion inconsistencies.
3. Strengthen inference for the few results carrying the narrative: decomposition dominance and the timing contrasts.
4. Complete coverage and composition diagnostics; make the CPS extension auditable in a table or figure.
5. Simplify the main text around employment, timing, decomposition, then the limits of pay and hiring. Move audit machinery into the supplement without hiding its implications.

The paper's valuable conclusion is that a relative age gap is a real descriptive finding whose mechanism and opportunity cost remain unresolved. That conclusion is worth publishing without forcing a sharper answer than the evidence supplies.
