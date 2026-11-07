# Pre-registration: Paper 4, The Missing Juniors

**Status: Approved text, not yet frozen.** Drafted 2026-10-28 by Claude; the author decided all
items Q1–Q17 on 2026-10-28 (appendix A): Q2 and Q3 against the proposal (H1 is a secondary,
disclosed replication of Tucker 2026, so the confirmatory family is H2 and H3, Holm over two), the
rest as proposed. Text that depends on an item is marked [Q#]. The freeze follows the layout check
and the dry run (section 0.1). The full dry run (simulated) ran 2026-10-31/11-01; the author's
decisions of 2026-11-01 on its five open items are written into sections 6.4, 6.5, 7, 8 and 13
and re-checked on the same simulated draws (papers/p4_missing_juniors/analysis/dryrun/design.md
section 8, fixed before the re-checks). Numbers that the layout check or the dry run must supply are marked
[layout] or [dry run]. **Freeze preparation (2026-11-05):** the sources were pulled and the layout
check was run (section 0.2, "Read at the layout check"); the dry run was repeated on the real
layout for the precision numbers of section 12; the loaders, the analysis code, the configuration
and the guarded runner were written. Choices made at the layout step are marked [D1]–[D10] and
listed in docs/decisions.md (2026-11-05) for the author's confirmation at the tag. Nothing in this document was chosen after looking at
outcomes of this paper's data; section 0.2 lists everything that has been seen, including
published results on the same public data (Tucker 2026), which bear on how blind H1 can be (Q2).

Sources of design rules: docs/HANDOFF.md (binding; item 1 no preset conclusion, item 2 worker
units, item 11 the atlas's "pipeline risk", item 15 figures), docs/program_plan.md (Paper 4 and
"Junior work is how experts are made"), docs/econometrics_standards.md (ES; rules 1, 3a and 8; the
rows "Aggregate regressor on micro data", "Shift-share exposure", "Continuous intensity, common
date", "Differential pre-trends", "Survey weights", "Seasonality", "Classification and measurement
breaks"), docs/revisit_policy.md (RP), preregistration/README.md, docs/figure_style.md (FS), and
preregistration/p2_new_work.md (definitions reused unchanged), p3_worker_race.md, p8_frontier.md,
p7_keeping_pace.md and p12_timing.md (§0.1, the freeze procedure) as models. Background:
docs/research_notes/senior_pipeline.md, empirical.md, data_identification.md (DI),
release_calendar.md (RC), transitions_reallocation.md, landscape_gaps.md, significance_review.md.

**Summary of what the design can and cannot show.** The paper asks whether the entry rung of the
career ladder has thinned in the work most exposed to generative AI since November 2022, and what
that implies for the supply of experienced workers later. It uses public data only: hires by age
band in the Census Quarterly Workforce Indicators (QWI), employment and earnings by age and
occupation in the ACS 1-year public-use microdata, and, as secondary sources, job-to-job flows
(J2J) and the monthly CPS. Two confirmatory estimands (author decision 2026-10-28, Q3): the change
in employment of 22–25-year-olds relative to 35–54-year-olds per sd of occupation exposure (H2,
ACS), and the change in the junior–senior earnings gap within occupations (H3, ACS). **H2 and H3
form the confirmatory family (Holm over two).** On the rough numbers of section 12 both can reach
their margins. **H1, the same contrast for hires by industry in the QWI, is a secondary, disclosed
replication of Tucker (2026)** (author decision 2026-10-28, Q2), reported in full outside the
confirmatory family; its provisional MDE is about its margin, so it may come out inconclusive under
a true effect of size Δ. **The software group (S1) and the job-to-job ladder (S2) are secondary and
have essentially no power at their margins**
(one group of three occupations; about twenty sectors): an inconclusive result is their expected
outcome even under a true effect of the size of their margins, and will be read as such, never as
"no effect". The projection of future mid-career supply (M1) is an accounting exercise, reported
with bands and without a label; the calibrated overlapping-generations model of the plan is
goes to a separate, later Paper 4b preregistration (author decision 2026-10-28, Q1).

**What is new relative to published work, stated plainly.** H1 is close to Tucker (2026, Census CES
WP 26-27) and to Wu (2026, Research Square rs-11342200, posted 19 October 2026; H1 is framed as a
replication of both (author decision 2026-10-28, prior-art audit)), who used the same public QWI, the same 22–24 band and Eloundou et al. exposure mapped to
industries, and found a persistent fall in early-career hiring and employment in the most exposed
industries. Those results were read while drafting (section 0.2). H1 is therefore a secondary, preregistered
replication with a fixed design, a different exposure scale (human-rated, continuous), a longer
window and corrected repeated looks, not a new finding if it agrees, and outside the confirmatory
family (author decision 2026-10-28, Q2). The parts not in the
published work are: H2 and H3 in one fixed design on public occupation data; the junior–senior
earnings gap as a direct test of seniority-biased change; the job-to-job ladder (S2); and the
pipeline projection (M1). None of the estimates identifies the effect of AI alone: the 2022–23 rate
shock (young hiring is the most rate-sensitive margin), the 2022 change in the tax treatment of
software R&D, the post-COVID correction in tech hiring and the spread of remote work hit the same
industries and occupations at about the same time (section 6.5).

## 0. Procedure, freezing and what has been seen

### 0.1 Freeze procedure

Follows preregistration/README.md and the Paper 12 procedure (p12_timing.md §0.1), including the
Paper 11 lesson that real-data loaders are written before the tag.

1. **Approve.** The author approves this document (PR review); every Q-item is resolved in the
   text.
2. **Layout check, before any outcome is computed.** The ingest code pulls each source of section 3
   once (sha256 in data/provenance.jsonl, entry in config/sources.yaml). A layout test reads and
   prints only: file names, column names, codes and code vintages (NAICS vintage in QWI; OCCP and
   INDP vintages in each ACS year), row counts, the date range of each file, QWI status-flag counts
   (share of suppressed or imputed cells by age band and industry level), the number of ACS sample
   persons aged 22–25 and 35–54 per occupation and year (needed for the power calculation, not an
   outcome), and the OEWS May 2019 industry–occupation coverage. It does **not** compute or print
   any hires, employment, separations or earnings value by age, exposure or period, any growth rate,
   any ratio of juniors to seniors, or any regression. What was read is logged in docs/decisions.md
   and added to section 0.2 before the freeze.
3. **Dry run on simulated outcomes** (section 13): all analysis code runs end to end on outcomes
   simulated on the real layout (real state × industry and occupation cells, real cell sizes, real
   exposure), with planted effects, and on permuted exposure. Pass criteria are fixed in section 13.
4. **Precision** (section 12) is computed in the dry run and written here; the provisional numbers
   in section 12 are replaced, never the margins Δ.
5. **Freeze.** The approved document, the analysis code including loaders and
   `config/p4_prereg.yaml` are merged to main and tagged `prereg-p4-v1`; tag, commit and the
   document's sha256 are logged in docs/decisions.md. The QWI release and the ACS years used are
   pinned in the configuration (QWI revises its whole history each release, so the release ID is
   part of the data definition).
6. **Guarded runner.** `ailabor.analysis.p4_run` refuses to start unless the tag exists, its hash
   is logged, and the frozen files are unchanged since the tag, as for Papers 1, 3, 11 and 12. Any
   later change is a deviation: logged with date and reason, reported beside the frozen result,
   never instead of it. Analyses not listed here are exploratory.

An external registry (OSF, AEA) is the author's call, as for Paper 3.

**Compute note.** The draft was written while another job used the program's 12 cores. No
simulation, estimation or test suite was run. The only computation was single-core reads of file
structure, listed in section 0.2.

### 0.2 Already seen (before this document)

These are known to the author of the design or of this document. They cannot be unseen; no design
choice below was tuned to them, and where a choice was made knowing a published number, it is
disclosed here.

**Exposure (treatment, not outcome).** Everything Paper 3 and Paper 2 examined (p2_new_work.md
§0.2): Eloundou et al. scores at commit 0471612; their distribution (occupation-level human beta
mean 0.30, sd 0.21); the software occupations' percentiles; the correlations among AIOE, SML, Webb
and Eloundou. OEWS May 2021 national employment by occupation (Paper 3's weights), including the
software group's 1.71 million jobs at about $116,200 (from Paper 2's §0.2).

**Paper 3 and Paper 2.** Paper 3's frozen results (H1–H3 inconclusive; displaced workers, not
juniors). Paper 2 has no results.

**Published results on young workers and AI (read to verify citations, 2026-10-28; section 16).**
None is a Paper 4 outcome computed by us, but several use the same public sources, so they are
listed in full:
- Tucker (2026), CES WP 26-27, public QWI, ages 22–24: early-career employment in the most exposed
  quintile of industries about 12% lower over the 10 quarters after ChatGPT; hires dropped at once
  and largely recovered by early 2025 from a smaller base; up to a quarter of the relative decline
  through 2025Q2 attributed to monetary-policy shocks; some trend shifts around the onset of COVID
  in the triple difference.
- Wu (2026), Research Square preprint, public QWI (read 2026-10-28 from its Crossref abstract, after
  the Q2 decision; listed (author decision 2026-10-28, prior-art audit)): stable new hires of 22–34 relative to 35–54 per sd of
  industry exposure, post-2022, −0.0165 (stable hires) and −0.0081 (all hires) with equal industry
  weights; the stable-hire log coefficient −0.01796 splits into +0.00310 (entry rate) and −0.02106
  (employment base), and the base differential was trending down before the pandemic.
- Read in the same audit (2026-10-28) (author decision 2026-10-28, prior-art audit): Lodefalk et al. (2026, Sweden; 22–25 in
  exposed occupations −5.5% within employers by early 2025); Facius and Iacono (2026, Norway; no
  robust displacement; backdated treatment dates give larger estimates); Hernæs and Kostøl (2026,
  Norway; an imprecise zero); Palladino et al. (2026, Banque de France; hires of 21–29 in the top
  exposure quintile about 28% below November 2022 against 8% in the bottom); Bhatta (2026; no shift
  in software developers' CPS age composition). None changes a margin or a design choice.
- Brynjolfsson, Chandar and Chen, "Canaries in the Coal Mine?" (August 2026 version): ages 22–25 in
  the top exposure quintiles; firm-adjusted regression estimates 13% (July 2025 data) and 16%
  (September 2025 data); a descriptive "kept-pace" shortfall of 19% (June 2026 data; 15% on that
  basis in July 2025); long-difference regression −0.179 for the top quintile against the bottom;
  the effect runs through hiring; smaller in CPS and ACS than in ADP.
- Hosseini Maasoum and Lichtinger (May 2026 version): junior employment at adopting firms about 9%
  lower after six quarters, 8% after eight; mainly fewer hires; promotions slightly up.
- Humlum and Vestergaard (March 2026 version): in Denmark, early-career (22–25) share of employment
  in exposed occupations down about 0.6 pp; adoption explains at most about 0.14 pp.
- Atkinson and Yamco (Dallas Fed, January 2026): CPS ages 20–24 in the most exposed tercile, share
  of employment 16.4% to 15.5% (November 2022 to September 2025); about 0.1 pp of unemployment.
- Massenkoff and McCrory (Anthropic, March 2026): CPS job-finding of 22–25-year-olds into exposed
  occupations down about 14%, barely significant.
- Fairlie and Wu (NBER w35796): no relative rise in recent-graduate unemployment by summer 2026.
- Kharazian, Simon and Stevens (Ramp, June 2026): entry-level headcount +12% at high-intensity AI
  spenders.
- Lambert and Schindler (Warwick, May 2026): exposure to generative AI and to remote work each
  predict about −5 pp in the junior share of hires per 2 sd; jointly, the AI coefficient attenuates
  sharply.
- Iscenko and Curto Millet (EIG, January 2026); Audoly, Guerin and Topa (NY Fed, May 2026); Frank
  et al. (arXiv 2601.02554): postings and unemployment risk in exposed work turned before ChatGPT.
- Autor et al. (NBER w35720): juniors gained no unassisted skill from three months of AI help,
  seniors +0.45 SD.

**Disclosure.** The margins Δ for H1 and H2 (section 2) are derived from the smallest firm-adjusted
Canaries vintage (13%), chosen knowing all the numbers above. The direction and size of Tucker's
QWI result are known for 2023Q1–2025Q2, which is most of H1's post window; H1 cannot be blind to
it. For that reason the author made H1 a secondary, disclosed replication (Q2, 2026-10-28): Tucker's
results were read while drafting this document, before any Paper 4 data were opened. Nothing is known about H2's or H3's outcome on our definitions, and no ACS or QWI value
has been opened.

**Structure read for this draft (2026-10-28, single-core, no values).**
- In ~/ai-labor-program: config/sources.yaml, config/samples.yaml, docs/data_sources.md (whole or
  in part); src/ailabor/ingest/{ipums_cps,oews,qcew,p3}.py; src/ailabor/build/{exposure,
  crosswalks,panels}.py (headers and function lists); src/ailabor/analysis/p3_dws.py (function
  list); the schema and row counts (no values) of data/interim/p3/exposure_occ2010.parquet (476
  OCC2010 rows), cps_occ_to_occ2010 (2,577), census2010_to_occ2010 (540), census2018_to_occ2010
  (568), census2018_soc_patterns (570), census2010_soc_patterns (540); the keys of the IPUMS
  extract.json of Paper 3; directory listings of data/raw, data/interim/p3, data/processed/p3; the
  line count of data/provenance.jsonl.
- Public pages: the LEHD public-use schema (V4.14.0) and age-group labels; the QWI and J2J
  `version_*.txt` files and directory listings of the R2026Q3 release; the National QWI page; the
  Census QWI API page; the IPUMS CPS revisions page; the ACS 2024 and 2025 release schedules and
  the 2024 PUMS data dictionary; the BLS OEWS FAQ; the BLS NLS access page; Revelio's RPLS
  methodology page; the GitHub metadata (licence) of the Dingel–Neiman repository.

**Read at the layout check (2026-11-05; section 0.1 step 2; `ailabor.analysis.p4_layout`, record
papers/p4_missing_juniors/analysis/layout/layout.json).** Structure only; no hires, employment,
separations or earnings value, growth rate, junior–senior ratio or regression was computed, and
no QWI or J2J value column and no ACS employment status, earnings, hours or weeks were read.
- QWI R2026Q3 (`sa_f_gs_n4_op_u`, 50 states and DC; md5 of every file checked against the
  release's md5sum files): column names; the version lines (49 states end 2025Q4, one 2025Q3;
  Alaska ends 2016Q2 and Michigan 2021Q4, so neither has post-window quarters); codes (sex 0–2;
  age groups A03–A07 kept; ind_level 4; **ownership A05, "All Private": the `op` files are private
  ownership, not all ownership** [D8]); 308 NAICS 4-digit codes, **all on NAICS 2022** (5131, 5132,
  5161, 5162, 5178, 5192, 4551, 4552 present; no 2017-only code); HirN flags 1 (published) and 5
  (suppressed) only in 2015–2025, plus −1 in a few 2005–2014 cells; the H1 grid of 51 states × 258
  bridged units × 2 bands × 32 quarters (842,112 cells), of which 15.8% of junior and 17.5% of
  senior cells are missing (suppressed, outside a state's coverage or absent), by
  employment-weighted exposure quintile 19.5%, 17.9%, 12.1%, 13.5%, 12.3% of junior cells; 59% of
  state × unit × band series never missing. 25 QWI industries have no OEWS staffing and drop out of
  H1 (crop and animal production 111x–112x, forestry 1131–1132, fishing and hunting 1141–1142,
  1153, private households 8141, public administration 92xx).
- The firm-age and firm-size files (`sa_fa`, `sa_fs`, NAICS 4-digit): rows, categories 1–5 and the
  HirN flags of the post window.
- J2J R2026Q3 (`sa_f_gs_ns_oslp_u`): columns, version lines (2005Q1–2025Q3 in the window used),
  ownership A00, 20 sector codes (92 without OEWS staffing; 19 with sector exposure), J2JHire flags
  (all published in the window).
- ACS 1-year PUMS 2010–2019 and 2021–2024: column names; 80 replicate weights each year; WKW to
  2018 and WKWN from 2019; RELP to 2018 and RELSHIPP from 2019; occupation codes: 2010 Census codes
  in 2010–2011, the 2012 revision in 2012–2017 and 2018 codes from 2018 (every code in each year's
  list; no person with an occupation code left unmapped to OCC2010; 0.7–1.0% of persons on OCC2010
  codes without exposure, the military codes); the software codes present (1010, 1020 to 2017;
  1010, 1021, 1022 from 2018; 1005, 1220, 1240 throughout); ADJINC one value per year. **Sample
  persons with an occupation code** (any employment status), pooled over the 12 years: juniors
  22–25 median 76 per occupation-year (10th percentile 12, 90th 612; 1,171 of 6,502 occupation-years
  below 20); seniors 35–54 median 508 (10th 87). Per-year counts were written only to a
  gitignored file for the dry run's cell sizes, which uses their mean over years.
- OEWS May 2019 national 4-digit file: 250 industries (20 OEWS aggregates such as 3250A1 or 327000,
  split to their member codes [D4]), 98.1% of employment in published detailed occupations, 92.4%
  mapped to OCC2010 through Paper 3's patterns and 5.6% through the broad-group fallback for hybrid
  codes (e.g. 15-1256) [D5]; 258 bridged units with staffing; sd of E<sub>i</sub> 0.58 across units
  (0.60 weighted by OEWS employment); shock-level effective number of occupations 1/HHI = 90.6.
- The NAICS 2017–2022 concordance: connected components at 4 digits [D4]: three multi-code units
  (retail trade 441–459 except a few, 22 codes; 5131, 5161, 5162, 5192; 5171, 5178); software
  publishers (5112 → 5132) and 5415 are their own units.
- Exposure (treatment): 475 OCC2010 cells with Eloundou human beta (one of Paper 3's 476 has no
  primary score); the software group on OCC2010 is two cells, 1010 (96th percentile) and 1020
  (75th percentile), because Census 2018 codes 1021 (15-1252) and 1022 (15-1253) both map to OCC2010
  1020 [D6]; data scientists (15-2051) are in Census code 1240 (OCC2010 1240, other mathematical
  science occupations); 1220 is operations research analysts. Dingel–Neiman teleworkability
  covers 452 of the 475 cells.
- CPS basic monthly (Paper 3b's extract 3): 140 months 2015-01 to 2026-09, October 2025 missing;
  the variable list. FRED DGS2 (from 1976) and FEDFUNDS (from 1954): date ranges.

**General knowledge of the drafter (from training, not from the data).** That young workers' hiring
is more cyclical than older workers'; that tech hiring fell in 2022–23; that Section 174
amortisation of software R&D took effect for tax years from 2022. None is a Paper 4 outcome.

### 0.3 Not seen

The QWI, J2J, ACS PUMS and OEWS May 2019 industry files were downloaded on 2026-11-05 and only
their structure was read (section 0.2). No QWI, J2J or CPS outcome value, no ACS employment
status, earnings, hours or weeks, and no NLSY value has been opened for Paper 4. No junior–senior
contrast of any kind has been computed on any data by the program; the dry run on the real layout
used simulated outcomes only.

## 1. Question, scope and estimands

### 1.1 Questions

From docs/program_plan.md (Paper 4): when AI absorbs junior tasks, how many people reach senior
expertise 10–20 years later, at what wage premium, and which policies keep the pipeline open? This
document covers the first link of that chain, which can be measured now:

1. Did hiring and employment of juniors fall, relative to seniors in the same industry or
   occupation, more where exposure to generative AI is higher, after November 2022? (H1, H2)
2. Did the earnings of juniors fall relative to seniors' in the same occupation where exposure is
   higher (seniority-biased change)? (H3)
3. Who is missing, how many jobs and how much pay that is, and what it implies for the number of
   people at the next career stage about ten years later if nothing else adjusts? (sections 11 and
   M1)

The plan's "testable prediction" (occupations that cut junior hiring now later show senior shortages
and rising senior premia) needs data a decade away; this document fixes now how it will be tested
then (section 15, RP rule 6), so the later test is not designed after the fact.

### 1.2 Scope of this document [Q1]

In: H1–H3, the secondary analyses S1–S6, the economic magnitudes and the accounting projection M1.
Out, for a later Paper 4b preregistration (Q1, decided 2026-10-28) written before any Paper 4 result is used in
it: the calibrated overlapping-generations model of the plan (learning under AI, the Garicano–Rayo
viability condition, the policy counterfactuals: training subsidies, a tax on automation profits
with training support, apprenticeship support, guardrails). Paper 4b would supply Paper 7b's
apprenticeship counterfactual (p7_keeping_pace.md Q3) and the senior-supply path that Paper 7
currently treats as a scenario.

### 1.3 Definitions shared with other papers (not changed here)

- **Exposure:** Eloundou et al. human-rated beta at commit 0471612, standardised to mean 0, sd 1
  across occupations weighted by OEWS May 2021 employment (p2_new_work.md §5 and Q13; Paper 3 A1).
  Aggregation from O\*NET-SOC to SOC and to OCC2010 as employment-weighted means with OEWS May
  2021 weights (`ailabor.build.exposure`). "Per sd" below always means per sd of this
  occupation-level distribution, including for industries (section 5).
- **Treatment date:** 30 November 2022 (ChatGPT release; ES "Known breaks").
- **Software groups (author's, as for Papers 2 and 5):** SOC 15-1252, 15-1251, 15-1253 main;
  15-1221 and 15-2051 reported separately; industries NAICS 5415 and software publishers (5112 in
  NAICS 2017; 513210 in NAICS 2022), with 518 as related. Census occupation codes for the ACS:
  1010, 1021, 1022 for the main group (on OCC2010: 1010 and 1020, two cells; layout check) and,
  for data scientists, Census 1240 (OCC2010 1240, which also holds mathematicians and
  statisticians; 1220 in the draft was operations research analysts) [D6], as in p2_new_work.md
  §6.3 and Paper 2's decision (a) of 2026-11-05.
- **Deflator:** CPI-U NSA (FRED CPIAUCNS), annual average for ACS earnings (after ADJINC), as Papers
  2, 3 and 7.
- **Worker units:** jobs and pay at pre-shock levels (HANDOFF item 2); here the 2019 ACS and QWI
  levels, reported in 2021 dollars to match Papers 2 and 3.
- **NAICS 2022 bridge:** no splice without a bridge (p2_new_work.md Q12; ES "Classification and
  measurement breaks").

### 1.4 New definitions

- **Juniors and seniors [Q5].** QWI: juniors are band A03 (22–24); seniors A05 + A06 (35–54); A04
  (25–34) is the next rung, reported separately. ACS and CPS: juniors 22–25 (the band of Canaries,
  Humlum–Vestergaard, Massenkoff–McCrory and Fairlie–Wu); seniors 35–54; 26–34 the next rung. The
  program's wider band 22–29 (Paper 2 S7, Paper 7 M1) is reported for every ACS estimate so the
  papers line up. Age is a proxy for career stage; potential experience (age − years of schooling
  − 6 ≤ 3) is a robustness check in the ACS.
- **Pre and post windows [Q8].** QWI: pre 2015Q1–2019Q4, post 2023Q1 to the last quarter of the
  release pinned at the freeze (**R2026Q3, whose last quarter is 2025Q4** in 49 of 51 state files,
  so the post window is 2023Q1–2025Q4, 12 quarters [D1]; R2026Q4 had 20 of 51 states at the pull,
  2026-11-05, and is not used);
  2020Q1–2022Q4 are excluded (COVID and the quarter of the release). ACS: pre 2015–2019; post
  2023, 2024 and 2025 if the 2025 1-year PUMS is released before the freeze (its date is "TBD"
  after a disclosure-avoidance order; section 3); 2020 (experimental), 2021 and 2022 excluded.

### 1.5 Estimands

Each is a triple difference: the change, from pre to post, in the log of a junior quantity minus
the log of the same senior quantity in the same cell, per sd of exposure. A negative value means
juniors lost ground relative to seniors where exposure is higher. "Relative" is essential: the
estimands cannot say whether juniors fell or seniors rose (Chandar–Klein Teeselink find the junior
share fell because senior employment grew), so the junior and senior levels are always shown
beside each estimate (section 10, S6).

## 2. Hypotheses, margins and decision rules

All tests are two-sided. No direction is presumed: fewer juniors where exposure is high, more, or
no difference are equally reportable; so is a junior–senior pay gap that widened, narrowed or held
(HANDOFF decision 1).

**Confirmatory: H2, H3 (author decision 2026-10-28, Q3). Secondary: H1 (disclosed replication of
Tucker 2026, Q2), S1 (software), S2 (ladder), S3–S6.** **Secondary hypotheses family:** H1, S1 and S2
form one secondary family (Benjamini–Hochberg at 10%), as Paper 2's H3/H4 and Paper 8's H2 are
secondary families. H1's provisional MDE is about its margin (section 12), so its inconclusive label
would be unsurprising under a true effect of size Δ. **No-power statement for S1 and S2, stated
before any result:** S1 compares one group of three occupations (and
two industries) with placebo groups and S2 has about twenty sector clusters; on the rough numbers of
section 12 their MDEs are several times their margins, so an inconclusive label is expected even if
the true change equals Δ. Their estimates, intervals and placebo distributions are reported in full;
their labels are secondary labels.

| | Estimand | Null | Δ (source) [Q4] | Data | How it can fail |
|---|---|---|---|---|---|
| H1 junior hires (secondary; replication of Tucker 2026) | β<sub>1</sub>: change in log new hires of ages 22–24 relative to 35–54, per sd of industry exposure, post vs pre | β<sub>1</sub> = 0 | 0.045 log points per sd (prior literature: the smallest firm-adjusted Canaries estimate, 13% for the top exposure quintile against the bottom, divided by 2.8, the distance in sd between the means of the top and bottom quintiles of a normal variable; Hosseini Maasoum–Lichtinger's 8–9% at adopters is of the same order) | QWI, state × NAICS 4-digit × quarter | The 90% interval lies inside ±0.045: junior hiring did not tilt against exposed industries by an economically relevant amount; or the interval lies above +0.045: exposed industries hired relatively more juniors |
| H2 junior employment | β<sub>2</sub>: change in log employment of ages 22–25 relative to 35–54, per sd of occupation exposure | β<sub>2</sub> = 0 | 0.045 (same source and scale as H1, so H1 and H2 are comparable; about 200,000 junior jobs on the rough 2019 scale of section 11 [layout]) | ACS 1-year PUMS, OCC2010 × year | As H1 |
| H3 junior–senior pay gap | β<sub>3</sub>: change in log annual earnings of full-time, full-year workers aged 22–25 relative to 35–54 in the same occupation, per sd of exposure | β<sub>3</sub> = 0 | 0.03 (design benchmark: the 3% real pay change the author fixed for Paper 2's H4b; also above the 2% bound Humlum–Vestergaard place on average earnings effects) | ACS 1-year PUMS | The interval lies inside ±0.03: no seniority-biased change in pay of practical size; or above +0.03: juniors gained relative to seniors where exposure is high |
| S1 software (secondary) | β<sub>S1</sub>: the H1 and H2 contrasts for the software group against placebo groups | 0 | 0.10 (design benchmark: a tenth more or fewer junior jobs relative to seniors; about twice the per-sd margin, since the group sits at the 72nd–97th percentiles of exposure) | ACS; QWI 5415, 5112/513210 | Interval inside ±0.10 |
| S2 ladder (secondary) | β<sub>S2</sub>: change in log job-to-job hires of ages 25–34 relative to 35–54, per sd of sector exposure | 0 | 0.045 (as H1) | J2J, state × NAICS sector | Interval inside ±0.045 |

**Decision rule for each H (labels as a column, never the headline; ES rule 8).** α = 0.05,
Holm-adjusted over the confirmatory family H2, H3 (section 7). H1, S1 and S2 get the same three
labels as a secondary family, with Benjamini–Hochberg q-values at 10% in place of Holm, as for the
other secondary families of the program:
- *Detected:* adjusted p < 0.05 (secondary: q < 0.10); reported with its sign, whichever it is.
- *No difference of practical size:* the 90% interval lies inside (−Δ, +Δ) (two one-sided tests at
  5%).
- *Inconclusive:* neither; reported as such, never as "no effect".

Every result leads with the point estimate, its 90% and 95% intervals, the raw and adjusted
p-values (Holm for H2–H3, BH for H1, S1 and S2), Δ with its source, the interval's position relative to 0
and ±Δ, and the MDE and power at Δ from the dry run; then its size in jobs and pay (section 11).

**How the paper's central claim can fail.** The missing-juniors story needs juniors to lose ground
where exposure is high (H2 negative beyond Δ) and, if AI substitutes for junior work and complements
senior work, the pay gap to move against juniors too (H3 negative). It fails if H2 is *no
difference of practical size* or positive: in public occupation data the entry rung has not thinned
where exposure is high, and the pipeline enters Paper 7 without a junior shock; H1 is then read
beside it as the replication of the published hires result, agreeing or not. It is weakened if H2
is negative but H3 is not: fewer juniors without a relative pay loss fits a demand shift that
falls on hiring alone (or a cyclical freeze), not seniority-biased substitution. Each of these
outcomes is reported with the same prominence as its opposite.

## 3. Data

### 3.1 Sources, licence and access

No source below needs payment. The QWI and J2J bulk files need no key (the Census API would, and is
not used). IPUMS CPS uses the author's existing key (as Paper 3); nothing is pulled from IPUMS in
this PR. Nothing has been downloaded for Paper 4 yet (section 0.3).

| Source | Use | Access | Version | Licence / redistribute | Status |
|---|---|---|---|---|---|
| LEHD Quarterly Workforce Indicators, state files, sex × age (`sa`), firm-level (`f`), private ownership (`op`, code A05 "All Private"; the draft's "all ownership" was a mislabel, layout check [D8]), NAICS 4-digit (`n4`), state geography (`gs`); indicators HirN, HirA, Emp, EmpS, Sep, EarnS, EarnHirNS, status flags | H1; S1 (industries); S4 (firm age and size, `fa`/`fs` files) | lehd.ces.census.gov bulk CSV, no login | R2026Q3 pinned (data to 2025Q4; R2026Q4 had 20 of 51 states on 2026-11-05) | US government work; cite the Census Bureau, the LEHD program and the release ID; do not alter the precision of published values (Census API terms) | Pulled 2026-11-05 (`p4_qwi`, `p4_qwi_firm`) |
| National QWI (beta) | Not used for estimation (NAICS sectors only, private only); a sector-level consistency check of state sums | as above | R2026Q3 | as above | Pulled 2026-11-05 (`qwi_us_sa_f_gn_ns_op_u`) |
| LEHD Job-to-Job Flows (J2J), `sa` by sector | S2 | as above | R2026Q3: data to 2025Q3 | as above | Pulled 2026-11-05 (`p4_j2j`; ownership A00) |
| Census ACS 1-year PUMS, person files, 2010–2019, 2021–2024 (2021–2022 for robustness 7 only; 2025 if released before the freeze) | H2, H3, S1, S5, M1, section 11; placebo date (2010–2017); 80 replicate weights | census.gov, no login | 2024 PUMS released 2025-12-04; 2025 PUMS not released on 2026-11-05 (HTTP 404) | Public domain; cite the Census Bureau | Pulled 2026-11-05 (`p4_acs_pums`) |
| BLS OEWS national industry-specific estimates, May 2019, NAICS 4-digit | Industry exposure (staffing shares) [Q6] | bls.gov, no login (scripts get HTTP 403; the Internet Archive's copy was pulled, to be verified once by browser) | May 2019 (NAICS 2017; hybrid SOC) | Public domain | Pulled 2026-11-05 (`p4_oews_2019_ind`) |
| BLS OEWS national, May 2021 | Exposure weights | — | as Papers 2 and 3 | Public domain | Pulled |
| Eloundou et al. labels | Treatment | GitHub, commit 0471612 | as Paper 3 | MIT | Pulled |
| AIOE; SML; Webb; Autor–Dorn RTI | Alternative exposure and placebos | as Paper 3 | as Paper 3 | AIOE, Webb, Autor–Dorn: none stated (ask); SML: CC BY 4.0 | Pulled |
| IPUMS CPS basic monthly, 2015-01 to the last month before the freeze | S3 (timing, entry flows) [Q11] | IPUMS API (author's existing key) | October 2025 was never collected; Paper 3b's extract 3 (to 2026-09) is used | IPUMS terms: no redistribution of microdata; cite | Pulled for Paper 3b 2026-11-05 |
| Dingel–Neiman teleworkability by occupation | Robustness: remote-work co-treatment [Q10] | GitHub `jdingel/DingelNeiman-workathome` | commit 3ebab4f (Paper 3b's pull) | GPL-3.0 (repository licence, read from GitHub metadata 2026-10-28; whether it is meant to cover the scores is not stated) | Pulled for Paper 3b 2026-11-05 |
| FRED: 2-year Treasury yield (DGS2), effective federal funds rate | Robustness: rate sensitivity (section 6.5) [Q9] | FRED, no key | to the end of the pre window | Treasury and Board data, public domain; cite FRED | Pulled 2026-11-05 (DGS2 Paper 3b's pull; FEDFUNDS `p4_fred`) |
| CPI-U NSA (CPIAUCNS) | Deflator | FRED | as Paper 3 | Public domain | Pulled |
| NLSY97 | Not used here; Paper 4b (pre-AI experience–wage profiles) | NLS Investigator (download without an account appears possible, untested) | Rounds 1–21 released 2026-01-23 | BLS; terms to be read at the pull | Not pulled |
| Résumé and promotion data (Revelio, Lightcast, LinkedIn) | Not used | — | — | Commercial or application-only; Revelio's free RPLS has no age or seniority | The plan's promotion rates have no free source [Q15] |
| ADP payroll | Not used | — | — | Available only through coauthorship | — |

Also pulled (2026-11-05): the Census NAICS 2017↔2022 concordances (`p4_naics`, for the bridge of
section 3.2) and the LEHD schema V4.14.0 label files (`p4_lehd_schema`).

**Permissions.** No new source lacks a licence. The rows for AIOE, Webb and Autor–Dorn in
docs/permissions.md are extended to Paper 4; the QWI and J2J, the ACS PUMS (Paper 4 added), IPUMS
CPS monthly (Paper 4 added) and Dingel–Neiman (GPL-3.0) go under "attribution or conditions only".

### 3.2 Units, cells and vintages

- **QWI cells:** state s × NAICS 4-digit industry i × age band a × quarter t, sexes combined,
  private ownership (A05, the `op` files [D8]). NAICS vintage of the QWI history (layout check):
  **every quarter is on NAICS 2022**, so the QWI history needs no bridge of its own; the staffing
  shares (OEWS May 2019, NAICS 2017) are joined to it through the 2017↔2022 concordance:
  industries changed between the vintages are aggregated to the finest consistent set, the
  connected components of the 6-digit concordance at 4 digits (258 units with staffing; three
  multi-code units) [D4], before any value is read (Q12 of Paper 2). Status flags: values flagged
  −2, −1, 5 or 11 are missing [D3] (PPML drops them); a band is missing if any of its age groups is,
  and a bridged unit if any of its industries is; the share of missing junior cells by exposure
  quintile (layout check) is 19.5%, 17.9%, 12.1%, 13.5% and 12.3% (quintiles 1–5), and a
  balanced-panel robustness uses only state × unit series never missing.
- **ACS occupations:** OCC2010 harmonised (2010 Census codes in 2010–2011, their 2012 revision in
  2012–2017, 2018 codes from 2018; layout check),
  mapped with Paper 3's crosswalks (census2010_to_occ2010, census2018_to_occ2010); about 476
  OCC2010 cells with exposure. Many-to-many splits use 2019 employment shares (ES).
- **ACS sample:** civilians aged 22–25 and 35–54 (also 26–34 and 22–29 for reporting), not living
  in group quarters; employment = ESR 1, 2, 4, 5 (at work or with a job, civilian or armed forces;
  armed forces excluded by occupation). H3 sample: full-time, full-year wage and salary workers
  (WKHP ≥ 35; worked 50–52 weeks: WKW = 1 before 2019, WKWN ≥ 50 from 2019), WAGP > 0, ADJINC
  applied, then CPI to 2021 dollars; enrolled students excluded (SCH = 2, 3).
- **Industry exposure:** E<sub>i</sub> = Σ<sub>o</sub> s<sub>io</sub> e<sub>o</sub>, with
  s<sub>io</sub> the May 2019 OEWS employment share of occupation o in industry i and
  e<sub>o</sub> the standardised occupation exposure (section 5) [Q6]. OEWS detailed rows with
  suppressed employment are left out of the shares; hybrid SOC codes without a Census match take
  the OEWS-2021-weighted mean exposure of their SOC broad group [D5]; an OEWS aggregate code (e.g.
  3250A1) contributes its staffing to each member industry with its employment split equally
  [D4].

## 4. Outcomes

- **H1:** QWI HirN, new hires (accessions not recalled from the previous year; excludes recalls,
  which swung with COVID); HirA as robustness [Q7].
- **H2:** ACS person-weighted employment counts N<sub>o,a,y</sub> (sums of PWGTP).
- **H3:** ACS log annual wage and salary earnings of the H3 sample.
- **S2:** J2J job-to-job hires (EE plus AQ), ages 25–34 and 35–54.
- **S3:** CPS monthly employment and entry flows (non-employment to employment) of 22–25-year-olds by
  occupation (matched month to month with CPSIDP).
- **S6:** junior and senior levels separately, for every H.

## 5. Treatment: exposure

- **Primary:** Eloundou human beta, standardised as in section 1.3. Occupations: e<sub>o</sub> on
  OCC2010. Industries: E<sub>i</sub> in the same units (not re-standardised; its sd is smaller than
  1: 0.58 across the 258 units, 0.60 weighted by OEWS employment; layout check), so
  β<sub>1</sub> and β<sub>2</sub> are on one scale.
- **Reported alongside, in one table and one figure:** Eloundou GPT-4 beta (the measure of Canaries
  and Tucker, so the comparison in section 16 is like for like) [Q14]; the pre-2022-task
  recomputation; AIOE; SML; Webb AI. Webb robot exposure and RTI are placebo treatments (as Paper 3
  A8 and Paper 2).
- **Binned:** employment-weighted quintiles of e<sub>o</sub> (and of E<sub>i</sub>), shown as level
  effects with the main estimate (ES "Continuous intensity, common date"); clustering never on bins.
- **Augmentation vs automation:** exploratory only, as Paper 3 A9 and Paper 2 Q11 (no pre-2022
  measure splits them; Canaries uses the post-2022 Anthropic Economic Index, which is post-treatment
  here).

## 6. Estimating equations and identification

### 6.1 H1: junior hires (QWI)

Poisson pseudo-maximum likelihood on hires counts H<sub>s,i,a,t</sub> for a ∈ {junior, senior}:

```math
\mathbb{E}\left[H_{s,i,a,t}\right] = \exp\!\Big(\beta_1\, E_i\, \mathrm{Post}_t\, J_a \;+\; \alpha_{s,i,a,q(t)} \;+\; \gamma_{s,a,t} \;+\; \delta_{s,i,t}\Big)
```

J<sub>a</sub> = 1 for 22–24; Post<sub>t</sub> = 1 from 2023Q1. α<sub>s,i,a,q(t)</sub> are cell × age ×
calendar-quarter effects (age-specific seasonality by industry; QWI is unadjusted, ES
"Seasonality"); γ<sub>s,a,t</sub> absorb every state-wide age-specific shock in every quarter,
including the general fall in young hiring; δ<sub>s,i,t</sub> absorb every industry shock common to
both ages in each state and quarter, including the rate shock's effect on total hiring. β<sub>1</sub>
is identified only from the junior–senior gap moving differently with industry exposure.

**Event study.** The same equation with Post replaced by year-quarter dummies (reference: the four
quarters of 2019, because the cell × age × calendar-quarter effects absorb the sum of each calendar
quarter's dummies, so a single reference quarter leaves three dummies unidentified (found in the dry-run build) (author decision 2026-10-29, before the freeze); 2020Q1–2022Q4 excluded), for the pre-trend and the timing figure.

**Identifying assumption.** Absent generative AI, the junior–senior gap in new hires would have
moved the same way after 2022 in industries of different exposure (a parallel-trends assumption on
the triple difference). With a continuous dose and a common date, β<sub>1</sub> is a causal response
only under the stronger condition of no selection on gains (Callaway–Goodman-Bacon–Sant'Anna; ES);
the binned level effects are shown for that reason.

**Shift-share structure.** E<sub>i</sub> is a share-weighted sum of occupation exposure. Neither the
shares nor the occupation scores are as good as randomly assigned; identification rests on the
triple-difference assumption above, not on shift-share exogeneity. The shock-level effective sample
size (1/HHI of the occupation weights in E) and Adão–Kolesár–Morales standard errors (R ShiftShareSE)
are reported as diagnostics (ES "Shift-share exposure"). The AKM SE is computed for the linear form
of H1 (the industry-level pre-to-post change in the log junior–senior gap of national hires on
E<sub>i</sub>) with the 22 major occupation groups as the shocks, since 476 occupation shocks exceed
the about 300 industries and leave AKM unidentified; the effective number of group shocks (1/HHI)
is reported beside it (author decision 2026-10-29, before the freeze).

### 6.2 H2: junior employment (ACS)

```math
\mathbb{E}\left[N_{o,a,y}\right] = \exp\!\Big(\beta_2\, e_o\, \mathrm{Post}_y\, J_a \;+\; \alpha_{o,a} \;+\; \gamma_{a,y} \;+\; \delta_{o,y}\Big)
```

on person-weighted counts (PPML is consistent for non-negative weighted counts). δ<sub>o,y</sub>
absorbs occupation shocks common to both ages, including the 2024 population-control revision's
level effect; γ<sub>a,y</sub> the age-wide shocks. Year dummies replace Post for the event study
(reference 2019).

### 6.3 H3: junior–senior pay gap (ACS)

Person-level least squares on the H3 sample, juniors and seniors:

```math
\ln w_{p} = \beta_3\, e_{o(p)}\, \mathrm{Post}_{y(p)}\, J_p \;+\; \alpha_{o,a} \;+\; \gamma_{a,y,k} \;+\; \delta_{o,y} \;+\; X_p'\theta \;+\; \varepsilon_p
```

with k the education group (less than BA, BA, graduate) and X<sub>p</sub> sex, race and Hispanic
origin, and state, all pre-determined. Usual hours are not a control (post-treatment). Weighted by
PWGTP (population-average effect) with the unweighted estimate reported (ES "Survey weights").

**Composition.** If AI makes firms hire fewer and stronger juniors, the surviving juniors' average
pay rises, biasing β<sub>3</sub> upward (against finding seniority-biased change). This is stated
with every H3 result, beside H2; the median gap (RIF regression at the median) is a robustness check.

### 6.4 Secondary designs (section 10)

S1 replaces e<sub>o</sub> (E<sub>i</sub>) with a software-group indicator, with placebo groups
drawn from a **size-matched pool**: for each member of the software group, the 20 occupations
(industries) outside the group nearest to it in log 2019 junior employment (junior hires, QWI);
each placebo group takes one unit from each member's pool, no unit twice (layout check: the
ACS group is OCC2010 1010 and 1020, two units [D6]; the QWI group NAICS 5415 and 5132) (author decision
2026-11-01, before the freeze, replacing "2019 junior employment above the software group's median
member", whose randomisation test was over-sized in the dry run), and randomisation inference over
them. If the dry-run size check of the matched test fails for a source, S1 from that source is
reported as descriptive (author decision 2026-11-01, fixed before the re-check); none failed
(sizes 0.064–0.075) on the simulated layout. On the real layout (2026-11-05) S1 (QWI) failed at
φ = 1 (size 0.105, inverted-interval coverage 0.885), so **S1 (QWI) is descriptive** (author
decision P4-b, 2026-11-05, before the freeze): its estimate, p and interval are reported, without a
label and outside the secondary family, which is H1, S1 (ACS employment) and S2. **S1's interval** (for its labels) inverts the matched randomisation test:
b0 is kept when the shifted group statistic b<sub>G</sub> − b0 has randomisation p > α against
the placebo groups, so the 95% (90%) interval is b<sub>G</sub> ± the 50th (100th) largest
|placebo statistic| of 999; it replaces the group's cluster-robust interval, which covered only
about half the time in the dry run (author decision 2026-11-02, before the freeze; dry-run
coverage 0.920–0.964, section 13). S2 is H1 on J2J with ages
25–34 against 35–54 and sector exposure.

### 6.5 Threats common to all designs

- **Interest rates.** Young hiring is the most rate-sensitive margin, and exposed industries
  (information, finance, professional services) are rate-sensitive. Robustness [Q9]: each industry's
  pre-period sensitivity of the junior–senior hires gap to the 2-year Treasury yield, estimated on
  2005Q1–2019Q4 QWI (pre-period only; per industry, OLS of the national junior–senior log hires gap
  on the yield with calendar-quarter dummies and no trend (author decision 2026-10-29, before the freeze)), interacted with Post, added to H1 (and the occupation analogue
  for H2 via 2019 industry mix); bootstrapped as a generated regressor. Tucker attributes up to a
  quarter of the decline to monetary shocks. The dry run found the two-step estimate biased (about
  −⅓Δ; bootstrap coverage 0.78–0.79). The pairs bootstrap and step 1 are investigated and a fix
  is re-checked against the original criterion before the freeze (protocol in
  papers/p4_missing_juniors/analysis/dryrun/design.md section 8.3); **if no fix passes, this
  robustness check is descriptive**: the estimate with and without the control is shown, its
  interval labelled as failing the dry-run check, no label (author decision 2026-11-01, before the
  freeze). **Result (2026-11-02): no fix passed, so robustness 9 is descriptive.** Three
  candidates were tried (section 13); the last, a regression calibration of step 1 with a
  split-half reliability, removed the bias but its bootstrap interval covered 0.945 and 0.890 on
  the check's draws, the second below the 2-MCSE edge (0.899). The descriptive comparison shows
  both step-1 versions, the specification above (ρ̂) and the split-half calibrated ρ̃, the latter
  labelled as the less biased one, each with its bootstrap interval labelled as failing the check
  (author decision 2026-11-02, before the freeze).
- **Remote work.** Lambert and Schindler find the AI coefficient attenuates when teleworkability
  enters jointly (Spearman 0.77 between the two). Robustness [Q10]: Dingel–Neiman teleworkability ×
  Post × J added; reported in the main table beside the headline.
- **Software R&D tax (Section 174).** Amortisation from tax years 2022 hit software-intensive
  industries; stated with every H1 and S1 result; no adjustment (as Paper 2 Q14).
- **Post-COVID tech correction and pre-ChatGPT turns.** Frank et al., Iscenko–Curto Millet and the
  NY Fed find exposed work turned in early 2022. The 2020–2022 gap and the event study show the
  timing; the pre-trend gate (section 8) governs the wording.
- **Cohort size and schooling.** Changes in cohort size and enrolment move junior counts; the
  γ<sub>a,y</sub> and γ<sub>s,a,t</sub> effects absorb them economy-wide; S5 shows results by
  education.
- **Measurement.** QWI noise infusion and suppression (section 3.2); ACS 2024 population controls;
  CPS October 2025 missing.

## 7. Inference and multiple testing

- **Clusters:** NAICS 4-digit industry for H1 (treatment level; 258 bridged units, layout check);
  OCC2010 occupation for H2 and H3 (475). CR1 for PPML (CR3 is not available for `fepois`), CR3 for
  OLS (H3) with pyfixest's CRV3 scaling; R reference fixest (CR1, and the leave-one-occupation-out
  refits for CR3, since clubSandwich's CR3 is singular with effects nested in the clusters) (author decision 2026-10-29, before the freeze). ACS replicate-weight (SDR, 80 replicates) SEs are
  computed for H2 and H3 and the cluster-robust SE is checked to be at least as large (ES).
- **Design-based check:** a randomisation p-value permuting exposure across industries (H1) and
  occupations (H2, H3), 999 draws, reported beside the cluster-robust one. The statistic is the
  one-step score estimate from one restricted fit (β = 0), exact under the sharp null; the S1
  placebo-group test uses the same statistic (author decision 2026-10-29, before the freeze).
  For H1 the cluster-robust test is the test of record; the randomisation p-value is reported
  beside it with its size measured in the dry run (0.035 at φ = 1, 0.005 at φ = 3, so
  conservative), and this is disclosed with every H1 result (author decision 2026-11-01, before the
  freeze).
- **Test of record for H1 and H2 (author decision P4-a, 2026-11-05, before the freeze; it replaces
  the cluster-robust test of record of the bullet above):** the restricted wild score bootstrap of
  the S2 bullet below (Kline–Santos 2012, Webb weights, 999 draws, clusters = the units: bridged
  NAICS units for H1, OCC2010 cells for H2), whose p-value of β = 0 enters the labels, Holm (H2)
  and BH (H1); the 90% and 95% intervals invert it: b0 is kept when the same test of β = b0
  (restricted fit with offset b0 x, the same bootstrap draws at every b0) has p ≥ α, the set
  taken to be an interval around the estimate (`p4_estimators.ppml_wild_record`). The magnitudes
  and M1 (section 11) use these intervals. The CR1 SE, interval and p and the randomisation p are
  reported beside it, with the real-layout dry run's CR1 size and coverage (section 12). Reason:
  on the real layout CR1 was liberal (H1 size 0.11–0.12, H2 coverage 0.898 at +Δ), the wild test
  was not (section 13). Robustness, placebo and subgroup specifications keep CR1 (section 9).
- **S2:** about 20 sector clusters: wild cluster restricted bootstrap with Webb weights (ES "Few
  clusters"), in its PPML form, the restricted wild score bootstrap (Kline–Santos 2012) (author decision 2026-10-29, before the freeze).
- **Confirmatory family:** H2, H3 (Q3). **Holm** over the two raw p-values (different estimators
  and samples, so Romano–Wolf's joint resampling is not available; Holm is valid under any
  dependence).
- **Secondary families,** each Benjamini–Hochberg at 10%: H1, S1, S2 (the secondary hypotheses
  family; H1 the disclosed replication, S1–S2 with the no-power statement);
  S3; S4 heterogeneity; S5 by group; the exposure-measure comparison.
- **Repeated looks:** section 15.

## 8. Pre-trends, placebos and pretests

- **Pre-trends.** Event-study coefficients for 2015Q1–2018Q4 (H1; 2019 is the reference year) and
  2015–2018 (H2, H3), with a joint Wald test. Rambachan–Roth relative-magnitudes intervals with
  M̄ = 1 primary, 0.5 and 2 reported (ES "Differential pre-trends"). The excluded years enter the
  bound as unobserved periods (ACS 2020–2022, QWI 2020Q1–2022Q4), so it scales with elapsed time:
  2019 to 2023 is four steps, not one (author decision 2026-10-29, before the freeze).
  **How the gap enters (author decision 2026-11-01, before the freeze).** The dry run's
  implementation (inserted periods with inflated variance) left the bound unbounded within the grid.
  Two variants are compared on the same simulated draws: (a) the inserted periods without variance
  inflation (coefficient 0, variance 0, so only the relative-magnitudes restriction bounds the trend
  in the gap), and (b) no inserted periods, one 2019→2023 step with M̄ scaled by the elapsed steps
  (ACS 4, QWI 13 quarters). **Choice rule, fixed before the comparison:** a variant keeps coverage
  if its M̄ = 1 interval covers the truth in at least 93% of replications in each of the six dry-run
  event-study cells (H1, H2, H3 × no trend, planted trend; 2-MCSE rule); if both keep coverage, the
  one with the smaller median M̄ = 1 width in more of the six cells is used (a 3–3 tie broken by the
  geometric mean of the width ratios); if only one keeps coverage, that one; if neither, the choice
  returns to the author. The grid of the interval is HonestDiD's default (±20 sd of the target)
  widened to span the identified set (design.md section 8.1), the same for both. **Result
  (2026-11-02): both kept coverage (100% in all six cells, no grid-edge hit) and (b) was narrower
  in five of six cells (widths within 1%), so the bound uses (b): no inserted periods, the
  2019→2023 step bounded by M̄ × 4 (ACS) or M̄ × 13 (QWI quarters), later steps by M̄.** The
  bound is finite but wide (median M̄ = 1 width about 10Δ for H2, 6Δ for H3, 117Δ for H1 without
  a pre-trend). **H1's bound uses annual averages of its quarterly event-study coefficients**
  (2015–2018; 2023, 2024, and 2025, each from four quarters now that the post window ends 2025Q4
  [D1]; reference 2019; the 2019→2023 step
  bounded by M̄ × 4; the target still the average of the quarterly post coefficients, 12 with
  R2026Q3) (author
  decision 2026-11-02, before the freeze; the quarterly bound's steps were noisy single quarters
  and its gap 13 steps). Dry run: coverage 100% in both cells, median M̄ = 1 width 26Δ without a
  pre-trend (117Δ quarterly). In every dry-run replication the M̄ = 1 interval contained 0, so the
  gate below turned on the pre-test alone.
- **H1's joint pre-trend test is bootstrap-calibrated** (author decision 2026-11-01, before the
  freeze; as Paper 6's decision B): the restricted wild score bootstrap (Kline–Santos, Webb
  weights, 999 draws; the PPML form of the restricted wild cluster bootstrap, as for S2) of the
  16 pre-period coefficients, statistic the score form of the cluster-robust Wald test, in place
  of the asymptotic F test, which rejected in 49% of dry-run replications without a pre-trend.
  **H2 and H3 use the same bootstrap-calibrated test** (author decision 2026-11-02, before the
  freeze; their F tests rejected in 14.4% and 11.4%): H2 in its PPML form, H3 in its WLS form
  (pre-period columns partialled on the nested effects and every other column under the weights,
  occupation score sums). Dry-run sizes: H1 0.050, H2 0.042, H3 0.072.
- **Gate, fixed now (as Paper 3 §9 and Paper 2 §8):** if the joint pre-trend test has raw p < 0.05
  and the M̄ = 1 interval includes zero, that H is worded as descriptive, not causal. The numbers are
  identical in both branches; only the wording changes; both are shown.
- **Placebo date:** the H1 equation with 2010Q1–2014Q4 as pre and 2015Q1–2017Q4 as post; the H2 and
  H3 equations with 2010–2013 against 2015–2017 (ACS 2010 codes in both).
- **Placebo age:** 55–64 against 35–54 (no junior content; a non-zero estimate signals an
  age-composition artefact).
- **Placebo treatments:** Webb robot exposure, RTI, AIOE (correlation 0.88 with Eloundou noted).
- **Pretests that select a model:** none. The pre-trend gate changes wording only, and both branches
  are always shown (ES rule 3a not engaged).

## 9. Robustness (all reported)

1. HirA in place of HirN. 2. Balanced panel of never-suppressed QWI cells. 3. National sums of state
cells (NAICS 4-digit × quarter) in place of state cells. 4. Juniors 22–29 (ACS) and 25–34 (QWI, the
next rung) [Q5]. 5. Seniors 35–44 only; 25–54 all non-juniors. 6. Potential experience ≤ 3 in place
of age (ACS). 7. Pre window starting 2012; pre window including 2022Q1–Q3 (2021–2022 ACS). 8. Post
window starting 2023Q3 (a half-year of diffusion). 9. Rate-sensitivity control (6.5) [Q9]; descriptive after the dry run (6.5). 10.
Teleworkability co-treatment (6.5) [Q10]. 11. Industry exposure from ACS 2019 staffing in place of
OEWS [Q6]. 12. Without 2024 ACS (population controls). 13. H3 median gap; H3 hourly wage. 14.
Unweighted H2 and H3. 15. All alternative exposure measures (section 5). 16. Leave-one-sector-out
for H1 (is it all information and professional services?). 17. H1 with QWI stable new hires
(HirNs) in place of HirN. 18. Wu's split of the H1 log count into the hire rate (new hires per
stable employment) and its employment base, each with the H1 equation (author decision 2026-10-28, prior-art audit).

## 10. Secondary and exploratory analyses

Secondary (fixed now; BH at 10% within each family; no confirmatory label):
- **S1 software group** (section 6.4; no-power statement in section 2): junior employment and pay
  in 15-1252, 15-1251, 15-1253 (ACS); junior hires in NAICS 5415 and 5112/513210 (QWI, bridged as
  Paper 2 Q12); 15-1221, 15-2051 and NAICS 518 shown separately. Canaries' CPS appendix has fewer
  than 50 young developers a month, which is why the ACS is used.
- **S2 ladder:** job-to-job hires at 25–34 (the rung after entry; Oreopoulos et al. find recovery
  from a bad entry runs through moves to better employers).
- **S3 timing and entry flows (CPS monthly) [Q11]:** quarterly event study of employment of 22–25s
  by occupation exposure, and the monthly transition rate from non-employment into employment in
  exposed occupations (as Massenkoff–McCrory and Atkinson–Yamco); October 2025 missing.
- **S4 heterogeneity:** by firm age and firm size (QWI `fa`, `fs`), sex (QWI and ACS), and region.
- **S5 who loses:** H2 and H3 by education (less than BA, BA, graduate), sex, race and Hispanic
  origin, and nativity (ACS).
- **S6 levels:** junior and senior employment and hires separately, by exposure quintile, so a
  relative fall can be read as juniors down, seniors up, or both.

Exploratory (own section, never relabelled): a US timing test after Lodefalk et al. (2026), the
QWI event study of the H1 contrast with 2022Q2–2022Q4 shown quarter by quarter (the Federal
Reserve's first hike, March 2022, precedes ChatGPT by eight months), no label (author decision 2026-10-28, prior-art audit);
augmentation versus automation splits; NAICS 6-digit
QWI (new in 2026); the J2J subsector research release; occupational destinations of juniors who
did not enter exposed work.

## 11. Economic magnitudes and who loses

Every estimate of H1–H3 is translated into jobs, hires and pay at 2019 levels, relative to the
counterfactual in which occupations (industries) above the employment-weighted mean exposure moved
like the mean:

```math
\text{Missing junior jobs} = \sum_{o:\,e_o>0} \left(1 - e^{\beta_2 e_o}\right) N_{o,J,2019},\qquad \text{Missing junior hires per year} = \sum_{s,i:\,E_i>0} \left(1 - e^{\beta_1 E_i}\right) \bar H_{s,i,J,2019}
```

and the wage bill as missing jobs times the 2019 mean annual earnings of juniors in those
occupations (2021 dollars). The sign is not presumed: a positive β gives "additional" jobs by the
same formula. Intervals come from the coefficient's interval. **Rough scale, from assumptions, not
data:** about 12 million employed 22–25-year-olds, of whom about half in occupations above mean
exposure, with mean e<sub>o</sub> of about 0.8 among them, so β = −0.045 corresponds to roughly
200,000 junior jobs, and at about $40,000 a year to about $8 billion a year of junior pay. These
numbers are not used for any choice. They were not replaced at the layout check, because the ACS
2019 values are employment and earnings by exposure; the run computes them (as Paper 3b).

**Who loses.** S5's groups, and whether the missing juniors are absent from employment or employed
elsewhere: the employment rate of 22–25s overall (ACS) is shown beside H2, since a relative fall in
exposed occupations with no fall overall means reallocation, not exclusion.

**Lifetime earnings (illustration, labelled).** For entrants who start in a lower-paying occupation
instead, the present value of lost earnings over ten years is shown for an initial loss of 5% and
9% fading linearly to zero by year 10 (loss L(10 − t)/9 in years t = 1, …, 10, discounted to year
1 (author decision 2026-10-29, before the freeze)), at a 3% discount rate, the shape reported for graduating in
a recession by Oreopoulos, von Wachter and Heisz (2012) [figure to be checked in the body of the
article before the freeze]. This is a scenario, not an estimate.

**M1, the pipeline projection (accounting, no label) [Q13].** Future next-stage workers implied by
missing juniors if nothing else adjusts:

```math
\Delta S_{o,\,y+9} = \pi_o\, \Delta J_{o,y},\qquad \pi_o = \frac{N_{o,\,31\text{–}34,\,2019}}{N_{o,\,22\text{–}25,\,2010}}
```

π<sub>o</sub> is a synthetic-cohort ratio from ACS 2010 and 2019 (both pre-AI; ACS 2010 carries 2010 Census occupation codes, layout check), not a retention
probability; it can exceed 1 where people enter at later ages, and is reported by major occupation
group. ΔJ<sub>o,y</sub> uses β<sub>2</sub> and its interval. The projection is shown as a band
(β's 90% and 95% intervals crossed with π's sampling uncertainty from the replicate weights) for
2032–2034, without a label and with the caveat that it ignores re-entry, mid-career entry from other
occupations and any change in π. The calibrated model that relaxes this is Paper 4b. Projected years are y + 9 for the post years
2023 and 2024 (2032, 2033); 2034 joins with ACS 2025.

## 12. Precision: margins, MDE and power

Margins are fixed above and do not change. MDEs (80% power, 5% two-sided) are computed in the dry
run from the real layout with simulated outcomes. **Numbers of record (dry run on the real layout,
2026-11-05; `ailabor.analysis.p4_realdry`, papers/p4_missing_juniors/analysis/dryrun/real_layout/
summary.json):** MDE = (z<sub>0.975</sub> + z<sub>0.80</sub>) × mean standard error at β = 0, with
the Monte Carlo sd version beside it; power = rejection rate at +Δ. The real layout: 51 states ×
258 bridged NAICS units × 32 quarters (QWI), 475 OCC2010 cells with their real exposure and the
real sample persons per occupation and band (the mean over the 12 years), 51 states × 19 sectors
(J2J); every outcome and every other cell size simulated as in the first dry run.

| | Δ | MDE (mean SE) | MDE (MC sd) | Power at Δ | Notes |
|---|---|---|---|---|---|
| H1 (secondary) | 0.045 | 0.046 (φ 1), 0.045 (φ 3): 1.00–1.03 Δ | 0.061, 0.055 (1.21–1.36 Δ) | 0.78, 0.785 (CR1) | CR1 is liberal on the real layout: size 0.11–0.12, 95% coverage 0.88–0.895 (fails 13.1); RI size 0.11 (φ 1, fails), 0.075 (φ 3); the restricted wild score bootstrap has size 0.06 and 0.05, power 0.795 (diagnostic, section 13) |
| H2 | 0.045 | 0.027 (0.61 Δ); Holm worst case 0.030 (0.66 Δ) | 0.029 | 0.97 | CR1 size 0.076, 95% coverage 0.924 at β = 0 and 0.898 at +Δ (the latter fails 13.2); RI size 0.048; wild score bootstrap size 0.054, power 0.978 |
| H3 | 0.03 | 0.012 (0.40 Δ); Holm worst case 0.013 (0.44 Δ) | 0.012 | 1.00 | passes 13.2 (coverage 0.934, 0.94; CR3 size 0.066; RI 0.058) |
| S1 (secondary) | 0.10 | ACS employment 0.23, ACS pay 0.10, QWI 0.20–0.22 (2.8 × MC sd of the group statistic) | | | matched test: size 0.030 (ACS employment), 0.060 (pay), 0.105 / 0.060 (QWI φ 1 / 3); inverted-interval coverage 0.968, 0.94, 0.885 / 0.94 (QWI φ 1 fails) |
| S2 (secondary) | 0.045 | 0.066 (1.48 Δ) | 0.074 | 0.41 | wild score bootstrap size 0.06; coverage 0.905, 0.915 |

The provisional numbers of the approved draft (from assumptions, not data) were: H1 about
0.04–0.06, H2 about 0.03 (Holm about 0.034), H3 about 0.015, S1 about 0.3–0.5, S2 about
0.10–0.15. **Decided by the author (2026-11-05, before the freeze):** the test of record of H1
and H2 is the restricted wild score bootstrap with inverted intervals (P4-a, section 7); S1 (QWI)
is descriptive (P4-b, section 6.4). **Precision under the test of record** (coverage check of
2026-11-07, section 13; MDE = (z<sub>0.975</sub> + z<sub>0.80</sub>) × the mean effective SE, the
95% inverted interval's width / (2 z<sub>0.975</sub>), at β = 0): **H1** MDE 0.047 (φ 1) and
0.046 (φ 3), 1.03–1.05 Δ; power at Δ 0.795 and 0.775; **H2** MDE 0.028 (0.62 Δ), power 0.978.
The inverted intervals are 3% (H2) and 5–6% (H1) wider than the CR1 intervals (median ratio).
These replace the CR1 MDE and power of H1 and H2 in the table above as the numbers of record; the
CR1 numbers stay in the table for comparison. Margins unchanged.

**Stated in advance.** H2 and H3, the confirmatory family, can reach their margins on these assumptions; H1 is at its margin
and may be inconclusive under a true effect of size Δ, because industry exposure averages over
occupations and has a smaller sd. S1 and S2 almost certainly cannot reach theirs. H1 is secondary (Q2), so its dry-run MDE is
reported here before the freeze as it comes out and changes nothing in the families; the margin
does not move.

## 13. Dry run, simulation checks and tests (before the freeze)

All on simulated outcomes; no outcome computed from real data. Pass criteria fixed now. A band
(coverage 93–97%, size 4–6%) counts as missed only if the estimated rate lies more than 2 Monte
Carlo standard errors (at the nominal rate) outside it, as for Paper 6; no extra replications (author decision 2026-10-29, before the freeze).

1. **H1 PPML.** Hires simulated (negative binomial, overdispersion φ ∈ {1, 3}, φ the variance-to-mean ratio (author decision 2026-10-29, before the freeze)) on the real state ×
   industry cells with simulated cell sizes (lognormal; real hires levels are outcomes and are not
   read), the real pattern of suppressed cells from the status-flag counts, and β<sub>1</sub> ∈ {0, ±Δ, ±2Δ}; 200 replications. Pass: bias within
   simulation error; 95% coverage 93–97%; randomisation-test size 4–6% at β = 0. MDE and power at Δ
   recorded.
2. **H2 and H3.** Persons simulated on the real OCC2010 × year layout and real sample counts per
   cell (from the layout check), with occupation and year shocks and known β<sub>2</sub>,
   β<sub>3</sub> ∈ {0, ±Δ, ±2Δ}; 500 replications; same pass criteria; SDR replicate SEs computed
   on simulated replicate weights and compared with cluster SEs.
3. **Event study and Rambachan–Roth.** A planted linear pre-trend; the gate fires as specified, and
   the M̄ intervals cover the truth at the stated rates.
4. **Generated regressor (rate sensitivity).** The two-step bootstrap reproduces the simulated
   sampling distribution (coverage 93–97%).
5. **S1 randomisation and S2 wild bootstrap.** Size 4–6% under no effect; power curves recorded.
6. **Magnitudes and M1.** The formulas of section 11 reproduce hand-computed values on a toy panel
   exactly.
7. **Shape check.** The full pipeline once on synthetic values with the real files' shapes, codes
   and missingness.

**Dry-run re-checks (author decisions 2026-11-01, before the freeze).** After the full dry run
(papers/p4_missing_juniors/analysis/dryrun/RESULTS.md), on the same simulated draws, with the
criteria above and the rules of design.md section 8 fixed before any re-check: (1) the
Rambachan–Roth gap variants of section 8 and the choice rule; (2) the size of the bootstrap-
calibrated H1 pre-test (4–6%, 2-MCSE rule); (3) check 4 again after investigating the pairs
bootstrap and step 1 (fallback: robustness 9 descriptive); (4) the size of the S1 test with the
size-matched pool (4–6%, 2-MCSE rule; fallback: S1 descriptive); (5) H1's randomisation test
accepted and disclosed, no re-check. **Results (2026-11-02; papers/p4_missing_juniors/analysis/
dryrun/RESULTS.md, last section):** (1) both variants kept coverage (100% in all six cells, no
grid-edge hit); (b) was tighter in five of six cells and is used; the M̄ = 1 bound is finite but
wide (about 10Δ H2, 6Δ H3, 117Δ H1 without a pre-trend). (2) The bootstrap-calibrated H1 pre-test
rejects in 5.0% without a pre-trend (MCSE 1.5) and 99.0% with the planted trend: pass. (3) The
pairs bootstrap reproduces the spread but not the bias, which comes from step 1's noisy ρ̂
(reliability 0.67); the bootstrap bias correction and a calibration with clustered step-1 SEs
failed screening; a calibration with a split-half reliability passed screening (0.915, 0.955)
and failed the confirmation on the check's draws (0.945, 0.890): fallback, robustness 9
descriptive. (4) With the size-matched pool S1's size is 0.064 (ACS, MCSE 1.1) and 0.075 (QWI,
both φ; MCSE 1.9): pass under the 2-MCSE rule, outside the band as written; the first pool's QWI
sizes (0.140, 0.110) had not been tabulated. ACS pay, reported: 0.068.
**Second round (author decisions 2026-11-02; design.md section 9, criteria committed before the
re-checks):** robustness 9's descriptive comparison shows both step-1 versions; H1's bound on
annual averages covers 100% in both cells (median M̄ = 1 width 26Δ, quarterly 117Δ): pass; the
bootstrap-calibrated pre-tests have size 0.042 (H2, MCSE 0.9) and 0.072 (H3, MCSE 1.2): pass
(H3 outside the band as written), rejection 1.000 under the planted trend; S1's inverted
randomisation interval covers 0.932–0.964 (ACS employment, all five cells), 0.920 and 0.925 (QWI,
MCSE 1.9; outside the band as written) and 0.932 (ACS pay): pass. No fallback triggered.

**Dry run on the real layout (2026-11-05, before the freeze; simulated outcomes only).** Checks 1,
2 and 5 re-run on the real cells (section 12 has the layout and the numbers): H1 200 replications
per cell (β ∈ {0, +Δ}, φ ∈ {1, 3}), H2 and H3 500, S2 200, the first run's simulation parameters
unchanged. **Passes:** bias in every cell; H3 everything; H2's randomisation size (0.048); S2's
wild size (0.06) and coverage; S1's matched test for ACS employment and pay, and for QWI at φ = 3.
**Fails:** H1's CR1 coverage (0.88–0.895) and size (0.11–0.12), and its randomisation size at
φ = 1 (0.11); H2's CR1 coverage at +Δ (0.898; 0.924 at β = 0, size 0.076); S1 (QWI) at φ = 1 (size
0.105, coverage 0.885). **Diagnostic for the author** (criterion fixed before it was run, size
4–6% under the 2-MCSE rule; same simulated outcomes): the restricted wild score bootstrap of
section 7 (Kline–Santos, Webb, 999 draws, clusters = units) has size 0.06 and 0.05 (H1, φ 1 and 3)
and 0.054 (H2), power 0.795 (H1) and 0.978 (H2). The author then made it the test of record for H1
and H2 (P4-a) and S1 (QWI) descriptive (P4-b), 2026-11-05. **Coverage check of the inverted
intervals (2026-11-07, before the freeze; design.md section 10, criteria committed before the
run; the same simulated outcomes, every identity check held):** 95% coverage H1 0.940 and 0.930
(φ 1; β = 0, +Δ), 0.950 and 0.950 (φ 3), R = 200 (MCSE about 1.6–1.8 points); H2 0.946 and 0.926,
R = 500 (MCSE 1.0–1.2): **pass** in all six cells under the 2-MCSE rule (H2 at +Δ is outside the
band as written). Size at β = 0 0.060, 0.050 (H1), 0.054 (H2): pass. 90% coverage (reported, no
criterion was set): H1 0.905, 0.875, 0.865, 0.905; H2 0.884, 0.868, below 0.90 in four of six
cells. No open endpoint; the interval excluded 0 exactly when p < 0.05 in every replication; the
shape check of the inverted set found 2 disagreeing points of 41,000 on the H2 grids and none of
840 on the H1 grids, both within 10<sup>−6</sup> of an endpoint (the root tolerance). Not re-run on the real layout: check 3
(event study, Rambachan–Roth, the bootstrap-calibrated pre-tests), check 4 (rate step, descriptive
since 2026-11-02) and the section 15 looks; their designs are unchanged and their simulated-layout
results stand (cost on the real layout: about 200 s per H1 replication for the Rambachan–Roth part,
docs/decisions.md 2026-11-05). **Shape check (check 7), 2026-11-05:** `p4_analysis.shape_check`
ran every stage of `run_all` once on the real files with every outcome column redrawn (QWI and J2J
values, ACS ESR, WAGP, WKHP, WKW/WKWN, CPS EMPSTAT), B = 19, 3 rate resamples, 2 SDR replicates:
no code-path error; 842,112 H1 cells (51 states, 258 units), 6,650 H2 cells; 20 minutes on one
core including the build. Projected real run with B = 999, 199 rate resamples and 80 replicates:
about 3 hours on one core, dominated by the 80 H3 replicate refits.

**Tests to build** (CLAUDE.md): tests/estimators/test_p4_ppml_ddd.py (known β<sub>1</sub>,
β<sub>2</sub> with three-way fixed effects), test_p4_wage_gap.py (β<sub>3</sub> with CR3),
test_p4_randinf.py (size and inversion), test_p4_generated_rate.py (two-step bootstrap);
tests/unit/test_p4_qwi_cells.py (age bands, flags, NAICS bridge), test_p4_acs_sample.py (ESR, WKW
vs WKWN, ADJINC, OCC2010 mapping), test_p4_industry_exposure.py (staffing-share aggregation).
Cross-checks: tests/crosscheck/test_p4_fixest.py (pyfixest `fepois` with three-way FE against R
`fixest::fepois`; `feols` CRV3 against clubSandwich). **No code is written in this PR.**

**Run time (estimate before running, as the program requires).** QWI state × NAICS 4-digit ×
{22–24, 35–54} × 44 quarters is about 51 × 300 × 2 × 44 ≈ 1.3 million cells before suppression; one
PPML fit with three high-dimensional effects is about 10–60 s on one core [dry run measures it]. The
dry run's H1 block (200 replications × 5 effect sizes × 2 φ, plus 999 permutations once) is about
3,000 fits, so 8–50 core-hours, or 1–4 hours on 12 cores; H2 and H3 on about 15,000 cells and about
1.5 million simulated persons a year are minutes per fit, about 2–5 core-hours in all; the rest is
minor. **Total: roughly 10–55 core-hours, about 1–5 hours on the 12 cores, measured first on 10
replications and scheduled only when the cores are free.** If one fit takes over 60 s, H1's
replications drop to 100 (logged), never the effect grid.

## 14. Figures (presentation only; docs/figure_style.md)

Python writes tidy files; R draws with `R/figures/theme_ailabor.R`; light and dark PNGs and PDFs.

1. **Junior hires event study (H1):** quarterly β by year-quarter with nested 50/90/95% bands, the
   excluded 2020–22 gap marked, NBER recessions shaded, the ChatGPT date as a rule.
2. **Junior employment and pay event studies (H2, H3):** yearly, same style.
3. **Level effects by exposure quintile:** junior and senior series separately (S6), so the reader
   sees which moved.
4. **All estimates** (coefficient plot): H2–H3 in a panel headed confirmatory; H1 (labelled
   "replication of Tucker 2026"), S1 and S2 in a panel headed secondary, with the no-power statement
   for S1–S2 in the caption; estimate, nested 90/95% intervals,
   ±Δ shaded with `ail_margin()`, label as a text column.
5. **Robustness and exposure measures:** H1–H3 under each check of section 9 and each measure of
   section 5 (a dot-interval ladder).
6. **Software group (S1):** the software estimate against the placebo distribution (quantile
   dotplot).
7. **Who loses (section 11, S5):** missing jobs and pay by group with intervals.
8. **Pipeline projection (M1):** next-stage supply 2032–2034 by major occupation group, as bands.

## 15. Revisit plan (RP; R1 Bonferroni over planned looks)

Each update tests the new data alone with the frozen rules (R1); the pooled estimate is
descriptive; a conclusion changes only if both agree.

| Hypothesis | Trigger (inferred dates) | What is new | Planned looks L | α per look |
|---|---|---|---|---|
| H1, S2 | QWI and J2J release with data through 2026Q4 (about December 2027), then through 2027Q4 (about December 2028) | The four quarters after the frozen window's end (and any quarter of 2025 not in it) against the frozen pre window | 2 | 0.025 (BH over H1, S1, S2 inside) |
| H2, H3, S1 | ACS 1-year PUMS 2026 (about late 2027), then 2027 (about late 2028); 2025 joins the first look if it is released after the freeze | New post years against the frozen pre window | 2 | 0.025 (Holm over H2, H3 inside; S1 in the BH family) |
| The plan's later prediction (senior shortages and premia in occupations that lost juniors) | ACS 1-year 2033–2035, when the 2023–2025 juniors are 31–37 | Senior employment and pay by occupation against β<sub>2</sub> as measured now | Fixed in a short preregistration before the 2033 data arrive (RP rule 6) | — |
| S3 | CPS monthly | Months | descriptive, no label | — |

QWI is released quarterly; the looks are annual on purpose, so each look adds four quarters. Other
releases are not looks. **Expected tightening**, as formulas now and numbers at the dry run: a look
on four new quarters alone has a larger SE than the frozen estimate (by about √(n<sub>post</sub> /
4) for H1), so it can confirm a large effect but not firm up a small one. QWI is released quarterly
(section 3.1); docs/revisit_policy.md §3 now says so (corrected 2026-10-28 with Q17).

## 16. Prior art and where we expect to agree or differ

All references below were checked on 2026-10-28 against a primary or registry page (NBER, Census,
Federal Reserve Bank, publisher DOI, arXiv, the authors' PDF) unless marked. Where a working paper
has several versions, the version read is named. SSRN, cepr.org and the Atlanta Fed paper page were
blocked to the automated check; items reached only through them are marked.

**What we take.**
- *Mechanism.* Garicano and Rayo, "Training in the Age of AI", CEPR DP 20634 (2025, revised 2026;
  the subtitle reads "A Theory of Career Viability" on Harvard event pages and "A Theory of
  Apprenticeship Viability" in the CEPR listing as seen in search results; CEPR page blocked, to be
  checked before citing): juniors pay for training with routine work that AI devalues. Afrouzi,
  Blanco, Drenik and Hurst (2026), "Automation, Learning, and Career Dynamics", FRB Atlanta WP
  2026-6 (doi 10.29338/wp2026-06; also NBER w35157): learning-by-doing and a human-capital trap.
  Autor et al. (2026), "Does AI Assistance Enhance or Erode Expertise? Evidence from a Three-Month
  Field Experiment in Patent Drafting", NBER w35720 (revised October 2026): seniors +0.45 SD
  unassisted, juniors no average gain. These motivate H3 and Paper 4b; none is tested here.
- *Scarring analogs.* Kahn (2010), *Labour Economics* 17(2): 303–316; Oreopoulos, von Wachter and
  Heisz (2012), *AEJ: Applied* 4(1): 1–29 (doi 10.1257/app.4.1.1); Schwandt and von Wachter (2019),
  *JOLE* 37(S1): S161–S198 (doi 10.1086/701046). Used for the lifetime illustration of section 11.
- *Exposure and methods.* As Paper 2 §16 (Eloundou et al. 2024, *Science*; Callaway, Goodman-Bacon
  and Sant'Anna, NBER w32117; Rambachan and Roth 2023, *REStud*).

**Closest work, and where we expect to agree or differ** (expectations written now; the comparison
table is filled after the run whatever it shows).

| Paper | What it does | Our expectation, and why |
|---|---|---|
| Tucker (2026), "You're (not) Hired: Artificial Intelligence and Early Career Hiring in the Quarterly Workforce Indicators", Census CES WP 26-27 | Public QWI, NAICS 6-digit × state, ages 22–24 against older bands; Eloundou GPT-4 beta mapped to industries through ACS staffing; quintile event studies, triple difference, local projections on monetary shocks | Same source and age band as H1. If our window and fixed design reproduce a fall, H1 *agrees*; a smaller or null H1 would *differ*, and the robustness ladder (rates, teleworkability, window) shows where. Differences of design: human-rated continuous exposure, NAICS 4-digit, OEWS staffing, HirN, 2020–22 excluded |
| Brynjolfsson, Chandar and Chen, "Canaries in the Coal Mine? Six Facts about the Recent Employment Effects of Artificial Intelligence" (Stanford DEL; August 2026 version read) | ADP payroll, ages 22–25, Eloundou GPT-4 quintiles; firm-adjusted 13%, 16% in earlier vintages; descriptive shortfall 19% (June 2026); through hiring | Our Δ comes from their 13%. They report smaller gaps in CPS and ACS than in ADP, so H2 may *agree in sign* with a smaller size; *differ* if H2 is inside ±Δ. Their per-quintile pattern is comparable to our bins |
| Hosseini Maasoum and Lichtinger, "Generative AI as Seniority-Biased Technological Change: Evidence from U.S. Résumé and Job Posting Data", SSRN 5425555 (May 2026 version, read from the authors' PDF; SSRN page blocked) | Revelio résumés; junior employment at GenAI-integrator firms −9% after six quarters; senior unchanged; promotions slightly up | Firm adoption, not exposure; *not directly comparable*. Their seniority-biased reading predicts H3 < 0; H3 ≥ 0 would differ. We cannot observe promotions (Q15) |
| Humlum and Vestergaard, "Still Waters, Rapid Currents: Early Labor Market Transformation under Generative AI", NBER w33777 (revised March 2026) | Denmark: early-career share in exposed occupations down; adopters explain at most a small part | Agree if H2 < 0 while S4 shows no concentration where adoption is likely to be high; their design separates adopters, ours cannot |
| Atkinson and Yamco (2026), "Young workers' employment drops in occupations with high AI exposure", Dallas Fed | CPS, ages 20–24; exposed young share 16.4% to 15.5%; job-finding of entrants down | S3 is the closest; *agree* if S3's entry flows fall. Different band (20–24) |
| Massenkoff and McCrory (2026), "Labor market impacts of AI: A new measure and early evidence", Anthropic | CPS, ages 22–25, job-finding into exposed occupations about −14% | S3 replicates their flow with Eloundou exposure. Anthropic's own exposure measure is not used here (post-2022 usage, and a provider's measure) |
| Fairlie and Wu (2026), "The Early Impacts of AI on Employment among Recent College Graduates", NBER w35796 | CPS, recent BA graduates 22–25; no relative rise in unemployment | A different outcome: H2 can be negative while unemployment is flat if juniors work elsewhere or stay in school; section 11 shows the overall employment rate beside H2 |
| Kharazian, Simon and Stevens (2026), "A New Look at AI's Impact on Jobs: Firm-Level AI Spending and Workforce Adjustment", Ramp Economics Lab | Entry-level headcount +12% at high-intensity AI spenders | Firm scale effects of adopters; *not comparable*; H1 > 0 would agree in direction |
| Chandar and Klein Teeselink (2026), "How Does AI Change Labor Demand? Evidence from 41 Countries", Stanford DEL | Junior share falls because senior employment grows | S6 shows levels for exactly this reason; agree if the relative fall is mainly senior growth |
| Lambert and Schindler (2026), "The Broken Ladder: AI, Remote Work, and Early-Career Hiring", Warwick TWERP 1615 | Junior share of hires; AI effect attenuates sharply with teleworkability | Robustness 10; *agree* if our H1 and H2 shrink toward 0 with the co-treatment |
| Iscenko and Curto Millet (2026), "Looking for the Ladder: Is AI Impacting Entry-Level Jobs?", EIG; Audoly, Guerin and Topa (2026), NY Fed Liberty Street Economics; Frank et al. (2026), "AI-exposed jobs deteriorated before ChatGPT", arXiv 2601.02554 | Exposed postings and unemployment risk turned before ChatGPT; junior and senior postings parallel | The pre-trend gate and the 2022 quarters in the event study speak to this; agreement would show as pre-period divergence |
| Gimbel, Kinder, Kendall and Lee (2025), Yale Budget Lab, and the Budget Lab's AI labor-market tracker (updated September 2026) | CPS: no clear disruption in occupational mix | Not age-specific; agree if H2 is small |
| Wu (2026), "Generative AI and Early-Career Hiring: Counts, Entry Rates, and the Employment Base", Research Square rs-11342200 (posted 19 Oct 2026; Crossref record) (author decision 2026-10-28, prior-art audit) | Public QWI; 22–34 against 35–54 per sd of industry exposure: −0.0081 (all hires), −0.0165 (stable hires); most of the stable-hire gradient in a pre-trending employment base | H1 replicates Tucker and Wu. *Agree* with Wu if H1 is of the order of −0.01 to −0.02 (inside ±Δ); *differ* if below −Δ; robustness 17–18 show whether a gap is in the hire rate or the base. Different band (22–34) |
| Lodefalk, Löthman, Koch and Engberg (2026), "Same Storm, Different Boats: Generative AI and the Age Gradient in Hiring", Ratio WP 388 (16 Mar 2026) (author decision 2026-10-28, prior-art audit) | Sweden, registers and 4.6 million ads: postings track the Riksbank's first hike; within employers 22–25 in high-exposure occupations −5.5% by early 2025, over-50s +1.3% | H2 *agrees in sign* if negative; their top-quartile-vs-rest 5.5% is below our Δ scale. The exploratory US timing test follows their design |
| Facius and Iacono (2026), CESifo WP 12752; Hernæs and Kostøl (2026), IZA DP 18767 (author decision 2026-10-28, prior-art audit) | Norway: no robust junior displacement in exposed occupations; backdated treatment dates give larger estimates (Facius–Iacono); an imprecise zero for the top quintile (Hernæs–Kostøl) | H2 *agrees* if inside ±Δ. Their backdating result is why the placebo date of section 8 is shown beside H2 |
| Palladino, Bergeaud, Bertheau, Bunel and Degos (2026), Banque de France Bloc-notes Éco post 463 (8 Oct 2026) (author decision 2026-10-28, prior-art audit) | France: permanent hires of 21–29 in the top exposure quintile about 28% below November 2022 by March 2026 against 8% in the bottom; gap fades with age | H1 *agrees in sign* if negative; not comparable in level (band 21–29, own exposure index) |
| Bhatta (2026), "Is There a Junior Penalty? …", SSRN 7469778; Pérez Padauy (2026), "The Wisdom Premium", SSRN 6862318 (author decision 2026-10-28, prior-art audit) | US software: postings −54% (58% of the fall before ChatGPT), no shift in developers' CPS age composition; Spain: over-50 share of hires in exposed occupations +5.05 pp by 2025 | S1 *agrees* with Bhatta if inside ±0.10; S6 *agrees* with Pérez Padauy if senior hires rise where exposure is high |
| Rodgers and Kassens (2026), St. Louis Fed *On the Economy* (22 June 2026); Mask (2026), SSRN 7075479; Azar, Gine and Sanz-Espín (2026), SSRN 7364838; Downing (2026), SSRN 6959363 (author decision 2026-10-28, prior-art audit) | Business-cycle reading of young adults' slowdown (new-entrant graduates' employment rate −3.2 pp since April 2023); telework, not AI, predicts lower entry pay in the CPS; slower wage growth in exposed occupations (−0.086, full vs zero exposure); junior accountants cut where data integration was high | Context for section 6.5 (rate shock, telework co-treatment: *agree* with Mask if robustness 10 shrinks H2/H3 toward 0) and for H3 |

*Agree*: their estimate (or sign, where their measure differs) lies inside our 90% interval;
*differ*: outside; *not comparable*: measure, unit or period differs, with the reason.

**Now verified** (author decision 2026-10-28, prior-art audit): Eckhardt and Goldschlag, "AI and Jobs: The Final Word (Until the
Next One)", EIG, 10 Aug 2025 (CPS unemployment +0.30 pp in the most exposed AIOE quintile against
+0.94 pp in the least, 2022 to early 2025; unemployment of young workers rose regardless of
exposure), context only; the Banque de France note is Palladino et al. (2026), in the table above.

**Not verified, not cited:** Johnston and Makridis (SSRN 5375017; its Crossref title is "The Labor
Market Effects of Generative AI: A Difference-in-Differences Analysis of AI Exposure"; abstract not
seen); Klein Teeselink (UK) findings, seen only in another paper's table.

**Now verified (author decision 2026-10-28, follow-up search;
docs/research_notes/prior_art_followup_search.md §§2, 9):** Hyman, von Wachter, Herrera, Moghadam,
Morris, Motghare & Segal, "Tracking AI-Related Job Loss Using Unemployment Insurance Claims Data in
California", California Policy Lab, June 2026 (report and technical appendix read; the appendix
states its DiD is fully saturated with no standard errors, so it is descriptive; the separate
re-employment study is still "Results Forthcoming"); Crane & Soto, "AI and Coder Employment:
Compiling the Evidence", FEDS 2026-018, 20 Mar 2026, doi 10.17016/feds.2026.018 (coder employment
trend −3.222 (0.635) annualised log points against an industry counterfactual); Kim & Koning,
"AI-Native Firms", SSRN 6905079 (2026; Crossref abstract: AI-native startups 25% smaller, entry-level
and manager shares each about 15% lower); Kauhanen & Rouvinen, "AI Has Not Impacted the Youth Labor
Market in Finland", ETLA Working Papers 135, 27 Jan 2026 ("no systematic displacement effects";
coefficients in figures only). Verified, not yet cited in this design. The 9% initial loss in Oreopoulos et al. and the Kahn
magnitudes are in the articles' bodies and were not re-read. The "nearly 20% for young software
developers" of Canaries is not used.

## 17. Reporting

- Every estimate listed here goes to papers/p4_missing_juniors/analysis/findings.yaml, whatever its
  sign or label, with estimate, SEs, 90% and 95% intervals, raw and adjusted p, Δ, MDE, N and
  clusters.
- Results lead with sizes in jobs, hires and pay (section 11); the label is a column.
- One interpretation section, written after all results are in, covers every result with its label
  beside it (ES rule 8.4).
- Findings that juniors lost ground, gained it or neither get equal prominence.
- Exploratory analyses in their own section, never relabelled.
- A METHODS.md mapped to code and tests, as for every paper.
- **Hand-offs:** β<sub>2</sub>, β<sub>3</sub> and M1 to Paper 7 (the atlas's pipeline-risk
  dimension and the senior-supply scenario path) and to Paper 4b.

## 18. Out of scope for this document

The calibrated OLG model and policy counterfactuals (Paper 4b) [Q1]; promotion rates (no free
source) [Q15]; firm-level adoption; causal effects on displaced workers (Paper 3); new titles and
tasks (Paper 2); learning under AI (taken from the experiments, not estimated).

**Program token rule (docs/decisions.md 2026-11-05, PR #142): not engaged.** Paper 4 uses neither
Paper 1's per-task cost levels nor its rates, and not the AEI human-with-AI time; its treatment is
occupation exposure (section 5). No token-source dimension, unit statement or limitation sentence
is needed.

## Appendix A. Author items (Q1–Q17), all decided 2026-10-28

| # | Item | Decision | Proposal in the draft | Alternatives | Why it matters |
|---|---|---|---|---|---|
| Q1 | Scope | **Decided 2026-10-28: as proposed.** | Empirical baseline (H1–H3, S1–S6, M1) here; calibrated OLG model and policy counterfactuals in a later Paper 4b preregistration | (a) Model in this document now; (b) drop the model and keep the paper empirical | The model needs promotion and learning parameters with no public source; fixing it now would be premature |
| Q2 | H1 after Tucker (2026) | **Decided 2026-10-28: alternative (a), not the proposal.** H1 is a secondary, disclosed replication of Tucker (2026), reported in full outside the confirmatory family, in the secondary family with S1 and S2 (BH at 10%); §0.2 discloses that Tucker's results were read while drafting | Keep H1 confirmatory, labelled a preregistered replication of a published QWI result, disclosed in §0.2 | (a) Make H1 secondary and confirm on H2–H3 only; (b) drop H1 | Tucker's results on the same source are known for most of H1's window, so H1 cannot be blind |
| Q3 | Confirmatory family | **Decided 2026-10-28: not the proposal.** Confirmatory family H2 and H3, Holm over two; the 1.5Δ rule for H1 dropped (H1 is secondary, its MDE reported as it comes out) | H1, H2, H3 with Holm over three; H1 reconsidered if its dry-run MDE exceeds 1.5Δ | (a) H3 secondary (family H1–H2); (b) H2 alone confirmatory | H1 is at its margin on rough numbers; H3 is the paper's own angle |
| Q4 | Margins Δ | **Decided 2026-10-28: as proposed.** | H1, H2 0.045 log per sd (Canaries 13% ÷ 2.8); H3 0.03; S1 0.10; S2 0.045 | H1, H2 0.03 (Hosseini Maasoum–Lichtinger 8% ÷ 2.8) or 0.07 (Canaries 19% ÷ 2.8); H3 0.02 (Humlum–Vestergaard bound) or 0.05 | Sets "no difference of practical size" and the economic yardstick |
| Q5 | Age bands | **Decided 2026-10-28: as proposed.** | Juniors 22–24 (QWI), 22–25 (ACS, CPS); seniors 35–54; 22–29 always reported to match Papers 2 and 7 | (a) 22–29 primary in the ACS; (b) seniors 25–54 or 35–44 | Program papers use 22–29; the literature uses 22–25 |
| Q6 | Industry exposure bridge | **Decided 2026-10-28: as proposed** (OEWS May 2019 primary; ACS 2019 bridge as robustness 11) | OEWS May 2019 national 4-digit staffing shares | (a) ACS 2019 OCC × NAICS (as Tucker); (b) ACS 2015–2019 pooled | Shares fix which industries count as exposed |
| Q7 | QWI cell and outcome | **Decided 2026-10-28: as proposed.** | State × NAICS 4-digit × quarter; HirN primary, HirA robustness | (a) NAICS 6-digit (new 2026, more suppression); (b) national sums only; (c) HirA primary | Cell size, suppression and recall swings |
| Q8 | Windows | **Decided 2026-10-28: as proposed.** | Pre 2015–2019; post 2023 to the pinned release; 2020–2022 excluded; ACS 2025 in only if released before the freeze | (a) Include 2022Q1–Q3 in pre; (b) post from 2023Q3 | ChatGPT, COVID and rate shocks fall in 2020–22 |
| Q9 | Rate sensitivity | **Decided 2026-10-28: as proposed.** | Robustness, in the main table | (a) Primary control; (b) omit | Young hiring is rate-sensitive; Tucker attributes up to a quarter to monetary shocks |
| Q10 | Remote-work co-treatment | **Decided 2026-10-28: as proposed.** | Robustness with Dingel–Neiman (GPL-3.0), in the main table | (a) Primary control; (b) omit | Lambert–Schindler find the AI effect attenuates with it |
| Q11 | CPS monthly (S3) | **Decided 2026-10-28: as proposed.** | IPUMS CPS with the existing key | (a) Census public-use basic monthly files (no login, more cleaning); (b) omit S3 | Timing and entry flows; comparability with Atkinson–Yamco and Massenkoff–McCrory |
| Q12 | J2J ladder (S2) | **Decided 2026-10-28: as proposed.** | Secondary, sector level, with the no-power statement | (a) Use the J2J subsector research release; (b) omit | Only sector detail is in the regular J2J release |
| Q13 | Pipeline projection M1 | **Decided 2026-10-28: as proposed.** | Accounting projection here, bands, no label | (a) Move to Paper 4b; (b) omit | Gives Paper 7 a senior-supply path before 4b |
| Q14 | Exposure measure | **Decided 2026-10-28: as proposed.** | Eloundou human beta primary (program rule); GPT-4 beta alongside | GPT-4 beta primary for comparability with Canaries and Tucker | Program consistency against comparability |
| Q15 | Promotions and résumé data | **Decided 2026-10-28: as proposed.** | Not used; no free source | Licensed Revelio or Lightcast via WRDS or a coauthor, as a later extension | The plan names résumé promotion rates |
| Q16 | ACS 2024 population controls | **Decided 2026-10-28: as proposed.** | Rely on occupation × year effects; robustness without 2024 | Drop 2024 from the primary window | The 2024 controls rose by about 5 million people |
| Q17 | Planned looks; revisit_policy wording | **Decided 2026-10-28: as proposed.** docs/revisit_policy.md §3 corrected | L = 2 for H1 and S2 (QWI through 2026Q4, 2027Q4) and for H2, H3 and S1 (ACS 2026, 2027), α 0.025; correct RP §3's "annual refresh" to "quarterly; annual looks" | (a) L = 3 (to 2028 data); (b) L = 1 | Fixes the Bonferroni α now |
