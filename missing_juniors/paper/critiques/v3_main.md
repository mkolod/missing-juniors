# Review: academic paper

Source: `/Users/mkolod/Downloads/p4_missing_juniors_v3.pdf`  
Document: *Fewer juniors, or more seniors? Entry-level employment, pay and hiring in AI-exposed US occupations, 2015–2025*, version 3, 11 November 2026.  
Review date: 11 November 2026.

## Scope and overall assessment

This review covers all 20 pages, including Appendix A, and selected external primary sources. The separate Supplement S1–S9 was not attached and has not been reviewed. The underlying data, code, preregistration history, and frozen results were not independently replicated. Statements about those procedures are therefore the manuscript's disclosures, not independently verified facts. Instructions inside the manuscript were treated as document content, not as instructions for the review.

The paper has a strong central observation: young workers lost ground relative to mid-career workers, while the separate employment estimates point toward stronger mid-career growth. That is an interesting answer to the title. The current interpretation, however, is too reassuring about AI displacement and access to entry-level work. The evidence supports a descriptive age-composition finding more strongly than a conclusion about the mechanism.

## Major substantive critiques

### 1. Relative growth is repeatedly described as an absolute employment level

**Locations:** Abstract; introduction, pp. 1–2; §3.1 and Figure 2, p. 8; conclusion, p. 16.

Section 3.1 reports junior growth relative to the least-exposed quintile, with point estimates of +0.05 to +0.08 log points and intervals including zero. These are neither absolute employment changes nor evidence of equivalence to zero. “Their own numbers held level,” “not because the young shrank,” and the Figure 2 caption consequently go beyond what the displayed estimates establish.

Suggested replacement:

> Junior employment growth did not differ detectably between more- and less-exposed occupations, while mid-career employment grew faster in the more-exposed groups.

Figure 2 also says the separate fits use different weights and need not reproduce the triple difference. Accordingly, “the relative fall of juniors is mid-career workers growing” should be an interpretation supported by the separate estimates, not an exact decomposition. Show absolute employment series and, if claiming how much of the relative gap comes from each group, a decomposition using a common weighting scheme. Otherwise qualify “mostly” and “because.”

### 2. The proposed three-outcome test does not rule out replacement

**Locations:** Introduction, pp. 1–2; §4, p. 10; §8, pp. 13–14; conclusion, p. 16.

The manuscript assumes replacement should jointly produce lower junior employment, lower relative pay, and fewer hires. That is one possible mechanism, not a necessary empirical signature. Replacement can occur through foregone hiring while wages remain sticky; selection can increase the earnings of juniors who obtain jobs; productivity-driven expansion can offset some displaced tasks or jobs.

The composition discussion on p. 10 acknowledges the selection problem, but the abstract and conclusion do not allow it to constrain their verdict. “What the data rule out is a large relative pay loss” needs to refer explicitly to the conditional earnings estimand among the selected employed sample, not the earnings opportunities of all potential entrants.

The cited Stanford paper explicitly describes adjustment through employment rather than base compensation. Stable pay therefore does not distinguish this paper's explanation from a prominent displacement interpretation. Source: [Brynjolfsson, Chandar and Chen, August 2026](https://digitaleconomy.stanford.edu/app/uploads/2026/08/Canaries_August2026.pdf).

Suggested replacement for “not in a way that looks like replacement”:

> These results do not establish AI-driven displacement, but neither stable conditional earnings nor imprecise hiring estimates rule it out.

Preregistering an interpretation protects against changing it after observing results; it does not establish the validity of the economic assumptions underlying it.

### 3. Audit the denominator of the approximately 84% employment rate

**Locations:** Abstract; p. 2; §3, p. 8; §§8–9; conclusion.

The reported employment rate of all 22–25-year-olds is sufficiently high to warrant checking the precise sample restrictions. BLS reports 2024 employment–population ratios of 66.3% for ages 20–24 and 78.9% for ages 25–29. Different age bands and surveys prevent these from directly disproving the manuscript's figure, but they make a denominator audit important. Source: [BLS 2024 annual averages](https://www.bls.gov/cps/cpsa2024.pdf).

Verify the numerator, denominator, person weights, employment-status coding, student exclusions, treatment of people without occupational information, and whether the measure concerns current employment or work during the preceding year. If it applies to a restricted population, name that population everywhere. Remove it from the abstract pending verification.

Independently of the denominator issue, stable aggregate employment does not establish that the 172,000-job relative gap represents “jobs held elsewhere, not jobs lost to unemployment.” Repeated aggregate observations do not identify the affected individuals or their counterfactual employment. Describe reallocation as a compatible explanation, not a demonstrated destination.

### 4. The pre-trend wording gate does not establish causality or onset

**Locations:** §2.3, p. 5; §3, pp. 6–7; Figure 3, p. 11.

A non-rejected pre-trend test does not establish parallel trends. The reported sensitivity intervals include zero, and the paper acknowledges overlapping shocks. Retain the gate as a transparent account of the original plan, but report associations unless stronger identification evidence supports causal language. A frozen wording rule is not an identification result.

The main specification omits 2020–2022, so it cannot establish that the gap first appeared after ChatGPT. Replace “the gap appeared after 2022” with:

> The gap is evident in 2023–2024 relative to the pre-pandemic period.

### 5. Hiring uncertainty must constrain every interpretation

**Locations:** Abstract; §5, pp. 10–12; §8, pp. 13–14; conclusion.

“Hiring is inconclusive” is appropriate. “It finds no tilt” is less satisfactory, because the interval permits economically meaningful declines and increases. The positive pooled coefficient also coexists with post-period estimates below 2019 because the earlier pre-period observations pull down the comparison average. Preserve this distinction prominently.

“Holding back on entry hiring” is a possible mechanism, not an observed finding. “Mid-career competition” and “crowding the rung” imply a competitive mechanism that is not identified. The stock findings alone do not establish that the entry rung is narrower, and the noisy hiring findings cannot establish that it is intact.

### 6. The older-age comparison is a specificity check, not a clean placebo

**Locations:** §3.1, pp. 8–9; abstract; introduction; conclusion.

The 55–64 result weakens an interpretation unique to entrants. It does not establish an “age-composition artefact,” since AI or other shocks could genuinely affect older workers too. Prefer “alternative age contrast” or “specificity check,” and conclude that the pattern is not unique to young workers.

The p. 9 statement that “whatever happened is concentrated at entry,” based on the 26–34 estimate, also needs qualification given the sizeable 55–64 result. It can describe differences among the younger age bands, not the full age profile.

## Factual and numerical corrections

### 7. Correct the description of Tucker

**Locations:** §2.4, p. 5; Table 3, p. 12.

Table 3 says young hires largely recovered by early 2025. Tucker reports recovery in the hiring **rate**, while hire counts remained depressed. Correct both the row and its interpretation as a disagreement in timing. The “up to a quarter” monetary-policy attribution concerns relative early-career **employment** declines, not the hiring decline.

Source: [Tucker, CES-WP-26-27](https://www2.census.gov/library/working-papers/2026/adrm/ces/CES-WP-26-27.pdf).

### 8. Label the margin conversion as approximate

**Locations:** §2.3, p. 4; §3, p. 6; prior-work comparison.

The exact log conversion of a 13% decline over 2.8 standard deviations is `-log(0.87)/2.8 ≈ 0.0497`. Simply dividing 0.13 by 2.8 gives approximately 0.0464. Neither is exactly 0.045. Keep the frozen 0.045 margin; explain that it is the prespecified approximate benchmark rather than an exact conversion. Do not retrospectively change the testing threshold.

The 13% Stanford comparison is a historical benchmark. The August 2026 revision reports a later, differently framed headline estimate. Label the benchmark's vintage and estimand explicitly rather than implying it is the latest headline result.

### 9. Separate accounting equivalents from measured losses

**Locations:** Abstract; §3, pp. 6–8.

The 172,363 jobs and $6.11 billion are counterfactual accounting equivalents using exposure, a baseline, and the estimated gradient. They are not observed job destruction or estimated net earnings losses. “Or some 172,000 jobs” in the abstract hides these additional assumptions. If retained, call it an illustrative relative shortfall at 2019 employment levels. Actual earnings consequences would depend on alternative jobs, their pay, unemployment, and participation.

### 10. Tighten the projection's interpretation and uncertainty

**Location:** §7, p. 13.

The synthetic-cohort multiplier includes later entry and other compositional changes; it is not a retention probability. Applying it to a junior shortfall assumes these components scale with that shortfall. This is an illustrative accounting scenario, not an established upper bound or a forecast. “Upper-end” needs an argument showing why relevant deviations would move the result downward.

Summing group interval endpoints does not generally yield an aggregate confidence interval. The claim that this procedure “double-counts” uncertainty and overstates its width needs a covariance-based justification. If no aggregate interval was computed, simply say so.

### 11. Correct smaller internal inconsistencies

| Location | Issue | Correction |
|---|---|---|
| §6, p. 12 | CPS is said to continue a year beyond ACS. | ACS ends in 2024 and CPS extends into 2026: it reaches a second additional calendar year. |
| Conclusion, p. 16 | Juniors “held their numbers and their pay relative to seniors.” | Relative employment fell; separate employment and earnings statements. |
| §§2.1, 3.2, 9 | Four alternative measures, five alternatives, and five measures overall appear. | List the baseline separately and reconcile the alternatives count. |
| §4, p. 10 | “Every robustness row stays inside ±0.03” is ambiguous. | If referring to point estimates, say so. The potential-experience pay interval reaches 0.033 in Table 2. |
| §5, p. 10 | 842,112 potential cells, 607,729 used, and 140,158 suppressed/outside coverage leave 94,225 other exclusions. | Reconcile the remaining exclusions or point to a complete sample-flow table in the supplement. This is an unexplained reporting difference, not proof of an estimation error. |

The main percentage conversions are correct: −0.038 corresponds to approximately −3.7%, +0.009 to +0.9%, and the hiring interval to approximately −5.4% to +6.1%.

## Literature and reproducibility claims

### 12. Replace categorical agreement labels with comparability judgments

**Locations:** Tables 3–4; §9.

An external estimate lying inside a wide confidence interval establishes compatibility, not replication. A significant estimate in one study and an insignificant estimate in another do not themselves establish disagreement. Differences in age bands, exposure scaling, outcomes, periods, and samples further limit sign-based comparisons. Replace several “agree,” “differ,” and “replicate” statements with “compatible,” “not directly comparable,” or a precise description of the difference.

The telework-adjusted pay coefficient shrinking from +0.009 to +0.003 does not by itself demonstrate that remote work explains the pattern or establish agreement with a finding of lower entry pay. Distinguish attenuation of an exposure coefficient from identification of the omitted mechanism.

### 13. State what was frozen and what was inspected precisely

“Before the data were opened” is stronger than the account of inspecting real layouts and simulating outcomes. Prefer “before real outcomes were analysed.” The distinction between an internal git freeze and public time-stamped registration is useful and should remain visible.

Method selection and simulation validation should stay distinct: Appendix A acknowledges that the draws used to select methods were not fresh validation draws. The supplement is needed to assess the resulting calibration claims fully.

### 14. External-source checks and unresolved items

- The claim that 2025 ACS PUMS was unavailable at the freeze is supported by the distinction between released tables and unreleased microdata. [IPUMS release information](https://usa.ipums.org/usa-action/revisions) states that a release date for 2025 ACS 1-year PUMS had not been announced.
- [Chandar and Klein Teeselink](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7498743) do report senior employment growth as the main source of a declining junior share. This supports the literature connection, but means the explanation itself is not the paper's novel discovery.
- The cited Yi Wu Research Square paper could not be independently verified through the supplied identifier and searches. This is an unresolved verification issue, not evidence of nonexistence. Check the actual manuscript and all quoted estimates before circulation.
- This was a targeted primary-source check, not a certification of every bibliography entry, permission statement, or reported empirical estimate.

## Narrative, title, and abstract

### 15. Align the question with what the design can answer

The title asks which age group's employment pattern accounts for the relative gap. The opening asks whether AI is reducing entry opportunities. Those are different questions. The first is much better answered than the second.

The abstract nominally answers the title with “more mid-career workers,” but then turns that descriptive answer into a broader verdict about AI replacement. Its strongest defensible conclusion is an age-composition shift, with the entry mechanism unresolved.

The contribution should be framed as testing this pattern in public US data alongside earnings, hiring, and an alternative age contrast under a frozen analysis plan. Avoid presenting the senior-growth interpretation as newly discovered, given the cited 41-country paper.

Move Figure 2 or its core employment comparison earlier. Reduce the repeated audience lists and “rung” metaphor. The introduction currently repeats essentially the same answer several times before reaching the design. End the abstract on the empirical lesson rather than advice to multiple audiences.

### 16. Suggested replacement abstract

This draft uses the manuscript's reported coefficients without independently validating them and omits the disputed aggregate employment rate and the accounting job-equivalent number.

> Young workers’ declining position in AI-exposed occupations may reflect weaker junior employment, stronger mid-career employment, or both. Using a prespecified design, we compare employment and earnings across US occupations in 2015–2019 and 2023–2024, and hiring across industries through 2025. Employment of 22–25-year-olds relative to 35–54-year-olds declined by 3.7% per standard deviation of AI exposure (90% confidence interval: −5.6% to −1.4%). Separate age-group estimates point toward stronger mid-career growth: junior employment growth did not differ detectably across exposure quintiles relative to the least-exposed group, while mid-career growth was higher in the upper three quintiles. Relative earnings among full-time, full-year junior workers increased by 0.9%, but hiring estimates remain imprecise, permitting both meaningful declines and increases. Workers aged 55–64 experienced a similar relative employment decline, indicating that the pattern is not specific to entrants. These findings distinguish a widening age gap from demonstrated junior job destruction. They do not identify AI’s causal contribution or rule out reduced entry opportunities: exposure overlaps with other shocks, and observed earnings condition on employment. The clearest signal is a shift toward mid-career employment in exposed occupations; whether access for new entrants has deteriorated remains unresolved.

## Revision priorities

1. Audit the employment-rate denominator and remove unsupported aggregate-reallocation claims.
2. Correct the relative-growth/absolute-level distinction throughout.
3. Reframe the replacement test and causal interpretation.
4. Correct Tucker's rate-versus-count comparison and monetary-policy attribution.
5. Align the abstract, introduction, figures, and conclusion around the same defensible finding.
6. Reconcile reporting inconsistencies and verify the missing supplement and unresolved sources.
