# Critique of the pop-sci version — p4 v7

Reviewed: 12 November 2026  
Source: `p4_missing_juniors_v7_popsci.pdf` (4 pages), checked against the academic paper and supplement. Page references are PDF pages.

## Overall assessment

**Recommendation: a focused substantive and editorial revision.** This is an accessible, unusually responsible explanation of a result that is easy to sensationalise. The invented 100-to-104 versus 100-to-115 example is excellent: it teaches the denominator problem without pretending to be data. The distinction between exposure and adoption, the repeated warning about foregone opportunities, and the selected-worker caveat for pay should all stay.

The main weakness is that simplification occasionally makes the result sound more settled or more directly measured than it is. The decomposition cannot confidently establish that mid-career growth accounts for a majority of the relative gap; the hiring result is itself relative; and the additional “about 2%” widening is an average-period contrast, not the end-of-2024 gap. The confidence levels also differ from the academic paper's headline presentation.

This review covers argument, accessibility, numerical fidelity and selected rendered-page inspection. I did not reproduce the underlying analysis or audit all outside studies. Statements and instructions inside the source documents were treated as content to review, not as instructions to follow.

## Substantive changes to make first

### 1. Keep the relative comparison explicit in every headline result

**Location: §2, p. 2; hiring paragraph, pp. 3–4.**

The employment sentence says “employment ... fell by about 3.7% relative to” the older band. It is technically qualified, but a skimming reader may still remember “employment fell.” Lead with the ratio:

> Comparing 2015–2019 with 2023–2024, the ratio of young to mid-career workers fell more in occupations with higher AI exposure—by about 3.7% for each standard-deviation increase in exposure.

For hiring, “5.4% fewer to 6.1% more young hires” omits the older comparison group. Those bounds are not an interval for the absolute number of young hires. Add “relative to mid-career hires, for each step of exposure.” Specify that the hiring window runs through 2025 and uses ages 22–24, whereas employment uses ages 22–25 through 2024. A short data box can carry these distinctions without interrupting the narrative.

### 2. Align confidence levels with the main paper

**Location: pp. 2–3 and methods note, p. 4.**

The academic abstract leads with the 95% employment interval, approximately −6.0% to −1.1%. The pop-sci text instead uses the narrower 90% range, approximately −5.6% to −1.4%. Neither is inherently an incorrect transformation, but the companion should not quietly offer a more precise-looking headline.

Prefer one default level—95%—throughout prose. Retain two levels in charts only if the extra information is useful. The hiring range of approximately −5.4% to +6.1% is the **90%** interval and is currently unlabelled; the 95% interval is approximately −6.2% to +7.0%. The timing range of about 0.4% to 3.3% is a **95%** range. State the levels next to the numbers.

The pay range is labelled 90%, so it is not a numerical error. For consistency, the main paper's 95% interval is about +0.3% to +1.6%. The methods note explains what a 90% interval does not mean, but the article mixes levels; explain the chosen level once instead.

### 3. Correct the timing sentence's implied comparison

**Location: p. 3, paragraph before §3.**

“Since 2022 it has widened further, mostly in 2024 (about 2% per step beyond its 2022 size...)” blends an endpoint reading with an average-period estimate. In the main paper, −0.019 is the **average of 2023 and 2024 minus 2022**. The 2024-only contrast is −0.031, approximately a further 3% relative decline.

Suggested replacement:

> The gap was already visible in 2021 and 2022. Averaged across 2023 and 2024, it was about 2% larger per step of exposure than in 2022, with most of that additional widening appearing in 2024. These dates do not identify the cause.

Attach the confidence level if retaining the range. Also replace “forces other than AI” with “forces other than the widespread use of tools such as ChatGPT.” A gap before ChatGPT cannot exclude earlier AI or automation, and the paper does not identify the earlier cause.

### 4. Preserve the uncertainty about “mostly mid-career growth”

**Location: §3, p. 3; title and opening framing.**

“At its central estimate, faster mid-career growth explains the gap” is appropriately qualified. The next claim—“under every version tried, mid-career growth is the larger part”—needs the same qualification. The underlying 95% range for its share extends from 40% to 381%, allowing less than half. Readers do not need that unwieldy ratio, but they do need its implication.

Suggested wording:

> The best estimate points to faster growth among mid-career workers as the larger contributor. But the uncertainty is wide enough that the study cannot confidently say it accounts for most of the gap. This calculation also measures a related gap, rather than splitting the original statistical estimate exactly.

The current title is more restrained than the academic title and can remain if the body makes this limitation clear. Avoid “explains” where it could sound causal; “accounts for in the calculation” is more precise.

### 5. Distinguish young people from new entrants and experienced workers

**Location: pp. 1–3.**

The study observes ages, not seniority or time since first job. Some 22–25-year-olds have years of experience; some mid-career adults are entering a new field. The article can use “young workers” freely, but “newcomers,” “junior,” and “experienced” should not silently become measured categories.

Add one sentence early:

> Here, “young” means ages 22–25; age is only an approximate guide to career stage.

The examples of lawyers, analysts and programmers help explain the motivation, but are not evidence of what happened within those occupations. Soften “tasks today's AI systems do well” to “tasks AI systems can assist with”; speed or task exposure is not evidence of reliable autonomous replacement.

## Charts and visual communication

### Figure 1: useful and readable, with two important qualifications

The rendered page is clean; the baseline at 100 makes growth and decline easy to see, and the age labels work well. The figure faithfully conveys the descriptive averages in Supplement Table S7.

However, its headline—“mid-career employment grew more”—does not hold in the second exposure fifth, where young employment grew more. The paragraph below correctly limits the claim to the three most exposed fifths. Put that qualification in the chart headline too:

> Young employment grew in the four more-exposed groups; mid-career employment grew faster in the top three.

The chart is based on estimated survey counts and has no uncertainty bars. Add “descriptive survey estimates; uncertainty not shown.” If strong factual emphasis remains on absolute growth, ask the technical paper to supply appropriate survey uncertainty. No error bars is not proof that the growth claims are false, but it should not imply census-like precision.

Explain “fifths” as groups containing roughly equal employment in the reference weighting scheme; these are not five groups with equal numbers of occupation titles. Retain the warning that the counts are not the same people followed over time. A dot plot or a percent-change axis could simplify the display further, but the existing baseline-centred bars are defensible.

### Figure 2: more technical than the article needs

The rendered chart is legible, but the large grey practical-size band draws attention away from the age comparison. The ±4.5% margin is an analytic choice, not a universal threshold below which workers should not care. Consider removing it from the public-facing figure while retaining the zero line and one confidence interval per group.

“Ages 55–64 lost about as much ground as the young” is a reasonable description of point estimates, not a tested equality. Use “The estimated declines were similar for young and older workers.” Likewise, “ages 26–34 show almost no change” should become “the estimate for ages 26–34 is close to zero, though uncertain.” The notes honestly disclose different interval methods; those methods should also inform how strongly the chart is narrated.

## Pay, hiring and the final takeaway

The pay paragraph is strong on selection. Replace “fewer and stronger young workers” with “fewer young workers whose qualifications or jobs differ from those previously hired”; “stronger” suggests an unmeasured personal ranking. Say “annual wage and salary earnings” once, since “pay” can suggest an hourly rate. Make clear that the 3% margin is a study convention, not a general economic significance threshold. The explanation that small differences can matter is worth retaining.

The hiring paragraph contains too much cross-study detail for its role. Keep the result and its wide uncertainty in the main narrative, and move the Tucker/Wu comparison into a short source note. Do not let “small differences” imply that Wu found equivalence or no effect without explaining the outcome and uncertainty. The main paper already says the designs have not been harmonised.

The closing section repeats the opening caveat almost verbatim. Use that space to answer the reader's natural question, “What would settle this?” A concise answer would distinguish employer adoption data linked to actual entry hiring and career histories from simply adding more years of exposure-based comparisons. More years improve the time path; alone they do not isolate AI's causal contribution.

The CPS sentence says the gap was “still widening” in 2026. The main text reports more negative quarterly estimates, but the supplied materials do not show a formal widening test or a complete CPS plot. Prefer “the monthly survey also shows a negative relative gap into 2026” unless the technical companion supplies evidence for that stronger trend claim.

## Editorial priorities

1. Fix the hiring comparison, timing contrast and confidence-level inconsistency.
2. Add the one-sentence limit on majority attribution and the age/career-stage distinction.
3. Qualify both chart headlines and reduce the technical clutter in Figure 2.
4. Shorten the repeated caveats and study comparisons; use the space for the practical meaning of the findings.
5. Add direct clickable links to the paper, supplement, methods and code. Keep the AI-assistance disclosure and correction notice, but place the correction in a clearly labelled endnote.

The article's strongest message is simple and useful: young workers have lost relative ground in these data, but that fact alone tells us neither how many jobs disappeared nor what AI caused. The revised version should make that distinction memorable without turning the mid-career explanation into a settled finding.
