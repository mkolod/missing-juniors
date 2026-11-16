# Critique of the popular-science version — p4 v8

Reviewed: `p4_missing_juniors_v8_popsci.pdf`, version 8, 16 November 2026, checked against the academic paper and supplement.

## Overall assessment

This is a responsible and mostly accessible account of a difficult result. It avoids the two tempting but unsupported conclusions: “AI destroyed young workers' jobs” and “young workers have nothing to worry about.” The invented 100/100-to-104/115 example is the strongest explanatory device, and the distinction between exposure and actual adoption is well placed.

The main revisions should improve fidelity and reduce cognitive load. In particular, the hiring paragraph drops the mid-career comparator, uncertainty levels are inconsistent, and the decomposition is described more conclusively than its uncertainty permits. The repeated discussion of the unrun 2040 study also crowds out explanation of the completed research.

I read the complete text and compared its numerical claims with the other two PDFs. I inspected a rendered page to check readability. I have not independently replicated the research or comprehensively checked the cited literature.

## Most important revisions

### 1. Restore the comparator in the hiring paragraph

**Location:** Section 4, p. 4.

The range “5.4% fewer to 6.1% more young hires per step” sounds like a change in young hires alone. It is a **relative young-to-mid-career hiring gradient across industry exposure**. Losing that denominator reverses the central lesson of the article, which otherwise carefully explains why a relative change is not an absolute change.

Those endpoints match the academic paper's 90% interval after conversion, but the paragraph does not label the level. The main paper emphasizes the 95% interval, approximately **6.2% fewer to 7.0% more** in relative terms.

**Suggested replacement:**

> Hiring data do not settle the question. For a one-standard-deviation increase in industry exposure, the estimated change in young people's hiring relative to mid-career hiring is compatible with a decline of about 6% or an increase of about 7% using a 95% confidence interval. That is too imprecise to rule out an economically meaningful change in either direction.

The article should also explain that hiring uses ages 22–24 and industries, while the central employment result uses ages 22–25 and occupations. One short sentence is enough.

### 2. Qualify the claim that mid-career growth is the larger part

**Location:** Section 3, p. 3.

“Under every version tried, mid-career growth is the larger part” refers to point estimates under selected weighting and influence checks. It is not a statement that uncertainty establishes a majority contribution. The academic paper reports a 95% interval for that share of 0.40–3.81, including a contribution below half.

The existing preceding caveat about weaker young-worker growth does not fully communicate this. Nor does “the split depends somewhat” capture a junior component that changes sign across weighting choices.

**Suggested replacement:**

> In this additional calculation, the best estimate puts the larger contribution on faster mid-career growth. That pattern survives several ways of weighting occupations. But the estimates are too uncertain to establish that mid-career growth accounts for more than half of the gap, and they also allow weaker growth among young workers.

Retain the statement that this is a related calculation added after the main analysis. Replace “explains” with “accounts for in this calculation” where needed to avoid suggesting a causal mechanism.

### 3. Use one default confidence level and explain the exposure unit once

**Location:** employment and pay paragraphs, pp. 2–3; hiring paragraph and methods note, p. 4.

Employment uses a labeled 90% range; pay also uses 90%; hiring uses unlabeled 90% endpoints; the post-2022 increment uses 95% endpoints without saying so. The reader has no reason to expect these differences. Use 95% throughout the main narrative, keeping other intervals in the technical paper.

For consistency with the primary paper, the main employment estimate can be stated as a relative decline of about **3.7%, with a 95% confidence interval from 1.1% to 6.0%**. Pay is approximately **+0.9%, with a 95% interval of +0.3% to +1.6%**, for the selected population.

“One step” is friendly but not self-explanatory. Say it is “a one-standard-deviation difference on the study's exposure scale,” and do not imply that a step is one exposure quintile or one additional AI task. If examples of named occupations are added, derive their positions from the actual scores rather than intuition. For industry hiring, clarify that the scale is derived from occupation exposure; it is not a separately standardized industry SD.

### 4. Clarify what the post-2022 number measures

**Location:** p. 3, paragraph before Section 3.

“Since 2022 it has widened further, mostly in 2024 (about 2% per step beyond its 2022 size…)” compresses two contrasts. The roughly 2% figure compares the **average of 2023 and 2024 with 2022**. The paper's 2024-minus-2022 estimate is −0.031 log points, approximately a 3% relative decline.

**Suggested replacement:**

> The gap was already present in 2021–22, before ChatGPT became widely used. Comparing the average of 2023 and 2024 with 2022 shows a further relative decline of about 2% per exposure step, with most of that widening appearing in 2024. The study cannot identify what caused it.

Change “forces other than AI” to “forces other than the widespread adoption of tools like ChatGPT.” Earlier timing undermines a post-ChatGPT explanation of the entire gap; it does not exclude all earlier AI or automation effects.

### 5. Keep “young workers” distinct from “newcomers”

**Location:** headline deck; Sections 1, 3, and 5.

The study observes ages, not career starts. Some 22–25-year-olds have years of work experience, while some older workers enter a profession for the first time. The article explains repeated cross-sections but does not make this separate limitation equally plain.

Add near the first result:

> The study uses age as a rough guide to career stage; it cannot tell who is genuinely new to a profession.

In Section 3, “if it comes partly from fewer young workers” should become “if it comes partly from slower growth in young-worker employment.” The permitted adverse exposure gradient is not necessarily an absolute headcount decline. Likewise, “fields where AI is changing the work” can become “fields whose tasks are rated as more exposed to AI,” because adoption is not measured here.

### 6. Preserve the selected-pay qualification without making the selection story sound established

**Location:** “Pay,” p. 3.

The paragraph is already careful about full-time, year-round workers and non-students. Keep that. “If employers hired fewer and stronger young workers, their average pay would rise for that reason alone” should use **could**: this is a plausible selection mechanism, not an implication tested by the study.

One useful missing qualification is that the positive estimate is not clearly separated from zero after controlling for how easily jobs can be done remotely. Include this if the earnings result remains prominent. Also describe the 3% threshold as a threshold chosen for this analysis, not a universal dividing line between meaningful and meaningless wage changes.

### 7. Shorten the future-senior narrative and give the present finding more space

**Location:** opening; Section 3; Section 5.

The 2040 question is compelling, but it appears repeatedly. The article risks leaving readers with a forecast-shaped impression even though the companion project has no results. The paragraphs correctly mention later entry and demand; those qualifications are useful, but the detailed model plan need not be summarized in this short piece.

Retain one closing paragraph: whether today's changes will produce a future shortage depends on later entrants, learning, and demand, none of which this study measures. Link to the planned companion separately when a stable public version is available. Avoid suggesting that synthetic-cohort Census ratios directly reveal individual occupational entry paths.

## Figures and readability

**Figure 1 is the best main visual.** Its absolute age-group indices complement the ratio example and show that mid-career growth is not larger in every quintile. Keep the clear statement that different people are observed in each period. Add that the chart shows estimated counts without uncertainty intervals; smooth lines should not imply precisely measured differences. Label the groups as fifths ranked by exposure with approximately equal reference employment, rather than implying equal numbers of occupations.

**Figure 2 is informative but more technical than necessary.** The inspected chart is legible. Its two interval thicknesses, shaded practical-size band, and different inference methods impose extra work on a general reader. Consider one 95% interval per age group and move estimator details to the methods note. “Ages 26–34 show almost no change” should mean a near-zero point estimate, not proven equality. Similar young and older estimates do not establish that their effects are exactly equal.

The PDF's body text was readable in the rendered page; missing spaces in extracted text should not be treated as evidence of a layout defect. The main readability issue is conceptual density, particularly in the final-page methods note. “Nominal,” “post-freeze,” and “cluster-robust” can move into a linked technical note or be explained briefly.

## Suggested opening

> Young workers have lost ground relative to mid-career workers in US occupations whose tasks are more exposed to AI. But a falling ratio does not necessarily mean fewer young people have jobs: it can also happen when mid-career employment grows faster.
>
> Public Census data show a pattern consistent with that explanation, although the size of each age group's contribution remains uncertain. Part of the gap was already present before ChatGPT became widely used. The study cannot tell whether AI caused the change or whether young people had fewer opportunities than they otherwise would have had.

This preserves the main finding without making the denominator explanation a settled conclusion.

## Suggested structure and final priorities

1. Open with the relative-employment finding and the invented numerical example.
2. Show the absolute employment chart and clearly identify the periods and age bands.
3. Explain timing, uncertain contributions, and the older-age pattern.
4. Give one short paragraph each on selected pay and inconclusive relative hiring.
5. End with one paragraph on unanswered questions, including the future pipeline.

Before circulation, correct the hiring comparator, align confidence levels, distinguish the pooled post-2022 contrast from the endpoint change, and qualify the “larger part” claim. These are substantive fidelity fixes. The remaining changes chiefly make a careful article easier to read.
