# Decisions log (this paper's entries)

Entries from the project decisions log whose heading names this paper, in date order. They record each author decision before the analysis it governs. The wording is unchanged except that paths are renamed and that private folders, machine names, branch names, pull-request numbers and titles of unpublished studies are replaced by neutral descriptions. No decision, result, date or file hash differs.

## 2026-10-28: The paper's preregistration drafted; open items Q1–Q17 pending (decided the same day, next entry)

- **Drafted** preregistration/missing_juniors.md (Claude, for the author's review; draft, not
  approved, not frozen). Nothing is decided by this entry.
  - Confirmatory (proposed, Q3; Holm over three): H1 hires of 22–24-year-olds relative to 35–54 per
    sd of industry exposure (QWI, state × NAICS 4-digit, PPML triple difference); H2 employment of
    22–25 relative to 35–54 per sd of occupation exposure (ACS PUMS, OCC2010); H3 the junior–senior
    earnings gap within occupations (ACS). Margins Δ 0.045 log per sd (H1, H2; Canaries' 13% ÷ 2.8)
    and 0.03 (H3; the new-work study's H4b benchmark). Secondary: S1 software group and S2 job-to-job ladder,
    both with the no-power statement; S3–S6. M1, an accounting projection of next-stage supply, is
    descriptive. The calibrated OLG model is proposed for a later senior-supply study (Q1).
  - Definitions reused unchanged from the new-work study: exposure (Eloundou human beta, commit 0471612,
    standardised with OEWS May 2021), software groups, treatment date, deflator, NAICS bridge rule.
- **Prior art found that the notes lacked:** Tucker (2026), Census CES WP 26-27, uses public QWI,
  ages 22–24 and Eloundou exposure through ACS staffing and finds a persistent fall in early-career
  hiring in exposed industries. Its results were read while drafting, so H1 cannot be blind; the
  draft proposes keeping H1 confirmatory as a disclosed replication (Q2). Also not in the notes:
  Massenkoff–McCrory (Anthropic, March 2026), Lambert–Schindler (Warwick TWERP 1615), Frank et al.
  (arXiv 2601.02554), Audoly–Guerin–Topa (NY Fed, May 2026).
- **For the author (citation findings, not edited in the notes in this PR):** the Canaries August
  2026 version says its 13% (July 2025 data) and 16% (September 2025 data) were firm-adjusted
  regression estimates and its 19% (June 2026) is a descriptive shortfall (15% on that basis in July
  2025); the notes present the three as one series. senior_pipeline.md attributes "nearly 20% for
  young software developers" to the November 2025 version and the 2026-10-28 entry above to August
  2025; neither was verified. The Dallas Fed note uses ages 20–24. Humlum–Vestergaard bound the
  adopters' share of the decline at about 0.14 pp of about 0.6 pp ("at most a small fraction", not
  "none"). Garicano–Rayo's DP 20634 subtitle appears as both "Career Viability" and "Apprenticeship
  Viability"; the CEPR page was blocked. Afrouzi et al. is also NBER w35157. Autor et al. w35720 was
  revised in October 2026; the "−0.03 SD for juniors" is not in the abstract ("no average gain").
- **For the author (inconsistencies):** the project's revisit policy (§3) says "QWI annual refresh about
  each December"; QWI is released quarterly (R2026Q1–Q3 in March, July and September 2026). The
  draft keeps annual looks by choice and proposes correcting the wording (Q17). Program papers use
  different junior bands (the new-work study's S7 and the flagship-model study's M1 22–29; the literature 22–25; QWI 22–24); the
  draft reports 22–29 for every ACS estimate (Q5). The ACS 2025 1-year PUMS release date is "TBD"
  after a disclosure-avoidance order (Census schedule page, updated 2026-10-13).
- **Seen while drafting** (listed in the draft's section 0.2): published young-worker results read
  to verify citations; file structure and row counts (no values) of the displaced-worker study's interim crosswalk and
  exposure files; QWI, J2J, ACS, IPUMS and OEWS documentation pages. No data were
  downloaded or opened. Computing was single-core reads of structure only, because another job
  held the 12 cores.
- Permissions record: the paper added to the Webb, AIOE, Autor–Dorn, IPUMS and ACS rows; attribution
  rows for LEHD QWI/J2J and Dingel–Neiman (GPL-3.0). Data-sources record: planned the paper's sources.

## 2026-10-28: The paper, author decisions Q1–Q17 (before the freeze); citation fixes

Decided by the author on preregistration/missing_juniors.md (the draft); applied in the text, whose
status is now "Approved text, not yet frozen". The freeze follows the layout check and the dry run.
- **Q2, not as proposed:** H1 (QWI junior hires) is a **secondary, disclosed replication of Tucker
  (2026)**, reported in full outside the confirmatory family. §0.2 discloses that Tucker's results
  were read while drafting, before any data were opened.
- **Q3, not as proposed:** the confirmatory family is **H2 and H3** (ACS), Holm over two. H1 joins S1
  and S2 in one secondary family, Benjamini–Hochberg at 10% (as the new-work study's H3/H4 and the open-weight study's H2).
  The rule "revisit H1 if its dry-run MDE exceeds 1.5Δ" is dropped: H1's MDE is reported as it
  comes out and changes nothing. Summary, decision rule, multiple testing, precision, figures and
  looks updated.
- **Q1, Q4, Q5, Q6 (OEWS May 2019 bridge primary, ACS 2019 bridge as robustness), Q7–Q17:** as
  proposed. **Q17:** the project's revisit policy (§3) corrected: QWI and J2J are released quarterly;
  the paper looks once a year (L = 2 for QWI, L = 2 for ACS).
- **Citation fixes in the research notes** (verified against primary pages or PDFs on 2026-10-28):
  Canaries' 13% (July 2025 data) and 16% (September 2025 data) are firm-adjusted regression
  estimates and its 19% (June 2026) a descriptive shortfall (senior_pipeline, empirical,
  landscape_gaps, sector_responsiveness, 00_original_literature_report); "nearly 20% for young
  software developers" attributed to the August 2025 version per the earlier 2026-10-28 correction
  and marked unverified, not to be cited (senior_pipeline, empirical); Dallas Fed ages 20–24
  (00_original_literature_report; empirical already right); Humlum–Vestergaard "at most a small
  fraction" (about 0.14 of 0.6 pp), early career 22–25 (landscape_gaps); Afrouzi et al. also NBER
  w35157 and Autor et al. w35720 revised October 2026, juniors "no average gain", −0.03 SD
  unverified (senior_pipeline). **Tucker (2026)** added to senior_pipeline, empirical and
  landscape_gaps.
- **Left logged, not fixed (unverifiable here):** the Garicano–Rayo DP 20634 subtitle ("Career" vs
  "Apprenticeship" Viability; CEPR page blocked); Hosseini Maasoum–Lichtinger's October 2025 figures
  (SSRN blocked); the Oreopoulos–von Wachter–Heisz 9% and Kahn magnitudes (article bodies not
  re-read).
- **Not edited: the project's plan** (an export of a canonical document, which takes precedence). Lines needing the same fixes in the canonical document, then a re-export: 133 and
  653 (Canaries 16%/19% presented as one series; 653 also "nearly 20%"); 956 ("−16% to −19%" mixes
  regression and descriptive figures); 140 (Dallas Fed: add ages 20–24); 641 and 955 (juniors
  "−0.03 SD": the abstract says "no average gain"); 627 and 1776 (Afrouzi et al.: add NBER w35157);
  139, 654, 956, 957 ("Hosseini & Lichtinger": first author Hosseini Maasoum); the section
  (939–965) does not cite Tucker (2026) and still names résumé promotion rates, which the paper does
  not use (Q15).

## 2026-10-29: The paper dry run, build and timing only (simulated data; nothing run in full)

Implements the code and tests that preregistration/missing_juniors.md
section 13 needs, on simulated data only; no data file was downloaded or opened and no
real outcome was used. Design note with scenarios, replications, seeds and numeric pass criteria:
`missing_juniors/analysis/dryrun/design.md` (committed before any dry-run replication).
The full Monte Carlo is not run; the author schedules it. Implementation choices the
preregistration leaves open, each listed in the design note for the author:

- **Simulated layout.** The layout check has not been done, so the QWI cells and suppression,
  ACS sample counts, J2J cells, exposure scores, staffing shares and the 2-year yield are
  simulated; checks 1-5 are to be re-run on the real layout after the layout check.
- **phi** in check 1 is read as the variance-to-mean ratio (gamma-Poisson; phi = 1 Poisson).
- **QWI event-study reference.** With cell x age x calendar-quarter effects one reference quarter
  (2019Q4) leaves three event dummies collinear; the code uses the four quarters of 2019. Needs the
  author's decision before the freeze.
- **Randomisation statistic.** The section 7 permutation test uses the one-step score estimate from
  one restricted fit (exact under the sharp null; 999 PPML refits per replication are infeasible).
- **S2 inference.** The PPML analogue of the wild cluster restricted bootstrap: the restricted wild
  score bootstrap (Kline-Santos 2012), Webb weights.
- **H3 CR3 scaling.** pyfixest's CRV3 convention, G/(G - 1)(N - 1)/(N - k - 1) times the
  leave-one-occupation-out sum (as the displaced-worker study); clubSandwich CR3 is singular with occupation-nested
  effects, so the R reference is fixest refitted once per occupation.
- **Rate sensitivity, step 1:** per industry, OLS of the national junior-senior log hires gap on
  the yield and calendar-quarter dummies, 2005Q1-2019Q4, no trend.
- **AKM standard errors** are not identified for H1 as specified (476 occupation shocks, about 300
  industries); options for the author in the design note.
- **Lifetime PV convention:** loss L (10 - t)/9 in years t = 1..10, discounted to year 1 at 3%.

- **Relative magnitudes across the 2020-2022 gap.** In a timing replication with a planted linear
  pre-trend (H2) the M̄ = 1 interval excluded the truth: HonestDiD treats the coefficients as
  consecutive, so the 2019-to-2023 step spans four years of trend. Check 3's criterion is kept;
  the author is asked whether the bound should account for the gap, before the run.

Timing measured on core 17 only (a fast core), single-threaded BLAS, with the idle-core and
memory checks in code: logs/dryrun_timing*.json and design.md section 6. Projection for the
full dry run: about 26 core-hours, about 4.8 h wall on 6 fast cores (the H1 Rambachan-Roth batch
split over cores); peak memory 11-17 GB per worker for the H3 parts and section 15 looks, under
3.5 GB for the rest, so at most two H3-type jobs at once.

## 2026-10-29: The paper dry run, author decisions on the dry run (before the freeze, before any dry-run replication)

Author decision 2026-10-29, before the freeze. Applied in the code,
missing_juniors/analysis/dryrun/design.md and preregistration/missing_juniors.md
(sections 6.1, 6.5, 7, 8, 11, 13, each marked "author decision 2026-10-29, before the freeze"):

1. **QWI event-study reference:** the four quarters of 2019 (approved). The pre-trend coefficients
   of H1 are 2015Q1–2018Q4.
2. **Rambachan–Roth across the 2020–2022 gap:** the excluded years enter the relative-magnitudes
   bound as unobserved periods (ACS 3, QWI 12; coefficient 0, variance 10⁴ times the largest
   estimated one, weight 0 in the target), so the bound scales with elapsed time (2019 to 2023 is
   4 steps). Simulated test `tests/estimators/test_rm_gap.py`: a planted linear trend through the
   gap is covered at M̄ = 1 (at least 90% of 30 draws), and is not without the gap (at most 50%).
3. **AKM SEs for H1:** the 22 major occupation groups are the shocks, on the linear form of H1
   (industry-level pre-to-post change in the log junior–senior gap of national hires on E), with
   the effective number of shocks (1/HHI) beside it (`akm_major_groups`, `h1_industry_change`;
   tested for coverage and against ShiftShareSE).
4. **Pass bands** stay as written, with no extra replications; a band counts as missed only if the
   estimate lies more than 2 Monte Carlo SE outside it (MCSE at the nominal rate), fixed before
   the run as for the law-and-AI study (`dryrun.in_band`; the strict reading is reported beside it).
5. **Implementation readings accepted:** φ is the variance-to-mean ratio; one-step score
   statistic for randomisation inference; restricted wild score bootstrap for S2; pyfixest's CRV3
   scaling for H3 with fixest leave-one-occupation-out refits as the R reference; no trend in rate
   step 1; lifetime loss L(10 − t)/9.

The working copy was brought up to date; every earlier log entry was kept and these entries appended. Tests re-run on core 17 behind the guard (all tests pass).
Re-timed: with the inserted periods the Rambachan–Roth step takes 203 s per H1 replication (was 83)
and 14.4 s per ACS replication (was 8), so the projection is about 43 core-hours, about 7.9 h wall on
6 cores with the H1 batch split over at least 6 cores. Observations, no setting changed: AKM with 22
group shocks covered about 0.91 in the simulated test (about 0.82 with 10 groups); the H1
relative-magnitudes intervals in the timing replication reached HonestDiD's default grid (±20 sd),
so the script now passes that grid explicitly and flags edge hits. The full dry run is not run.

## 2026-11-01: The paper full dry run (simulated data only)

Author go-ahead 2026-10-31. Run as built (design.md: parts, scenarios, seeds, replications,
criteria and decision 4's 2-MCSE band rule unchanged): 56 jobs on cores 0, 1, 16–19, at most one
H3-type job at a time, guard per job, tmux; 2026-10-31 19:34 to 11-01 04:54 (9.3 h wall, about
60 core-hours; projected 43 and 7.9 h). Cores 0 and 1 (Cortex-A725) ran 2.5–3× slower. The
diagnostic re-timing of a slow Rambachan–Roth chunk on fast cores found every replication at
207–233 s (outputs discarded). The H3 event-study Rambachan–Roth batches were re-split into 6
chunks on cores 5–9 and 15 once the flagship-model study had finished; the scheduler's single-chunk jobs were
stopped before writing output. Python from the main `.venv` with `PYTHONPATH` on the worktree;
R via `RENV_PATHS_LIBRARY=<repo>/renv/library`. Nothing real was read. Peak 12.2 GB
(H3 parts).

Results (missing_juniors/analysis/dryrun/RESULTS.md): H2, H3 pass; H1 bias and coverage
pass, **RI size FAILED** at φ 3 (0.005); **check 4 FAILED** (coverage 0.78–0.79, bias ≈ −⅓ Δ);
**S1 FAILED** (RI size 0.098; the group's CR interval covers 0.48–0.54); S2 passes (0.064). Check 3
passes as written (100%), but the intervals reach the HonestDiD grid edge in 97–100% of
replications, so the pass is vacuous. Under parallel trends the Wald pre-test rejects in 49% (H1),
14% (H2), 11% (H3). Rule 9 report added (`power9`, reporting only). For the author before the
freeze; the change stays marked as a draft.

## 2026-11-01: The paper dry run, author decisions on the five open items, re-check design

Author decisions 2026-11-01 before the freeze; simulated data only. Each
is written into preregistration/missing_juniors.md (sections 6.4, 6.5, 7, 8, 13) and its
re-check design and pass/fail rules into missing_juniors/analysis/dryrun/design.md
section 8, **committed before any re-check is run**:

1. **Rambachan–Roth gap:** (a) the inserted gap periods without variance inflation (coefficient 0,
   variance 0, free nuisance) against (b) one 2019→2023 step with M̄ scaled by the elapsed steps,
   on the stored check-3 draws. Rule fixed now: coverage kept (M̄ = 1 coverage ≥ 93% in each of
   the six cells, 2-MCSE rule), then the tighter bound (smaller median M̄ = 1 width in more cells;
   a tie broken by the geometric mean of width ratios); neither kept → back to the author.
   **Finding before the comparison** (synthetic probe, not the dry-run draws): HonestDiD's default
   grid (±20 sd of the target, centred on 0) is narrower than the relative-magnitudes identified
   set with the gap, so with a pre-trend every treatment reaches its edge; without one, (a) and (b)
   are bounded and the first run's inflated treatment is not. Fixed now for both variants and the
   real run: the default grid widened to span the identified set (design.md 8.1).
2. **QWI pre-test:** bootstrap-calibrated, as the law-and-AI study's decision B. The law-and-AI study has no code for it yet
   (its re-run waits for its layout check), so the PPML analogue is the paper's own restricted wild
   score bootstrap (accepted for S2 on 2026-10-29), extended to the joint null of the 16 pre
   coefficients. Criterion: size 4–6% with the 2-MCSE rule on the replayed h1es draws.
3. **Check 4:** investigation on an independent screening stream (seed 4591), candidates F1
   (bootstrap bias correction) and F2 (regression-calibrated step 1) in that order, the first to
   pass the original criterion confirmed once on the check's own draws (seed 4501); fallback fixed
   by the author: robustness 9 becomes descriptive.
4. **S1:** size-matched placebo pool (20 nearest units in log 2019 junior size per member);
   size 4–6% with the 2-MCSE rule on the replayed ACS S1 draws and both QWI null cells (the first
   run's QWI S1 sizes, never tabulated, are 0.14 and 0.11); fallback fixed by the author: S1 from
   a failing source becomes descriptive.
5. **H1 RI:** accepted and disclosed; CR stays the test of record, the RI's measured size (0.035,
   0.005) reported beside it.

Replays reuse the first run's random streams and check that they reproduce stored numbers; new
random numbers use streams with the suffix 20261101. Compute: cores 5–9, at most 5 processes.

## 2026-11-02: The paper dry run, results of the re-checks for the author's decisions

Run 2026-11-01 21:36 to 2026-11-02 05:52 on cores 5–9 only (at most 5 processes, guard per job,
tmux), about 41 core-hours, peak 9.2 GB a process; simulated data only, on the first run's draws
(replays verified to 8e-12). Rules as committed beforehand (design.md section 8; 86527a0, and
0b324f5 for F3). Details: missing_juniors/analysis/dryrun/RESULTS.md (last section) and
fix_summary.json.

1. **Rambachan–Roth:** both variants keep coverage (100% in all six cells; no grid-edge hit on the
   widened grid); (b) is tighter in 5 of 6 cells (widths within 1%), so **(b) is used**: no
   inserted periods, the 2019→2023 step bounded by M̄ × elapsed steps. The bound is finite but
   wide (M̄ = 1 median width about 10Δ H2, 6Δ H3, 117Δ H1 without a pre-trend); the first run's
   inflated treatment stays unbounded on the wide grid (edge in 99.6–100%). The grid widening was
   found on a synthetic probe and fixed before the comparison.
2. **H1 pre-test (bootstrap-calibrated):** size 0.050 (MCSE 0.015), 0.990 under the planted trend:
   **pass**.
3. **Check 4:** F1 (bootstrap bias correction) and F2 (calibration with clustered step-1 SEs) fail
   screening (F2 0.915 / 0.895); F3 (calibration with a split-half reliability, defined from the
   screening diagnosis and committed before its screening on a fresh stream) passes screening
   (0.915 / 0.955) and **fails the confirmation** on the check's draws (0.945 / 0.890, edge 0.899),
   though its bias equals the true-ρ estimator's. **Fallback applied: robustness 9 is
   descriptive** (preregistration 6.5, 9).
4. **S1 matched pool:** size 0.064 (ACS), 0.075 and 0.075 (QWI φ 1, 3): **pass** under the 2-MCSE
   rule (outside the band as written); ACS pay 0.068, reported. The first pool's QWI sizes (0.140,
   0.110) had never been tabulated. No fallback.
5. **H1 RI:** disclosed; no re-check.

Open for the author: which step 1 the descriptive rate comparison shows; H1's very wide
bound (quarterly steps); the H2/H3 F pre-tests' size (0.144, 0.114), which now alone decides their
gate wording; S1's interval for its labels (the group's CR interval covers about 50%).

## 2026-11-02: The paper dry run, author decisions on the round-1 items and their re-checks

Author decisions 2026-11-02, all as recommended, before the freeze; simulated
data only. Criteria and fallbacks committed in design.md section 9 (8b4288e) before any re-check;
written into preregistration sections 6.4, 6.5, 8 and 13.

1. **Robustness 9 (descriptive):** shows both step-1 versions, ρ̂ and F3's calibrated ρ̃, the
   latter labelled as less biased.
2. **H1's Rambachan–Roth bound on annual averages** of the quarterly coefficients (gap 3 years,
   target unchanged): coverage 1.000 in both cells, median M̄ = 1 width 26Δ (quarterly 117Δ):
   **pass**.
3. **H2 and H3 pre-tests bootstrap-calibrated** (PPML and WLS forms of the restricted wild score
   bootstrap): size 0.042 and 0.072 (2-MCSE band [0.020, 0.080]): **pass** (H3 outside the band
   as written); rejection 1.000 under the planted trend.
4. **S1 interval by inverting the matched randomisation test:** 95% coverage 0.932–0.964 (ACS
   employment, five cells), 0.920 and 0.925 (QWI), 0.932 (ACS pay, reported): **pass** (QWI outside
   the band as written).

No fallback triggered. Run 2026-11-02 06:24–07:03, cores 5–9, 0, 1 (at most 7 processes), 2.9
core-hours, peak 10.1 GB a process. Details: RESULTS.md (last section), fix_summary.json.

## 2026-11-05: The paper's freeze preparation (pulls, layout check, loaders, real-layout dry run, shape check, runner; no tag)

Author go-ahead 2026-11-05 to prepare the freezes one paper at a time (3b done; 2 and 8 in
progress); the final tag needs the author's yes. Claude. Every step of
preregistration/missing_juniors.md section 0.1 before the tag that needs no author decision is
done; **no tag was created and no real outcome was computed.** Compute: cores 9 and 15–19 only
(taskset), one BLAS thread, tmux, logs kept outside the repository; MemAvailable stayed at or above 64 GB; no GPU.

- **Pulls (step 2; sha256 in data/provenance.jsonl; entries in config/sources.yaml;
  `python -m juniors.ingest.missing_juniors`; no key, no account):** `qwi` (QWI R2026Q3, 51
  `sa_f_gs_n4_op_u` state files with version and md5sum files, all md5 verified, and the national
  sector file), `qwi_firm` (firm age and size, 102 files), `j2j` (J2J R2026Q3 by sector, 51
  files), `lehd_schema` (V4.14.0 labels), `acs_pums` (ACS 1-year US person files 2010–2019
  and 2021–2024 with dictionaries; 2021–2022 because robustness 7 needs them; 2025 not released,
  HTTP 404), `oews_2019_ind` (OEWS May 2019 4-digit industry file, **the Internet Archive's
  copy**, because bls.gov answers scripts with 403; to be verified once by browser against
  https://www.bls.gov/oes/special-requests/oesm19in4.zip, sha256 in the provenance log),
  `naics` (Census 2017↔2022 concordances), `fred` (FEDFUNDS). Reused: the displaced-worker study's exposure and
  crosswalk files (sha256 pinned in the config), the job-loss study's CPS monthly extract 3, Dingel–Neiman
  and DGS2 pulls. data/raw untouched otherwise. Nothing needs a manual download.
- **Layout check** (`juniors.analysis.layout`; record missing_juniors/analysis/layout/
  layout.json; summary written into preregistration 0.2 "Read at the layout check", 0.3 updated):
  only what step 2 allows; no QWI or J2J value column was read (tested), no ACS employment status,
  earnings, hours or weeks (dropped by the loader before the tag), no outcome tabulation; the ACS
  sample-person counts are summarised over occupation-years (per-year counts only in a gitignored
  file used for the dry run's cell sizes as their mean over years).
- **Loaders and analysis code** (`load`, `analysis`: every estimate of sections 2, 6–11:
  H1–H3 with RI, SDR, event studies, bootstrap-calibrated pre-tests, Rambachan–Roth, gate, binned
  effects, shift-share diagnostics; S1–S6; robustness 1–18 and placebos; Holm and BH families;
  magnitudes and M1). Real outcomes refused without the tag (`load.require_frozen`).
- **Shape check (section 13 check 7):** the whole pipeline once on the real files with every
  outcome redrawn, B = 19: no code-path error; timings only (missing_juniors/analysis/
  dryrun/real_layout/shape_check.json). Projected real run about 3 hours on one core.
- **Dry run on the real layout (step 3 / section 12; `realdry`; 1.6 core-hours plus a 0.4
  core-hour diagnostic):** checks 1, 2 and 5 re-run on the real cells, β ∈ {0, +Δ}, φ ∈ {1, 3},
  200 / 500 replications, the first run's parameters (missing_juniors/analysis/dryrun/
  real_layout/summary.json). **Precision of record (section 12 replaced; margins unchanged):** MDE
  H1 0.045–0.046 (1.00–1.03 Δ), H2 0.027 (0.61 Δ; Holm 0.030), H3 0.012 (0.40 Δ; Holm 0.013), S1
  0.10 (ACS pay) to 0.23 (ACS employment), S2 0.066 (1.48 Δ); power at Δ: H1 0.78, H2 0.97, H3 1.00,
  S2 0.41. **Passes:** bias everywhere; H3 entirely; H2 RI size 0.048; S2; S1 ACS (both) and QWI at
  φ 3. **Fails:** H1 CR1 size 0.11–0.12 and 95% coverage 0.88–0.895, H1 RI size 0.11 at φ 1; H2 CR1
  coverage 0.898 at +Δ (0.924 at 0; size 0.076); S1 QWI at φ 1 (size 0.105, coverage 0.885). On the
  simulated layout H1 and H2 had passed; the real layout's unequal cells make CR1 liberal.
  **Diagnostic** (criterion fixed before it was run: size 4–6%, 2-MCSE rule; same simulated
  outcomes): the restricted wild score bootstrap (Webb, 999, clusters = units) has size 0.06 / 0.05
  (H1 φ 1 / 3) and 0.054 (H2), power 0.795 and 0.978. Not re-run on the real layout: check 3
  (Rambachan–Roth, pre-tests; about 200 s per H1 replication), check 4 (descriptive), section 15
  looks.
- **Guarded runner** `juniors.analysis.run` (as the job-loss study's runner): refuses unless the tag exists, the
  frozen paths have no diff against it, the config hash equals the tagged config's, the
  preregistration sha256 is logged here, the config has no `pending` item and no unpinned derived
  input, and every raw file of `raw_sources` matches its provenance sha256. Tests
  tests/unit/test_prefreeze.py (11).
- **Project-wide token-cost rule: not engaged.** The paper uses neither the task-cost study's cost levels or
  rates nor the AEI human-with-AI time; one sentence added to section 18.
- **Permissions:** rows of the permissions record updated (QWI/J2J, ACS, IPUMS, OEWS, Dingel–Neiman,
  FRED; AIOE, Webb, Autor–Dorn now used). Webb-based rows (robustness 15, placebo) stay "not for
  publication until permission", as for the displaced-worker study.

**Decisions for the author before the tag (config `pending`; the runner refuses until both are
resolved):**
- **D-A, test of record for H1 and H2.** Recommended: the restricted wild score bootstrap p-value
  (size checked above) for both, with intervals by inverting it, their coverage checked on the
  real layout before the tag (H2 about 15 minutes, H1 about 5 core-hours). Alternative: keep CR1 and
  disclose the dry-run size and coverage beside every H1 and H2 result. H2 is confirmatory, so this
  touches the family; H1 is secondary.
- **D-B, S1 (QWI).** Recommended: the author's fallback of 2026-11-01 (a source whose matched test
  fails its size check is reported descriptively). Alternative: keep it, the φ 1 failure disclosed.

**Implementation choices for the author (written into the text and config as recommended; to be
confirmed at the tag):**
- D1: pin QWI R2026Q3, whose last quarter is 2025Q4 (49 of 51 states; one ends 2025Q3, AK 2016Q2,
  MI 2021Q4): the post window is 2023Q1–2025Q4 (12 quarters; H1's annual bound uses four quarters
  for 2025). R2026Q4 had 20 of 51 states at the pull. Alternative: wait for the full R2026Q4.
- D2: the 50 states and DC; Puerto Rico not used; AK and MI kept (pre cells only).
- D3: flags −2, −1, 5, 11 are missing (the draft's code 0 is not a schema value; only 1 and 5 occur
  in 2015–2025).
- D4: the NAICS bridge is the connected components of the 2017↔2022 concordance at 4 digits (258
  units; one retail unit of 22 codes, 5131/5161/5162/5192, 5171/5178); OEWS aggregate codes (e.g.
  3250A1, 327000) give their staffing to their member industries, employment split equally.
  Alternative for retail: drop the merged unit.
- D5: OEWS hybrid SOC codes without a Census match (5.6% of employment) take the OEWS-2021-weighted
  mean exposure of their SOC broad group; suppressed detailed rows are left out of the shares.
- D6: the ACS software group is OCC2010 1010 and 1020 (two cells; 15-1252 and 15-1253 share 1020);
  data scientists are OCC2010 1240 (with mathematicians and statisticians; the draft's 1220 is
  operations research analysts), reported separately as a mixed cell, as the new-work study's decision (a);
  QWI group NAICS 5415 and 5132 (software publishers on NAICS 2022), related 5182.
- D7: SCHL → years of schooling for robustness 6 (table in the config) and education groups (less
  than BA = SCHL ≤ 20, BA 21, graduate 22–24).
- D8: QWI ownership: the `op` files the draft names are "All Private" (A05), not all ownership;
  kept (OEWS staffing is private for 234 of 250 industries; firm age and size exist only for
  private firms). Alternative: the `oslp` files (A00), another 51-file pull of about 2 GB. J2J by
  sector carries A00 only.
- D9: robustness 7b's ACS pre window is 2015–2019 plus 2021 and 2022 (the text's "2021–2022 ACS").
- D10: remaining readings: H3 race and Hispanic origin as 5 groups (Hispanic, non-Hispanic white,
  black, Asian, other) with state effects; S1 matching sizes = 2019 junior employment (ACS) and 2019
  junior hires summed over states and quarters (QWI); S2 post window ends 2025Q3 (J2J); S3
  employment = EMPSTAT 10 or 12, quarterly counts = monthly WTFINL sums / 3, entries = not employed
  at m − 1 and employed at m in consecutive months (CPSIDP > 0), post 2023Q1–2026Q3, event-study
  reference the 2019 quarters; S4 regions = Census regions; S6 levels = bins 2–5 × Post against
  bin 1 per band; robustness 3 sums published state cells; robustness 18's hire rate = PPML of HirN
  with log EmpS as offset; missing hires per year from 2019 annual sums; M1 projects 2032 and 2033
  (2034 needs ACS 2025); the hourly wage of robustness 13 divides by WKHP × weeks (51 before 2019,
  WKWN from 2019).
- Also stated: section 11's rough scale was not replaced at the layout check (employment and
  earnings by exposure); the run computes it.

**Remaining before the tag:** D-A and D-B; confirmation of D1–D10; the browser check of the
OEWS file; if D-A is as recommended, the inversion code and its coverage check (above); then the
freeze entry (preregistration and config sha256, recomputed after any change) and the tag
`prereg-v1` on the merge commit. Figures (section 14) are presentation code, written after the
run. An external registry (OSF, AEA) remains the author's call. Preregistration sha256 after these
edits (not the freeze hash): `e3141398403fafc87702717fa67c7c6d0c143fdf7ae70102464cb6c789af853c`.

## 2026-11-05: The paper author decisions on the pre-freeze dry run

- **D-A:** the test of record for H1 and H2 becomes the wild score bootstrap (size 0.05–0.06 on
  the real layout against 0.11–0.12 for the cluster-robust test), with inverted intervals whose
  coverage is checked on the real layout before the tag (about 15 min for H2, about 5 core-hours
  for H1). Section 12 precision is recomputed under it.
- **D-B:** S1 (QWI) is reported as descriptive (fails its check at φ = 1), per the 2026-11-01 rule.
- **D1–D10:** confirmed as written (post window ends 2025Q4; `op` files = private ownership; ACS
  software group = cells 1010 + 1020; data scientists = code 1240; NAICS 2017–2022 bridge units;
  the rest as listed above).
- Open check for the author: compare the Internet Archive copy of the OEWS May 2019 industry file
  with bls.gov once in a browser.

## 2026-11-07: The paper, OEWS May 2019 industry file checked against the author's download (passed)

The open check of 2026-11-05 is closed. The author downloaded
https://www.bls.gov/oes/special-requests/oesm19in4.zip by browser to
`data/raw/manual/oesm19in4.zip` (main checkout; 28,703,641 bytes). It is byte-identical (`cmp`) to
the Internet Archive copy pulled by `oews_2019_ind`
(`data/raw/oews_2019_ind/2026-11-05/oesm19in4.zip`, 28,703,641 bytes, in both the main checkout
and the freeze worktree). sha256 (`sha256sum`, 2026-11-07):

- author's bls.gov download: `384b7dff0f56059b0d84e966a4858b595fd0613c35fef7e5feab43cee9b73eaa`
- Internet Archive copy: `384b7dff0f56059b0d84e966a4858b595fd0613c35fef7e5feab43cee9b73eaa`

equal to the sha256 in data/provenance.jsonl. Nothing changes in the data, the config or the
code; data/raw was not modified (the manual file stays where the author saved it and is not a
pipeline input).

## 2026-11-07: The paper's freeze preparation after D-A and D-B (inverted wild intervals, coverage check, shape check; no tag)

Claude. Simulated outcomes only; **no real outcome computed, no tag created.**
Compute: cores 0, 1, 5–9, 15–19 (taskset), one BLAS thread, tmux, logs logs/wildci_* and
logs/shape_check_2026-11-07*.log; MemAvailable stayed at or above 51 GB; no GPU.

- **D-A implemented** (`estimators.ppml_wild_record`, `wild_draws`, `score_wild_crit`,
  `wild_invert`; `analysis.wild_record`, `of_record`): H1 and H2 report the restricted wild
  score bootstrap p (Webb, 999, clusters = units) and the 90/95% intervals inverting it (restricted
  PPML fit with offset b0 x at each b0, the same draws at every b0; b0 kept when p ≥ α; endpoints
  by Brent's method to 1e-5 between probes starting at the CR1 endpoint, out to ±6 CR1 SE). Labels,
  Holm (H2), BH (H1), magnitudes and M1 use them; CR1 and RI are reported beside. Written into
  preregistration sections 7, 12 and 13. Tests: tests/estimators/test_wild_invert.py (7, pass):
  identity with the S2 bootstrap; agreement with the analytic score interval (quadratic roots, 400
  clusters, within 3% of the width); size 0.060 (300 replications, B 199); power 1.00 at 2Δ (40);
  95% coverage 0.95 (60) with the test and interval agreeing in every replication; median width
  1.09 × CR1; open side reported.
- **D-B implemented:** S1 (QWI) is reported with its estimate, p and interval, label
  "descriptive", outside the secondary BH family (now H1, S1 ACS employment, S2); section 6.4.
- **Coverage check** (design.md section 10, committed in 5dc6435 before the run; results
  missing_juniors/analysis/dryrun/RESULTS.md last section and real_layout/
  wild_ci_summary.json): 95% coverage H1 0.940, 0.930 (φ 1; 0, +Δ), 0.950, 0.950 (φ 3), H2 0.946,
  0.926: **all six cells pass** (2-MCSE rule). Size 0.060, 0.050, 0.054: pass. Power at Δ H1 0.795
  and 0.775, H2 0.978. MDE of record H1 0.047 / 0.046, H2 0.028. 90% coverage (no criterion):
  0.865–0.905. Identity checks held (estimates equal to the stored replications; p(0) equal to the
  diagnostic's in 1,600 of 1,600).
- **Config:** `pending` emptied; the two decisions recorded under `decided`. config_complete() is
  now empty, so the runner's remaining refusals are the tag and the hashes.
- **Shape check re-run** (check 7, keys, shapes, timings and errors only; record keys present for
  H1 and H2; family keys H1, H2, H3, S1_acs_employment, S1_qwi, S2). The first attempt reported
  errors in the three Rambachan–Roth calls only: the worktree's renv library was empty
  (HonestDiD not found, an environment fault, not a code change); the library's symlinks into the
  shared renv cache were copied from the main checkout (gitignored; nothing installed, main
  untouched) and the check re-run (result in real_layout/shape_check.json).
- **Guards:** `load.frozen()` is False; `build_inputs(c, "real")` raises PermissionError;
  `run` refuses ("create the prereg-v1 tag first").

**Readings for the author to confirm at the tag (implemented as the first option):**
- W1: robustness, placebo, subgroup and S4–S6 specifications keep CR1 (a); or (b) the wild test
  for every H1/H2-type PPML specification (about 20 fits each; real run +1–2 h).
- W2: 90% coverage 0.865–0.884 in four cells, no criterion set: (a) accept and disclose beside
  the "no difference of practical size" labels; (b) adopt now an 88–92% band under the 2-MCSE
  rule (every cell would pass it); (c) ask for more replications (not allowed by the 2026-10-29
  rule).
- W3: S1 (QWI) outside the BH family (a); or (b) in the family count but without a label.
- W4: inversion search (±6 CR1 SE bracket, Brent 1e-5; the job-loss study bisected to 1e-4) (a) as
  implemented; (b) a fixed grid.
- W5: section 12's H1/H2 MDE from the inverted interval's effective SE (a); or (b) keep the CR1
  MDE as the number of record.

**Freeze checklist (in order; nothing below has been done):**
1. Author reviews the freeze version and answers W1–W5 (any change to the code, config or preregistration
   is made there, then the shape check and the affected tests are re-run).
2. Author confirms the preregistration as final (approval, section 0.1 step 1).
3. Recompute and log here, in a freeze entry, the sha256 of preregistration/missing_juniors.md
   and config/prereg.yaml from the final branch head (after these edits:
   `1b5a70ae1eac97d6adfd67de2031a4e5c55d016ac7c72573f70626a02adc07f1` and
   `bcc27c0998254206bd607b70d79b7113e4df44e6ede1ee4ad89dab9c619be45c`, not the freeze hashes; any
   later edit changes them).
4. Re-run `pytest tests/estimators/test_* tests/unit/test_*` on the final head (107 pass
   2026-11-07) and confirm `config_complete()` is empty and every raw source matches
   data/provenance.jsonl.
5. Merge the freeze version into main (author); main is the frozen state.
6. Create the annotated tag `prereg-v1` on the merge commit and push it (author's go-ahead).
7. Log the tag, its commit and the preregistration sha256 in docs/decisions.md (the freeze entry
   the runner checks); confirm `git diff prereg-v1 -- <FROZEN_PATHS>` is empty.
8. Check the runner's guards pass on a clean checkout of the tag (`run` without arguments
   reaches the input checks), then run it in tmux with logs in logs/ (about 3 hours on one core,
   plus about 1 min for the H1 and H2 inversions).
9. Optional, author's call: external registry (OSF, AEA).

## 2026-11-07 — the paper's freeze prep, author decisions W1–W5

Asked one at a time; the author chose option (a), as implemented, for each:
- W1 robustness, placebo and subgroup runs keep CR1 inference (wild score bootstrap is the
  inference of record for H1/H2 only); disclosed.
- W2 90% coverage (0.865–0.905, no preregistered criterion) accepted and disclosed as a
  limitation; no band chosen after seeing the simulation; the 95% criterion passes in every cell.
- W3 S1 (QWI) reported outside the BH family.
- W4 test inversion by Brent's method within ±6 CR1 SE; endpoints at the bound flagged.
- W5 MDE computed from the inverted wild-bootstrap interval.
Remaining before the tag: author approval of the final preregistration text; hashes; final
checks; merge; tag.

## 2026-11-07 — the paper's preregistration text approved by the author

The author read the review copy (a PDF rendered from
preregistration/missing_juniors.md at f3bb3d2) and approved the text as is. Remaining before
the tag: recompute and log the preregistration and config sha256, final tests and input checks,
author merge, tag prereg-v1 on the merge commit.

## 2026-11-08 — the paper final pre-merge freeze check (no tag, no real outcome)

Claude, after merging main (d464794; sources, provenance and decisions kept
both, main first; no frozen path changed). CPU only, cores 0, 1, 5–9, 15–19 (taskset), one BLAS
thread; MemAvailable at or above 56 GB; no GPU. run was not run and no tag was created.

**Freeze hashes** (`sha256sum`, recomputed 2026-11-08; equal to those of the approved text at
f3bb3d2 and to the values listed in checklist item 3 above):
- preregistration/missing_juniors.md: `1b5a70ae1eac97d6adfd67de2031a4e5c55d016ac7c72573f70626a02adc07f1`
- config/prereg.yaml: `bcc27c0998254206bd607b70d79b7113e4df44e6ede1ee4ad89dab9c619be45c`
- the other frozen paths of `run.FROZEN_PATHS`:
  - src/juniors/analysis/analysis.py `65f16d8c2219a4e7d2da597b7e65914ca64c1b224a57238486e74701dcf2ec6e`
  - src/juniors/analysis/load.py `be2624176cfa6bc2f5aefeaff7dd0ae727ba077738ee1ecb81cb94ef1715c1b0`
  - src/juniors/analysis/layout.py `d727dfe63939818b985697b02b46456908be74184e7cdf08b3ec26a21279ddb4`
  - src/juniors/analysis/estimators.py `aa1bc3f7efb94db322b95fa336c4561ab0c46c1eddb2c05d37702fa44d7b4a9a`
  - src/juniors/analysis/sim.py `483286b9c351f69bac408302005c6a25418b9fb36f5f205f2f3eb0a6221e6b2d`
  - src/juniors/analysis/dryrun.py `53aca7f8e1ed0ff254a7c6cbcc7d920df5ee4a479e2204808e7dac2962e1ba6f`
  - src/juniors/analysis/fix.py `4b8811a8b13b2df1012f74f440660485ac3367ca9b03afadbfaa1293948f62ee`
  - src/juniors/analysis/power9.py `93e6a77c6f2a3f146934820388c07c024ac1c504cd78f33e658097ce8e915069`
  - src/juniors/analysis/realdry.py `6b02773f9f32440434084d77570653958463fb94782d711ffc35b925246a5c72`
  - src/juniors/analysis/run.py `6ecb968791febdba7104ae9fdbe7be9b3f784ac64ed5bdef1e13e9998c4c88dc`
  - src/juniors/build/samples.py `1530fdf7ba69f9a07a25263a1897a0fff9ba6cf5c01be457f50e6cfc8d512df6`
  - src/juniors/build/crosswalks.py `a91bc33f3c47e9a52bb01051924e81794c845b37d3cdf95fe66d9835a62c84f3`
  - src/juniors/build/exposure.py `40c150a835bc89e182fe3d3c1f20153fa35ee2b7f567f0dd59fb520a6c55fa0e`
  - src/juniors/ingest/missing_juniors.py `e39b6eb2000d45223601ac9278f6c477181ddfaba2b2fe00d0d30fc758565ef4`
  - src/juniors/utils/io.py `3fff0731a59a8aaff5b81889e0d3f17f542dbe7a8520ed018c8fa202ff896f05`
  - R/honestdid.R `75fb2bb30cbea191ac70aee74e92df3db4c889a557a0acd2e2cdb03fb97662ce`

**Inference of record:** for H1 and H2 it is the restricted wild score bootstrap (Webb weights,
999 draws, clusters = units) with the 90/95% intervals obtained by inverting it (D-A,
2026-11-05; W1, W4, W5 of 2026-11-07). CR1 and randomization inference are reported beside;
robustness, placebo and subgroup specifications keep CR1 (W1).

**Checks (all on the merged head):**
- Tests (tests/estimators/test_*, tests/unit/test_*,
  tests/crosscheck/test_fixest.py): 113 pass (107 of them the estimators and unit set of
  checklist item 4).
- `config_complete()` is empty; `run.check_inputs` passes (12 raw sources against
  data/provenance.jsonl, 6 derived files of the displaced-worker study against the config pins; the same pulls and
  derived files are in the main checkout). OEWS May 2019 industry file: 28,703,641 bytes, sha256
  `384b7dff0f56059b0d84e966a4858b595fd0613c35fef7e5feab43cee9b73eaa`, as recorded.
- Guards: `load.frozen()` False; `build_inputs(c, "real")` raises PermissionError;
  `check_frozen` refuses ("create the prereg-v1 tag first").
- CI set (`-m "not heavy" tests/unit tests/estimators`): 1,178 pass, 34 skipped, 1 xfail, 1 fail,
  the job-loss study's frozen-paths test, which fails the same way
  on main (0a94744: some post-run modules are not in the job-loss study's FROZEN_PATHS); not a the paper
  issue. `ruff check src tests` reports 27 findings, 14 of them in frozen the paper's files (unused
  names and imports, import order, B023 on lambdas called inside their own loop iteration in
  realdry.time_parts); none changes behaviour and the frozen files were left as approved.
- Review copy (PDF): its header names commit f3bb3d2, whose
  preregistration blob has the sha256 above (byte-identical to the head); a word-count comparison
  of the PDF text with the markdown differs only in math, subscript and hyphenation rendering.
- No TODO, PENDING or open marker remains in the preregistration. The one "TBD" (section 1.4)
  quotes the Census date for the 2025 ACS 1-year PUMS, still unannounced on 2026-11-08, so by the
  Q8 rule ACS 2025 is not in the post window.

## 2026-11-09: The paper's preregistration frozen (tag logged)

- **Tag.** Annotated tag `prereg-v1` (tag object 2e4331f) on 2a0f0277b7b9e2d0833a7361b9a896a83fe8c96d, the
  author's merge (2026-11-08 16:04 PT), pushed to origin. Frozen hashes, checked again on
  2026-11-09 before the real run: `preregistration/missing_juniors.md` sha256
  1b5a70ae1eac97d6adfd67de2031a4e5c55d016ac7c72573f70626a02adc07f1, `config/prereg.yaml` sha256
  bcc27c0998254206bd607b70d79b7113e4df44e6ede1ee4ad89dab9c619be45c (both equal to the tag message).
  `load.frozen()` is True and `run.check_frozen` passes. This is the first commit after the
  tag; no outcome had been computed on real data before it.

## 2026-11-09: The paper post-freeze deviation 1, 2014 ACS outcome types (author decision)

- **What happened.** The first real run (06:45 PT) reached 94.5 GB in one process and was stopped at 06:51
  (MemAvailable 0.8 GB). The in-process watchdog (dryrun.pin, SIGTERM below 40 GB) never fired: the main
  thread held the interpreter lock inside one long C call. A relaunch at 07:18 under a kernel cap
  (systemd-run --user --scope, MemoryMax=50G, MemorySwapMax=0), with PYTHONUNBUFFERED=1, PYTHONFAULTHANDLER=1
  and an outside RSS guard (SIGABRT above 45 GB RSS or below 42 GB MemAvailable) was stopped by the guard at
  07:23; the traceback named `analysis.build_acs` line 114, `s.WAGP * s.ADJINC`, during input building,
  before any estimate. No findings were written by either launch.
- **Cause.** In `data/interim/acs/persons_2014.parquet` WAGP and WKHP are text; in the other 13 years they
  are int64. Checked on format only (no values looked at): WAGP 2014 is 1,735,766 digit strings, no nulls;
  WKHP 2014 has 393,285 values equal to a single blank " " and digit strings elsewhere (2013 and 2015 have
  399,760 and 387,961 nulls). Text times an integer repeats the string, hence the memory. The dry runs did not
  see it because synthetic mode replaces outcome columns.
- **Author decision (2026-11-09):** fix the loader. `load.numeric_outcomes` (called in `acs_persons`)
  converts any text column among ACS_OUTCOMES to numbers, blank to missing, and raises on any other text;
  2014 is then read like the other years. `run.check_frozen` now accepts a diff from the tag only if
  the sha256 of `git diff prereg-v1 -- <FROZEN_PATHS>` is logged here. Tests:
  `tests/estimators/test_acs_types.py` (simulated; text and numeric versions give equal frames, numeric
  frames untouched, unexpected text raises); all 89 the paper's tests pass. Commit 6c0559a.
- **Frozen-path diff sha256:** b19cb4ac25cf19946b00f5f8d95796b4600bfc9342a2db67cdff4cc8f6035203 (files
  `src/juniors/analysis/load.py`, `src/juniors/analysis/run.py`).
- **Run protection, not a design change:** the real run is launched under the kernel cap and outside guard
  above, from a separate checkout with the main checkout's data linked in. The watchdog failure will be
  stated in the paper's methods.

## 2026-11-09: The paper frozen real run: results reported (RESULTS.md, figures)

- **Run.** `python -m juniors.analysis.run`, third launch 07:42:17 PT, finished 08:17:56 PT
  (16:17:56 UTC) from a separate checkout at 09bd861 (tag `prereg-v1` on 2a0f027 plus
  deviation 1, frozen-path diff sha256 b19cb4ac25cf19946b00f5f8d95796b4600bfc9342a2db67cdff4cc8f6035203,
  recomputed after the run and equal to the logged value); `findings_meta.json`: head 09bd861,
  `dirty: false`, config and preregistration sha256 equal to the frozen ones. 1,757.8 s inside
  `run_all` (35 min 40 s wall clock), peak RSS 31.9 GiB, lowest MemAvailable 59 GiB, under the
  kernel cap (MemoryMax=50G) and the outside RSS guard of deviation 1, which never fired. No stage
  reported an error; `findings.yaml` holds no null or non-finite value.
- **Record.** `missing_juniors/analysis/findings.yaml` sha256
  ec776f521754a432632bff5d6a44acd65dd934bdcf08e23868602f3e1aae28b1; `findings_meta.json` sha256
  31f33786f230fca69fb73429ace7d5922a6c224f82ce305b83390fac979c72d8.
- **Reported** in `missing_juniors/analysis/RESULTS.md`, every preregistered result whatever
  its sign: H2 −0.038 (90% [−0.058, −0.014]), Holm p 0.010, *detected*; H3 +0.009 (90% [+0.004,
  +0.015]), Holm p 0.010, *detected* by the frozen code's precedence, and its 90% interval also lies
  inside ±0.03 (both conditions reported; the wording is the author's call); H1 +0.008 (90% [−0.055,
  +0.059]), BH q 0.949, *inconclusive*, with the comparison to Tucker (2026) and Wu (2026) by the
  section 16 rule; S1 (ACS employment) and S2 *inconclusive*, S1 (QWI) descriptive; S3–S6, robustness,
  placebos, exposure measures, magnitudes (172,400 missing junior jobs, 90% 65,500–260,200; $6.1 bn)
  and M1 (no label, about −380,000 next-stage workers in 2032–2033, bands by major group).
- **Log warnings checked.** The 624 "divide by zero encountered in log" warnings (621 in the H1
  robustness stage, 3 in H2's) come from `estimators.rate_sensitivity` (step 1 of robustness 9):
  zero national junior or senior hires in 29 unit-quarters of NAICS 4821 (27) and 4869 (2),
  2005Q1–2019Q4. The non-finite gaps are dropped by the next line's finite filter before the
  per-unit OLS; no −∞ or NaN reaches an estimate. The handling of zeros is not specified in section
  6.5; it touches only the descriptive robustness 9. Found by a read-only check of the inputs; no
  frozen file was changed and nothing was rerun.
- **Not in the record** (frozen code does not compute them; nothing added): missing jobs and pay by
  S5 group (section 11), S6 levels for pay, the S1 placebo draws (five quantiles only), a total M1
  band, and the exploratory items of section 10.
- **Figures** (section 14), post-freeze presentation from `findings.yaml` only:
  `analysis/figures/make_inputs.py`, `analysis/figures/make_figures.R`, output in
  `missing_juniors/figures/`. Item 6 is drawn as placebo quantile ranges (no draws stored);
  item 7 shows the S5 coefficients (no jobs or pay by group stored). Rendered with the main checkout's
  renv library (`RENV_PATHS_LIBRARY`), the worktree's own theme file.

## 2026-11-09: The paper's results, author decisions on reporting

- **H3 label:** both preregistered conditions hold (Holm p 0.010; 90% interval inside ±0.03). The frozen code
  records *detected*; the paper reports "detected, and smaller than the practical-size margin", in that
  order. The preregistration's silence on which label wins when both hold is noted as a gap in the text.
- **Placebo age (55–64 vs 35–54):** −0.035 for H2 and −0.042 for H1, about the size of H2. Stated as a
  prominent caveat beside H2 in the abstract and results (part of the junior gap may be a pattern across
  age bands relative to 35–54); H2 keeps its frozen *detected* label.
- **Items not in the frozen record** (jobs and pay by S5 group; S6 pay levels; S1 placebo draws; a total M1
  band; the section 10 exploratory items): none is run post-freeze; each is reported as "not computed by the
  frozen run".
- Reported without a decision: H1 precision about half the dry run's (MDE 0.094 vs 0.047); the frozen
  code's readings (placebo treatments inside the measures family, S2 label with its wild p and CR1 interval,
  zero hire counts dropped by the finite filter in robustness 9 step 1, 29 unit-quarters in NAICS 4821/4869).

## 2026-11-10: The paper manuscript draft v1 (writing only; no analysis)

- **What.** `missing_juniors/paper/` (paper.tex, supplement.tex, references.bib,
  make_tables.py, tables/) and `missing_juniors/popsci/popsci.tex`, modelled on the task-cost and
  job-loss study manuscripts. PDFs (not committed): paper 20 pp,
  supplement 10 pp, popsci 5 pp.
- **Numbers.** Every number comes from `analysis/findings.yaml` (make_tables.py refuses unless its sha256
  is the frozen ec776f52…28b1) or is quoted from RESULTS.md; no estimate was computed or changed. Percent
  values are 100(e^β − 1) of stored estimates and interval ends; precision achieved is the RESULTS.md
  arithmetic (95% width / 3.92).
- **Author reporting decisions of 2026-11-09 applied:** H3 as "detected, and smaller than the
  practical-size margin"; the placebo-age result beside H2 in the abstract, introduction and results;
  the items not in the frozen record listed as not computed.
- **Post-freeze presentation added:** two plain-language figures
  (`analysis/figures/make_popsci_figures.R`, tidy CSVs written by make_tables.py to
  `popsci/figures/data/`): age-band contrasts (H2, robustness 4 next rung, placebo age) and S6 ACS
  levels in percent, 90/95% intervals (stored ones; S6 normal from the stored se, as make_figures.R).
- **References** added from the drafter's knowledge and not checked against a primary page carry
  "[verify]" in references.bib.

## 2026-11-10: The paper manuscript v1, author decisions on the draft

- **Q1 length:** keep the main text as it is (19 pp after the abstract trim), no padding.
- **Q2 title:** "Fewer juniors, or more seniors? Entry-level employment, pay and hiring in AI-exposed US
  occupations, 2015–2025".
- **Q3 third-party scores:** Webb, AIOE and routine-task rows stay in, marked. Permission requests for
  AIOE (Felten, Raj, Seamans) and the Autor–Dorn task measures and crosswalk drafted
  (not sent); permissions record updated.
- **Q4:** abstract trimmed to about 190 words, same order, punchline first.
- **Q5 references:** every [verify] entry checked on 2026-11-10 against publisher, RePEc, NBER, IPUMS,
  Federal Reserve or author pages (web search, no user-agent changes). Corrected: Facius (Dennis),
  Hernæs–Kostøl (Andreas Ravndal), Palladino et al. (Marco G.; Oscar Degos), Kharazian (Ara), Rodgers
  III, Audoly–Guerin–Topa (Miles Guerin; title "Do Job Postings Show Early Labor-Market Effects of
  AI?", 14 May 2026), Garicano–Rayo subtitle ("A Theory of Career Viability"; earlier "Apprenticeship
  Viability"), IPUMS CPS 13.0 author list (as in the extract's DDI), Webb (2023) CJE 56(3): 839–858 and
  DOI; Acemoglu–Autor and Abowd et al. pages confirmed. Unresolved: Azar, Giné and Sanz-Espín first
  names (SSRN returned HTTP 403; secondary coverage only) — the entry is not cited in v1 and keeps
  [verify]. An unused entry (Okabe–Ito) was removed.
- **Q6 popsci headline:** "Fewer young workers in AI-exposed jobs — because older ones stayed".
- v1 PDFs rebuilt in place: paper 19 pp, supplement 10 pp, popsci 5 pp.

## 2026-11-10: The paper popsci headline corrected (author decision)

- Headline changed to "Fewer young workers in AI-exposed jobs — because mid-career workers grew": the
  earlier "because older ones stayed" was inaccurate (55–64-year-olds lost ground; the band that grew is
  35–54). Body: "their older colleagues'" (pay comparison against 35–54) changed to "their mid-career
  colleagues'" in two places; the figure captions had no such wording. Popsci v1 PDF rebuilt in place (5 pp).

## 2026-11-11: The paper v2, abstract and framing rewritten (author request; no analysis)

- **Why.** The author found the abstracts "exceedingly boring": each must answer the question that started
  the project and say what it means for decisions, without a catalogue of estimates.
- **Question.** Is generative AI cutting the bottom rung of the career ladder: are early-career workers in
  AI-exposed occupations losing employment, pay or hiring relative to older workers? **Answer.** Not in a
  way that looks like AI replacing them: they lost ground relative to mid-career workers because
  mid-career employment grew, while their numbers and pay held up and hiring shows no clear tilt.
- **Changed.** Abstract (169 words: question, answer, numbers 3.7% / 172,000 jobs / 0.9% / 84% employed,
  so-what, the placebo-age caveat); the introduction's first paragraph; the popsci standfirst and "In
  brief" opening (headline kept as approved 2026-11-10). Title unchanged (it matches the question).
  Version strings to v2. One references.bib note escaped (an underscore that broke the supplement build).
- **Numbers.** All from the stored outputs (findings.yaml via tables/macros.tex, RESULTS.md); none new.
- **PDFs.** missing_juniors_v2.pdf (20 pp), _v2_supplement.pdf (10 pp),
  _v2_popsci.pdf (5 pp); old and new abstracts kept outside the repository.

## 2026-11-11: The paper v3, full narrative pass (author request; no analysis)

- The whole manuscript now tells the abstract's question-and-answer story. Changes: the introduction, the
  section headings and openings, the interpretation (now "What the answer means", with implications for
  decisions), the conclusion, the figure and table captions, the supplement's opening, and the
  plain-language body. "Missing juniors" framing that implied juniors vanished is removed. No number,
  table entry or analysis changed; the abstract is v2's.
- PDFs: missing_juniors_v3.pdf (20 pp), _v3_supplement.pdf (9 pp; the opening paragraph
  was added and the float placement changed), _v3_popsci.pdf (5 pp). The list of changes is kept
  outside the repository. The title is unchanged; a project-name proposal is left to the author.

## 2026-11-11: The paper v4 after the v3 reviews; post-run deviation 2 (employment-rate denominator)

- **Reviews** filed unchanged as `missing_juniors/paper/critiques/v3_main.md` and
  `v3_popsci.md`.
- **Audit (item 1).** The stored `magnitudes.employment_rate_22_25` (84.0% in 2019, 83.6% in 2024) was
  computed in `analysis.build_acs` after `d = d[d.occ2010.notna()]`. Its denominator therefore keeps
  only persons with a mapped occupation code, i.e. people who worked in the past five years (about 91% of
  non-group-quarters 22–25-year-olds). The numerator is current employment (ESR 1, 2, 4, 5), the weights
  PWGTP, students included, group quarters excluded. Preregistration section 11 asks for the rate of
  22–25s overall, so this is a bug.
- **Deviation 2 (post-run).** `missing_juniors/analysis/audit_employment_rate.py` reads only
  AGEP, ESR, PWGTP, OCCP and the relationship code from the frozen run's ACS extracts, through the frozen
  loader functions. It reproduces the frozen values exactly and recomputes the rate with all
  non-group-quarters 22–25-year-olds as the denominator: 76.8% (2019), 77.5% (2023), 77.0% (2024); 2010
  68.9%. Civilian-only and including-group-quarters variants are reported too. Output:
  `audit_employment_rate.json`. Both numbers are reported side by side (supplement table S-er); the main
  text uses the corrected one; the figure is removed from the abstract. No estimate, label or other number
  is affected. findings.yaml is unchanged.
- **v4 text** (no new analysis beyond the audit). Every wording and factual fix of both reviews is
  applied; the full list is kept outside the repository. The abstract follows the
  reviewer's model (170 words). The popsci title is now "Young workers lose ground as mid-career employment
  grows in AI-exposed jobs", with the reviewer's subtitle and opening. The 0.045 margin is kept and
  labelled a prespecified approximation (the exact conversion is about 0.050).
- **Wu (2026)** checked against the deposited Crossref abstract (DOI 10.21203/rs.3.rs-11342200/v1):
  author, date and the five quoted coefficients match. The Research Square page itself shows only the title.
- **Presentation.** Figure titles changed: the S6 figure now says "growth", not "levels"; the popsci
  levels figure no longer says "held level". Table rows are renamed "Older-age contrast". No estimation
  in either change.
- **Not computed and stated:** a common-weight decomposition of the relative gap; an aggregate band for
  the 2032 scenario.
- **PDFs.** missing_juniors_v4.pdf (21 pp), _v4_supplement.pdf (9 pp),
  _v4_popsci.pdf (6 pp).

## 2026-11-11: The paper v4, author decisions

1. Project renamed "Fewer Juniors, or More Seniors?" in the README paper table, the paper README and
   future documents; file paths and folder names (`missing_juniors`) unchanged.
2. The frozen 0.045 margin is kept, labelled as the prespecified approximation; no 0.050 sensitivity.
3. The 2032 scenario stays in the paper as a labelled illustrative scenario and is dropped from the
   plain-language version.
4. The length stays at 21 pp.
v4 PDFs rebuilt in place (paper 21 pp, supplement 9 pp, popsci 6 pp).

## 2026-11-12: The paper v5, post-freeze common-weight decomposition specified (before running)

The author's v5 brief (2026-11-11) asks for this decomposition after the v4 review
(`missing_juniors/paper/critiques/v4_main.md`, major issue 1). It is specified here before
any code is run; the result will be reported whatever it shows, as a post-freeze descriptive analysis
with no label and no test. It is a different estimand from the frozen PPML triple difference (H2).

- **Sample.** The frozen H2 person sample, rebuilt from the same ACS extracts with the frozen loader
  functions and rules: ACS 2015–2019 (pre) and 2023–2024 (post); persons not in group quarters, employed
  (ESR 1, 2, 4, 5), occupation mapped to an OCC2010 cell with exposure, military occupations excluded;
  person weights PWGTP. Bands: juniors 22–25, mid-career 35–54.
- **Growth by occupation and band.** N̄_{o,a,pre} = mean annual weighted count 2015–2019,
  N̄_{o,a,post} = mean 2023–2024, g_{o,a} = ln N̄_{o,a,post} − ln N̄_{o,a,pre}. Occupations with a zero
  mean count in either band and either period are excluded, and the count is reported.
- **Common weights.** ω_o = N̄_{o,J,pre} + N̄_{o,S,pre} (base-period employment of both bands).
- **Decomposition.** Weighted least squares of g_{o,J}, g_{o,S} and g_{o,J} − g_{o,S} on a constant
  and e_o (primary exposure, standardised as in the paper), all with weights ω_o. The slopes satisfy
  b_rel = b_J − b_S exactly. Junior component = b_J; mid-career component = −b_S; mid-career share =
  −b_S / b_rel.
- **Uncertainty (joint).** Occupation pairs bootstrap (resample occupations with replacement, recompute
  all three slopes on each draw), B = 999, seed 20261112; percentile 90% and 95% intervals for b_J,
  b_S, b_rel and the share; the bootstrap correlation of b_J and b_S. The share's interval is reported
  only if the b_rel interval excludes zero; otherwise the share is reported as not meaningful.
- **Normalised levels.** Employment-weighted exposure quintiles as in S6 (OEWS weights). For each band
  and quintile, the weighted employment count in each year 2015–2019, 2023 and 2024, indexed to the
  band-quintile's 2015–2019 mean = 100, shown as a figure and table (absolute change, not relative to
  Q1).
- **Use in the text.** The wording is "consistent with stronger mid-career growth" unless the
  decomposition says otherwise. No further variants (other weights, windows or functional forms) will
  be added after seeing the result.
- **Compute.** One core (core 6), a few minutes. Reads AGEP, ESR, PWGTP, OCCP and the relationship
  code only. Script: `missing_juniors/analysis/decomposition_v5.py`; output
  `decomposition_v5.json` and tidy CSVs for the figure.

## 2026-11-12: The paper v5 built (author's v5 brief of 2026-11-11; v4 critique filed)

- **Critique** filed unchanged as `missing_juniors/paper/critiques/v4_main.md`.
- **Decomposition (post-freeze, specified above before running).** Run on core 6
  (`analysis/decomposition_v5.py`, output `analysis/decomposition_v5/`).
  - 455 of 475 occupations used; 20 excluded for a zero count.
  - Junior component +0.0095 (90% −0.021 to +0.044); mid-career component −0.0453 (90% −0.073 to
    −0.020); relative −0.0358 (90% −0.053 to −0.018), identity exact.
  - Mid-career share 1.27 (90% 0.53 to 3.07); bootstrap correlation of the two slopes 0.83.
  - Normalised levels by quintile are in the supplement.
  - One implementation detail matched to S6 after the first run: the quintile weights use
    `nan_to_num`, exactly as S6 does. It affects the levels table only, not the decomposition.
  - Text: "consistent with stronger mid-career growth"; the junior contribution is not ruled out.
- **Wording, labelling and reporting fixes** (all items of the brief):
  - Table 3 is direction only, with harmonisation impossible stated.
  - 0.050 is used for substantive comparison; the 0.045 decision margin is kept.
  - The "gate: causal" labels are removed from the figures; the frozen gate output is recorded in the
    supplement.
  - The step from 2019 to 2023 is described as four years spanning three omitted years.
  - Pay is limited to the selected population, the target of the selection bias is named, and education
    is described as conditioning.
  - Norwegian and other cross-study comparisons are worded as untested.
  - Subgroup ranking is removed, because there are no stored contrasts; the multiplicity families are
    named (S5: 24 tests; S4: 22; CPS: 2).
  - Deviations are counted as 1 pre-run plus 1 post-run.
  - Group-quarters universe wording; the employment range limited to the same estimand.
  - Median endpoint shown as −0.0001; rate-control baselines labelled.
  - Windows distinguished: ACS 2024, QWI 2025, CPS 2026Q3.
  - The alpha-spending family is spelled out (Bonferroni over two looks per hypothesis; shared pre
    window).
  - "Internally frozen analysis plan" at first mention.
  - Reader-facing Figure 1 title; "mid-career" throughout, in text, tables and figure titles.
- **Sample flow:** a table only (no breakdown by cause exists in the record).
- **2032 scenario:** moved to the supplement, counterfactual first, ranges not called joint bands; no
  new scenarios.
- **Fresh-seed validation:** not run (author decision); stated as a limitation in the paper, the
  supplement and the popsci.
- **Title and project name:** "Fewer juniors, or more mid-career workers? …" in the paper; "Fewer
  Juniors, or More Mid-Career Workers?" in the README and the README; paths unchanged.
- **Figures:** all frozen-presentation figures regenerated with the new titles and labels (no
  estimation); new `figures/decomposition` from `analysis/figures/make_decomposition_figure.R`.
- **PDFs:** missing_juniors_v5.pdf (22 pp), _v5_supplement.pdf (12 pp),
  _v5_popsci.pdf (6 pp). The revision goes back to the author for review; it is not final.

## 2026-11-12: The paper v6, post-freeze exploratory analyses specified (before running)

The author approved these on 2026-11-12, from the critiques of v5 (filed as
`missing_juniors/paper/critiques/v5_{main,supplement,popsci}.md`). All are post-freeze and
exploratory: no label, no test of record, outside every frozen family, and reported whatever they show.

**Data view.** The runs use this worktree with `data/raw` built by the project's helper
(`pin_raw_view.py --run-meta missing_juniors/analysis/findings_meta.json`; cut-off = the
real run, 2026-11-09T16:17:56Z; check ok). `data/interim/derived` and this paper's cache are linked to the main
checkout's interim caches, built 2026-11-05 before the run. Frozen code is called unchanged.
Core 6 only.

**E1. Decomposition reconciliation.**
- (a) Frozen H2 PPML (`acs_cells` + `ppml_fit`, H2 effects, CR1) on all occupations, from persons
  rebuilt with the frozen rules; it must reproduce the frozen CR1 estimate −0.0378 (se 0.0128),
  otherwise stop and report.
- (b) The same PPML on the 455 occupations of the v5 decomposition.
- (c) The common-weight components on those 455 (v5 method, rerun from the pinned view; must equal
  v5).
- (d) The 20 excluded occupations: their share of base-period (2015–2019) employment of both bands,
  and their exposure quantiles (min, 25/50/75%, max) beside those of the 455.
- (e) Weight sensitivities, fixed now: common weights = juniors' base employment only;
  mid-career-workers' base employment only; equal weights.
- (f) Influence sensitivities, fixed now: leave out each SOC major group in turn (report the range and
  the most influential group), and drop the 5 occupations with the largest common weight.
- (g) Ratio diagnostics for the mid-career share −b_S/b_rel over the same 999 bootstrap draws: the
  share of draws with b_rel ≥ 0 (denominator crosses zero) and with |b_rel| < 0.01 (near zero); the
  interval is the percentile interval, and this is stated.
- (h) 95% component intervals (already stored) go into supplement Table S2.
- (i) The normalised-levels table recomputed on the 455 occupations beside the all-occupation version.

**E2. Selection tabulations.**
- (a) QWI H1 cells (frozen `h1_cells`, H1 effects): each cell is classified as missing (NaN), dropped
  as part of an all-zero or singleton fixed-effect group (iterated over the three effect dimensions
  until stable), dropped otherwise (separation or other: the residual against pyfixest's own
  estimation sample from one refit of the main H1 PPML), or used. Counts of cells and sums of hires
  by age band × employment-weighted industry-exposure quintile (frozen H1 binning weights) × period
  (pre/post) × status. Alaska and Michigan, which have no post-period quarters, are tabulated
  separately (cells, used, hires).
- (b) ACS H2 cells: the overlap of zero-count cells with cells dropped inside the PPML fit (the same
  iterative rule).
- (c) Full-time, full-year, non-student wage and salary selection rate (the frozen H3 rules, applied to
  the employed H2 person sample) by band (22–25, 35–54) × employment-weighted occupation-exposure
  quintile × year (2015–2019, 2023, 2024), person-weighted and unweighted.

**E3. Timing (exploratory).**
- (a) Yearly employment coefficients (ACS): the H2 equation with exposure × junior × year dummies,
  reference 2019, years 2015–2019 and 2021–2024 (2020 has no standard 1-year file); CR1 by
  occupation.
- (b) Yearly hiring coefficients (QWI): the H1 equation with exposure × junior × year dummies,
  reference 2019, years 2015–2025 including 2020–2022; CR1 by unit.
- (c) 2019-baseline pooled estimates: ACS 2019 against 2023–2024, and QWI 2019Q1–Q4 against
  2023Q1–2025Q4; H2 and H1 equations, CR1.
- These are read as time paths. No baseline is preferred after seeing them, and none replaces a frozen
  result.

**Script.** `missing_juniors/analysis/exploratory_v6.py`, outputs in
`analysis/exploratory_v6/`.

**Not run.** Fresh-seed validation stays dropped (author decision). Instead the paper reports the
stored simulation coverage with replication counts and Monte Carlo SEs, as nominal.

## 2026-11-12: The paper v6 exploratory results (E1–E3; post-freeze, no labels)

Run on core 6 from this worktree's pinned `data/raw` view (cut-off 2026-11-09T16:17:56Z, check ok).
Outputs are in `missing_juniors/analysis/exploratory_v6/`.

- **One implementation correction to the specification, made before any reported number.** The spec
  classified PPML drops as "all-zero or singleton fixed-effect groups". pyfixest's fepois drops
  all-zero groups but not singletons, and the first ACS pass over-dropped 7 cells. The rule was
  corrected to all-zero groups only, and the QWI "used" set is taken from pyfixest's own kept rows,
  which match the frozen n exactly. No estimate is affected.
- **E1, reconciliation.**
  - Frozen H2 PPML reproduced exactly: −0.0378, se 0.0128, n 6,485.
  - On the 455 decomposition occupations: identical, −0.0378 (n 6,370). The 20 excluded occupations
    hold 0.18% of base-period employment and are mostly low-exposure (median −0.94 against −0.23).
  - Common-weight components rerun from the pinned view: equal to v5 (junior +0.0095, mid-career
    −0.0453, relative −0.0358).
  - Weight sensitivities:

    | Weights | Junior | Mid-career | Relative |
    |---|---|---|---|
    | Junior base | −0.0067 | −0.0322 | −0.0389 |
    | Mid-career base | +0.0116 | −0.0473 | −0.0357 |
    | Equal | +0.0331 | −0.0697 | −0.0366 |

  - Leave-one-major-group-out: relative −0.041 to −0.027 (largest influence: office and
    administrative support, group 43); mid-career component −0.078 to −0.032; junior +0.0001 to +0.051.
    Dropping the 5 largest occupations: junior +0.0073, mid-career −0.0419, relative −0.0346.
  - Ratio: no bootstrap draw has b_rel ≥ 0; 0.6% have |b_rel| < 0.01. Share percentile intervals:
    90% 0.53–3.07, 95% 0.40–3.81; median 1.28.
  - 95% component intervals: junior −0.026 to +0.053; mid-career −0.080 to −0.015; relative −0.057
    to −0.015.
- **E2, selection.**
  - QWI: 842,112 cells; 140,158 missing; 63,769 in all-zero fixed-effect groups (no hires); 30,456
    other drops (separation; 2.29 million hires, 0.9% of non-missing hires); 607,729 used.
    Tabulation by band × exposure quintile × period is in `e2_qwi_flow.csv`.
  - Alaska and Michigan have no post-period cells; they enter with pre-period cells only (861 and
    9,065 used).
  - ACS: all 165 dropped cells are zero-count cells in all-zero groups; 8 zero cells are retained.
  - Full-time, full-year, non-student selection rates by band × quintile × year are in `e2_ftfy.csv`
    (juniors 0.41–0.57, mid-career 0.62–0.79; junior rates rose slightly in every quintile over time).
- **E3, timing (CR1, reference 2019).**
  - ACS employment, 2015–2018: −0.010 to −0.003; 2021 −0.023; 2022 −0.024; 2023 −0.031; 2024 −0.055.
    The gap was already visible in 2021–2022.
  - QWI hiring: 2015 −0.065 rising to 2018 −0.019; 2020–2022 −0.007 to −0.010; 2023 −0.015;
    2024 −0.023; 2025 −0.031.
  - 2019-baseline pooled: employment −0.043 (90% −0.057 to −0.029); hiring −0.028 (90% −0.068 to
    +0.011).
- **Presentation corrections.**
  - The H2/H3 placebo-date label in the robustness figures now reads 2010–13 (H1 keeps 2010Q1–14Q4),
    as in config `acs_placebo` / `qwi_placebo`.
  - The figure label for H3 is "detected; smaller than Δ".
  - The MDE caption is specific (S2 1.48 × Δ; S1 about 1–2.3 × Δ).
  - The timing figure is new: `figures/timing`.

## 2026-11-12: The paper v6 built (author's v6 brief; v5 critiques filed)

- **Critiques** filed unchanged as `missing_juniors/paper/critiques/v5_main.md`,
  `v5_supplement.md` and `v5_popsci.md`.
- **Exploratory analyses** E1–E3 as specified and reported above, run from the pinned raw view. The
  paper and supplement now carry:
  - the reconciliation table;
  - the ratio diagnostics and 95% component intervals;
  - the QWI drop classification and the ACS zero/drop overlap;
  - the pay-sample selection rates;
  - the yearly timing figure (`figures/timing`) and the 2019-baseline estimates.
  All are labelled post-freeze and exploratory.
- **Fixes to errors and inconsistencies** (no frozen number changed):
  - The hiring rate and base estimates are now called separate PPML fits, not a split, with their
    samples (583,153 and 683,695 cells) and the statement that they sum to −0.008, not +0.008.
  - The placebo window labels are harmonised (ACS 2010–13; QWI 2010Q1–14Q4).
  - MDE wording separates simulated precision (S2 1.48 × Δ; S1 about 1–2.3 × Δ) from achieved
    precision.
  - "No q < 0.10" is limited to the QWI rows.
  - Employment-weighted standardisation is stated in the main exposure definition.
  - Table 4 uses exact wording ("same sign", "not harmonised").
  - The future-look rule is stated per family. Our reading of the plan's "0.025 (BH inside)" is a BH
    target of 0.025 at each look, the same at both looks; the author may want to confirm this.
  - S4 lists all five alternative measures and says the ±0.03 statement is about point estimates.
  - Table S7 shows p < 1e-15 (stored as 0, underflow).
  - Figure S3 uses the combined wording "detected; smaller than Δ".
  - Table S9 gives firm-age and firm-size ranges (LEHD labels).
  - The duplicate family membership in Tables S8/S9 is explained.
  - S3 defines its bins in place.
- **Overclaims and tone:**
  - The decomposition is called a separate descriptive estimand, with the critique's concluding
    formulation used.
  - The levels caption carries the foregone-growth sentence and says the data are repeated
    cross-sections.
  - The job and pay equivalents are rounded (about 170,000; about $6 billion), given with their formula
    in a new Appendix B, and removed from the main findings and the popsci.
  - The S8 scenario is now a short archival record, its ranges labelled as input intervals, figure
    dropped.
  - The 90% coverage (0.868–0.884 employment, 500 replications, MC SE 0.013; 0.865–0.905 hiring, 200
    replications, SE 0.021) is reported, and the 90% intervals are called nominal.
  - Plotted interval methods are labelled, and "excluded zero exactly when p < 0.05" is tied to the
    95% interval.
- **Supplement documentation:**
  - S1 documents status flags against values; the multi-code and omitted industries; staffing-share
    renormalisation and the coverage at each mapping stage; whole-record occupation assignment;
    civilian status codes; and the full CPS construction.
  - A new manifest (`paper/manifest_v6.json`, from `make_manifest.py`) with full sha256, scripts,
    status and commands; the crash history is shortened.
- **Popsci:**
  - The critique's replacement opening and the five-part structure.
  - The illustrative 100/104 vs 100/115 example, marked illustrative, and the foregone-growth caveat.
  - The decomposition's status (added after the initial analysis), plus a short methods note.
  - The threshold described as chosen for this analysis.
  - The levels chart swapped to absolute index levels; Figure 2 interval methods specified.
  - Age bands corrected (Tucker 22–24, Wu 22–34); "new data alone" and "hiring first" removed; the
    job equivalent dropped; no orphan page. Title kept.
- **Not run:** fresh-seed validation (author decision).
- **PDFs:** missing_juniors_v6.pdf (23 pp), _v6_supplement.pdf (15 pp),
  _v6_popsci.pdf (4 pp).

## 2026-11-12: The paper, future hiring looks use a Benjamini–Hochberg target of 0.025 (author decision)

The author confirmed option (a). At each of the two future hiring looks (QWI and J2J data through
2026Q4 and 2027Q4), the secondary family (hiring, software employment, job-to-job) is tested by
Benjamini–Hochberg at a 0.025 target inside the look. The target is the same at both looks and lower
than the frozen run's 10%. This is the reading of the plan's "0.025 per look (BH inside)". The
conclusion's future-look rule says so; the v6 PDFs (main and supplement) are rebuilt in place, since
the author has not yet reviewed v6.

## 2026-11-12: The paper v7, exploratory analyses specified (before running)

The author approved these on 2026-11-12, from the v6 critique (filed as
`missing_juniors/paper/critiques/v6_main.md`). They are post-freeze and exploratory: no
label, outside every frozen family. They run on core 6 from this worktree's pinned `data/raw` view,
with the same frozen code paths as E1–E3. Script: `analysis/exploratory_v6.py`, new stages `e4inc` and
`e4bal`; outputs in `analysis/exploratory_v6/`.

- **N1. Post-2022 increment.** From the E3 yearly regressions (same samples, effects and CR1
  covariance):
  - Employment (ACS 2015–2019, 2021–2024, reference 2019): the contrast ½(β2023 + β2024) − β2022,
    plus β2023 − β2022 and β2024 − β2022.
  - Hiring (QWI 2015–2025, reference 2019): ⅓(β2023 + β2024 + β2025) − β2022, plus each year minus
    2022.
  - For each contrast: estimate, standard error from the linear combination of the CR1 covariance,
    90% and 95% normal intervals, and p.
  - It is read as how much the gradient moved after 2022, not as an AI effect.
- **N2. Support sensitivity (hiring, QWI).** Main H1 equation (frozen windows and effects, CR1 by
  unit):
  - (a) dropping Alaska and Michigan, which have no post-period quarters;
  - (b) additionally keeping only state × unit pairs with at least one non-missing cell for each band
    in both the pre and the post period (balanced state-and-time support).
  - For each: estimate, se, 90%/95% intervals and p, plus cells used.
- **N2 coverage summaries.**
  - QWI: shares of unavailable (missing) cells and of estimator drops (all-zero fixed-effect groups;
    separation or other) by exposure quintile × band × period, from the E2 classification.
  - ACS: the same for zero-count and dropped cells.
- **Not run.** Fresh-seed validation stays dropped (author decision). The civilian-only employment
  rate is already in the deviation-2 audit output, so it needs no new run.

## 2026-11-12: The paper v7 exploratory results (N1, N2; post-freeze, no labels)

- **N1, post-2022 increment (CR1 linear combinations).**
  - Employment: ½(2023 + 2024) − 2022 = −0.019 (95% −0.033 to −0.004, p 0.010); 2023 − 2022 = −0.007
    (95% −0.022 to +0.008); 2024 − 2022 = −0.031 (95% −0.048 to −0.013).
  - Hiring: ⅓(2023 + 2024 + 2025) − 2022 = −0.016 (95% −0.036 to +0.005, p 0.14); per year −0.008,
    −0.015, −0.024, each interval including zero.
- **N2, support sensitivity (hiring).** Dropping Alaska and Michigan, and further restricting to state
  × unit pairs with data for both bands in both periods (12,089 of 12,642 pairs), leaves the estimate
  at +0.0079 (90% −0.050 to +0.065, CR1). It is identical to the frozen CR1 fit, because cells without
  post-period data are absorbed by the state × unit × quarter effects and carry no identifying
  contrast.
- **N2, coverage.**
  - QWI coverage by quintile × band × period is from E2 (`e2_qwi_flow.csv`).
  - ACS (`e4_acs_coverage.csv`): zero-count cells and drops are concentrated in the least exposed
    quintiles and are the same cells, with near-identical counts for both bands and both periods.

## 2026-11-12: The paper v7 built (author's v7 brief; v6 critique filed)

- **Results (N1, N2):** logged in the entry above. The post-2022 employment increment is −0.019 (95%
  −0.033 to −0.004), mostly in 2024. The hiring increment is −0.016 (95% −0.036 to +0.005). The
  balanced-support hiring estimate is identical to the frozen CR1 fit.
- **Errors fixed.**
  - The planned-but-uncomputed item is now named as the preregistered *quarterly* QWI event study
    with 2022Q2–Q4; the yearly timing is a distinct post-freeze analysis.
  - Table 3's "rate not measured" now says that no time path of the hiring rate was estimated (our
    rate fit is one pooled coefficient).
  - Figure 2's note gives the sample per panel (475 / 455), and its caption qualifies "grew more" as
    the overall gradient (Q2 is the exception).
  - The prior-work timing row reads "flat during 2015–2019, gap present by 2021–2022".
  - A civilian-only companion rate is given (76.5% in 2019, 76.7% in 2024), with the definitions
    explained.
  - The CPS estimator, sample, weights, inference and the missing October 2025 are summarised, with
    a pointer to S1.
  - Future looks: outcome years are separated from release triggers, and the error criteria are
    stated (confirmatory FWER by Holm within a look and Bonferroni across looks; secondary FDR by
    BH at 0.025 per look).
  - "Bhatta (2026) finds"; the Audoly and Rodgers dates are standardised.
- **Structure and claims.**
  - The abstract is built on the critique's opening, with the exploratory decomposition (+0.009 /
    −0.045 / −0.036, not of the frozen estimate) and the 2021–2022 timing.
  - The title answers the question in accounting terms: "Fewer juniors, or more mid-career workers?
    In accounting terms, mostly more mid-career workers", with "Entry-level employment, pay and hiring
    in AI-exposed US occupations, 2015–2025" as the subtitle.
  - There is now an estimand statement and an analysis-status table.
  - The timing figure sits beside the frozen event study ("already present by 2021", with the
    increment).
  - A decomposition table across weightings shows the junior slope, mid-career slope, signed
    contribution and relative slope. "Larger component" is called a point-estimate statement, and the
    95% share interval 0.40–3.81 includes shares below one-half.
  - The 95% test-of-record interval is the main employment interval; the employment/hiring simulation
    evidence is separated from CR3 pay. The planted pre-trend (linear, Δ per year) is explained
    against slow drifts.
  - The pay section is retitled "Relative earnings rose slightly among selected employed juniors";
    the telework-adjusted +0.003 crosses zero; a main-text selection table is added; the selection of
    stronger workers stays a hypothesis.
  - A hiring baseline-sensitivity panel shows frozen, 2019-baseline, increment and balanced-support
    estimates.
  - Comparisons are worded "of a similar order under an approximate conversion". Table 4 is trimmed
    to six contrasts and the rest moved to supplement S10.
  - The job and pay translations moved to the archival supplement as benchmark-equivalent quantities
    with coefficient-only uncertainty.
  - Provenance and loader history moved to S12; Tables 1–2 enlarged; main figures use 90/95% only.
- **Popsci:** the opening matches the new abstract and timing (the gap was already present in
  2021–22, plus the post-2022 widening).
- **Not run:** fresh-seed validation (author decision).
- **PDFs:** missing_juniors_v7.pdf (17 pp), _v7_supplement.pdf (18 pp), _v7_popsci.pdf (4 pp).

## 2026-11-16: The paper v8 built (pipeline framing; author's v8 brief, no new analysis)

- **Base:** v7 was built from a working version at 357d122c (commit 09:28:47, PDF 09:28:02 on
  2026-11-12). v8 starts from that commit, not from the later commits
  (e4af638a..59d60e3c: v7 critiques, checks C1–C4 and a text pass that reports their results). Those
  are new analysis, which this brief excludes; they stay in that working version for the author.
- **Changes (writing only):** the abstract's so-what, a new introduction paragraph, a pipeline
  paragraph in "What the answer means, and the pipeline question" and two sentences in the
  conclusion frame the existing findings around the junior-to-senior pipeline as a question the
  evidence raises, not a finding. They point to the planned senior-supply study
  (then a preregistration draft) as planned work with no results; one
  bibliography entry added. Supplement S9 (archival next-stage calculation) gets a closing
  pointer to the senior-supply study. Pop-sci: same framing in plain language (opening, sections 1, 3 and 5).
- **Unchanged:** every estimate, interval and hedge; tables, macros and figures were not regenerated.
  The M1 next-stage numbers stay archival in the supplement (author decision, v7) and are not brought
  back into the main text or pop-sci.
- **Spelling:** American spelling in the paper, supplement and pop-sci text. Text inside the figure
  PDFs (e.g. "Grey", "randomisation" in `analysis/figures/make_figures.R`) was not re-rendered.
- **PDFs:** missing_juniors_v8.pdf (18 pp), _v8_supplement.pdf (18 pp), _v8_popsci.pdf (4 pp).
## 2026-11-12: The paper v8, checks specified (before running; held for the coordinator's go)

The author's v8 brief (2026-11-12) follows the v7 critiques, filed as
`missing_juniors/paper/critiques/v7_{main,popsci,supplement}.md`. The Bessen-test study's GPU model is
loaded, so only light CPU work may run now. The three checks below are specified now and held until
the coordinator gives the go; they will run on core 6 from the pinned raw view. All are post-freeze
and exploratory, with no labels.

- **C1. Dominance contrast.** Define D = (−b_S) − b_J: the signed mid-career contribution minus the
  junior slope. D < 0 means the mid-career contribution is the more negative of the two, i.e. the
  mid-career side carries more of the junior-minus-mid-career gradient. Report D's point estimate,
  its 90% and 95% percentile intervals, and the share of draws with D < 0, over the same 999
  occupation pairs-bootstrap draws (seed 20261112, common weights).
  - The v5/v6 runs did not store the draws, so this check reruns the identical bootstrap. It reads
    the same ACS columns as E1; the seed and the order of operations are unchanged, so the draws are
    identical. The draws are stored this time (`exploratory_v6/e5_draws.csv`).
  - Point estimate: D = −0.045 − 0.009 = −0.055.
- **C2. CPS 2025Q4.**
  - (a) Months observed per quarter, and the divisor used: the frozen code divides every quarter's
    weighted sum by 3; 2025Q4 has two observed months, because October 2025 was not collected.
  - (b) The S3 employment PPML (frozen specification, CR1) excluding 2025Q4.
  - (c) The same with each quarter's sum divided by its number of observed months.
  - (d) Entries: November 2025 has no link, because there is no October record, so 2025Q4 entries
    come from December only. Report the entry counts per quarter and the entries estimate excluding
    2025Q4.
  - If (b) or (c) moves the pooled employment estimate by more than 0.001, the frozen divisor is
    logged as a reporting issue (deviation 3), with old and new values side by side; the frozen
    number stays in the record.
- **C3. Timing contrasts with the test-of-record inference.** In the E3 yearly ACS regression, compute
  ½(β2023 + β2024) − β2022 and β2024 − β2022 with the restricted wild score bootstrap: Webb weights,
  999 draws, clusters = occupations, the frozen `score_wild` machinery, the p-value of contrast = 0,
  and 95% intervals by inverting that test as in D-A. Report these beside the CR1 values. The hiring
  contrast is not run (the QWI test-of-record fit is too heavy for the current memory budget); its
  CR1 value stays labelled as such.
- **Not run (limitations in the text):** composition by single year of age, education and nativity;
  excluded-industry coverage; a crosswalk accuracy audit; fresh-seed validation; a replicate-weight
  bootstrap of the decomposition.
- **C4 (added to the held list, same day, before running). Pay-sample restrictions separated.** For
  employed persons in the H2 sample, by band (22–25, 35–54) × exposure quintile × window (2015–2019
  pooled, 2023–2024 pooled), person-weighted, report the share meeting each restriction separately:
  35 or more usual hours; full year; class of worker 1–5; earnings above zero; not enrolled. Also
  report the share meeting all of them. Descriptive only.
- **C3 implementation note (fixed before running).** The frozen `ppml_wild_record` tests a single
  regressor with only fixed effects free. The two contrasts are therefore run as two-period-style fits
  on the yearly ACS cells, with the frozen H2 effects: (i) years 2022–2024 with Post = 2023–2024
  against 2022, for the average contrast; (ii) years 2022 and 2024, for 2024 − 2022. Each is fitted
  with the test-of-record inference and with CR1. These restricted-window versions are not identical
  to the event-study linear combinations, which keep 2015–2021 in the fit; both are reported.

## 2026-11-14: The paper v8, checks C1–C4 cleared to run (logged before running)

The coordinator gave the go on 2026-11-14 (GPU run over). C1–C4 run as specified on 2026-11-12, with
these implementation details fixed now, before any of them runs:

- **Cores and data.** Cores 7, 8 and 9 only (C1 on 7, C2 on 8, C3 then C4 on 9), one thread each,
  from the pinned raw view; the runs stop if MemAvailable falls below 40 GB. No GPU.
- **C1.** The draws are the E1 draws (same seed 20261112, same 455 occupations, same
  `rng.integers` call per draw), so the earlier junior, mid-career and share intervals must reproduce
  exactly; this is checked before D is reported.
- **C2, departure from the frozen plan (reporting only).** The frozen S3 code divides every quarter's
  weighted employment sum by 3, including 2025Q4, which has two collected months. Variant (c) divides
  each quarter's sum by its number of collected months. Because S3 has age × quarter and occupation ×
  quarter fixed effects, a divisor common to all cells in a quarter is absorbed by those effects, so
  (c) is expected to leave the PPML estimate unchanged up to solver tolerance; it is run anyway and
  reported beside the frozen value. Variant (b) drops 2025Q4 from both the employment and the entries
  fits. The frozen S3 values are first reproduced from the same code (β = −0.0631 employment,
  −0.0214 entries); if they do not reproduce, the variants are not interpreted. The frozen record is
  not changed either way; results are shown both ways (frozen and variant).
- **C3.** The wild draws use the frozen stream convention `_rng(c, key, "wild")` with new keys
  `"c3_avg"` and `"c3_2024"` (seed 20261105, B = 999, Webb, clusters = occupations), the frozen
  `wild_record` function, and inverted 90/95% intervals. CR1 is reported beside each.
- **C4.** Restriction flags are computed from the same variables and thresholds as the frozen FTFY
  flag (`prereg.yaml` acs keys); the all-restrictions share must equal the E2 FTFY share.

## 2026-11-14: The paper v8, checks C1–C4 results (post-freeze, exploratory, no labels)

Run 2026-11-14 on cores 7–9 from the pinned raw view (`exploratory_v6.py c1|c2|c3|c4`), 80 s of wall time
in all. Outputs are in `missing_juniors/analysis/exploratory_v6/` (`c1_dominance.json`,
`e5_draws.csv`, `c2_cps.json`, `c3_timing_record.json`, `c4_restrictions.csv`). The frozen record is
unchanged.

- **C1.** The E1 draws reproduce exactly (junior, mid-career and share 95% intervals identical).
  D = (−b_S) − b_J = −0.0548; 90% [−0.115, −0.003]; 95% [−0.129, +0.007]; D < 0 in 95.4% of the 999
  draws.
- **C2.** The frozen S3 values reproduce (employment β −0.06308, entries −0.02141). 2025Q4 is the only
  quarter in the window with fewer than 3 collected months (2); the frozen code divides it by 3.
  Employment, frozen ÷3: −0.0631 [95% −0.095, −0.031], n 32,339. Excluding 2025Q4: −0.0623
  [−0.095, −0.030], n 31,436. Observed-month divisor: −0.0635 [−0.095, −0.032]. Both shifts are under
  0.001 (+0.0008 and −0.0004), so deviation 3 is not triggered. Correction to the 2026-11-14
  expectation: a divisor applied to a single quarter is *not* absorbed by the fixed effects in PPML,
  because the score is linear in the outcome and rescaling one quarter reweights it; only a divisor
  common to every quarter is absorbed (checked: all quarters ×2 leaves β unchanged to 1e-15). Entries:
  2025Q4 entries come from December only (329 linked records, against 1,051–1,438 in other quarters);
  frozen −0.0214 [−0.087, +0.044]; excluding 2025Q4 −0.0245 [−0.090, +0.041].
- **C3.** Restricted-window two-period fits, test of record beside CR1.
  (i) 2023–24 vs 2022 (years 2022–2024): β −0.0200; CR1 95% [−0.0347, −0.0053], p 0.0075; test of
  record p 0.005, 90% [−0.0324, −0.0064], 95% [−0.0343, −0.0038].
  (ii) 2024 vs 2022 (years 2022, 2024): β −0.0318; CR1 95% [−0.0497, −0.0138], p 0.0005; test of record
  p 0.001 (the smallest attainable with B = 999), 90% [−0.0470, −0.0156], 95% [−0.0501, −0.0131].
  No interval endpoint hit the search edge. The event-study contrasts (CR1, 2015–2024 fit) for
  comparison: −0.0190 [−0.0335, −0.0045] and −0.0307 [−0.0483, −0.0131].
- **C4.** Person-weighted shares of employed 22–25 / 35–54 (all quintiles) in 2015–2019 → 2023–2024:
  35+ hours 0.708→0.732 / 0.866→0.870; full year 0.747→0.780 / 0.879→0.896; wage and salary class
  0.969→0.956 / 0.893→0.889; earnings > 0 0.980→0.975 / 0.942→0.943; not enrolled 0.757→0.785 /
  0.961→0.960; all restrictions 0.482→0.512 / 0.695→0.705. The young all-restrictions share rose in
  every quintile (+1.7 to +4.9 points, largest in quintile 4); hours, full year and not-enrolled drive
  it. The all-restrictions flag is the frozen FTFY flag itself.

## 2026-11-16: The paper v9, checks V9-C1 to V9-C8 specified (before running; post-freeze, exploratory)

The author approved the v9 brief on 2026-11-16 after the three v8 critiques (filed as
`missing_juniors/paper/critiques/v8_{main,popsci,supplement}.md`). The v8 text was first
merged with that working version (v7 critiques, the 2026-11-12 text pass, and the v8 checks C1–C4 of 2026-11-14 with
their results above). The checks below are called V9-C1 to V9-C8 to keep them apart from those. All
are **post-freeze and exploratory**: none gets a label, none enters a frozen family, the frozen record
(`findings.yaml`, sha256 ec776f52…28b1) is not changed, and every result is reported whatever it
shows. No method, sample or wording rule is chosen from these results. Everything here is fixed now,
before any of it runs.

- **Run conditions.** Cores 7, 8 and 9 only (taskset), one thread each, and only after the room-to-cut study's
  audit has ended (no audit process running). Data from the pinned raw view of `<worktree>`
  (the view of the frozen run); outputs in `missing_juniors/analysis/exploratory_v9/`. Every
  job stops if MemAvailable falls below 40 GB (the frozen watchdog). No GPU. Any speedup must leave
  results bit-identical.
- **V9-C1. Majority contrast.** The mid-career share of a negative relative slope exceeds one-half
  exactly when b_S + b_J > 0 (b_S the mid-career growth slope, b_J the junior slope; common weights,
  455 occupations). Point estimate and 90/95% percentile intervals, and the share of draws with
  b_S + b_J > 0, from the **stored** draws `exploratory_v6/e5_draws.csv` (999 occupation
  pairs-bootstrap draws, seed 20261112, regenerated on 2026-11-14 and checked to reproduce the E1
  intervals exactly). This is −D of the v8 check C1, so its numbers are fixed by that file; the
  proportion of draws is not a posterior probability.
- **V9-C2. Validation of the frozen inference on fresh seeds, and stress designs.** The frozen
  procedures, unchanged: employment and hiring, the restricted wild score bootstrap test of record
  (`ppml_wild_record`, Webb, B = 999, clusters = units, inverted 90/95% intervals) with CR1 beside it;
  pay, CR3 by occupation with t(473). Layouts and outcomes from the frozen real-layout generators
  (`realdry.RealACS`, `RealH1`; `sim` parameters unchanged) with a **new seed, 20261116**, so
  both the layout's nuisance draws and the outcomes are new (the selection runs used 4800).
  - Fresh-seed replications of the selection designs: employment at β = 0 and β = +Δ (0.045), 1,000
    replications each; pay at β = 0 and +Δ (0.03), 1,000 each; hiring at β = 0 with φ = 3 (the cell
    with the lowest 90% coverage at selection), 200 replications.
  - Stress designs for employment (β = 0, 500 replications each): **(a) serial dependence within
    occupation**, the unabsorbed occupation × band × year shock follows an AR(1) with ρ = 0.6 over
    the seven sampled years (marginal sd 0.085 unchanged); **(b) dependence across occupations**, (a)'s
    i.i.d. shock plus a major-group × band × year shock with sd 0.04, which occupation clusters do not
    capture; **(c) sparse cells**, the sampling fraction cut to a quarter (0.0025); **(d, e) modest
    gradual pre-trends**, a linear junior × exposure trend of 0.0045 and 0.009 log points per year
    (0.1Δ and 0.2Δ) continuing through the post years, for which the frozen pooled contrast is shifted
    by 6.5 × the slope (0.029 and 0.059) relative to a no-trend design. For (d, e) we report the rate
    at which the test of record rejects β = 0, the mean estimate, and the rejection rate of the frozen
    bootstrap-calibrated joint pre-trend test (event study with reference 2019, `score_wild_wald`,
    B = 999). Pay stress: (a)'s AR(1) on the occupation × band × year wage shock, β = 0, 500
    replications.
  - Reported per cell: rejection rate at 5%, 95% and 90% coverage (of the planted β; for (d, e) of
    β = 0 and of the trend-shifted value), mean bias, mean interval width over CR1 width, each with a
    Wilson 95% Monte Carlo interval. No pass/fail band is applied and no method changes with the
    result.
  - **Compute estimate (made before running, from the stored per-replication times on a fast core):**
    employment test of record about 6 s per replication, pay 1.2 s, hiring about 70 s. Employment
    2 × 1,000 + 5 × 500 = 4,500 replications ≈ 27,000 s (plus the pre-trend tests, small); pay
    2,500 ≈ 3,000 s plus set-up; hiring 200 ≈ 14,000 s. About 44,000 core-seconds ≈ 12.3 core-hours,
    about 4.2 h of wall time on three cores (hiring alone on one core). Peak memory about 12 GB per
    job (pay).
- **V9-C3. CPS linkage rates.** Among person-months in the S3 windows whose rotation (MISH 1–3, 5–7)
  schedules them for the next month and whose next month was collected, the share found in the
  next month by CPSIDP, weighted (WTFINL) and unweighted, by band (22–25; 35–53, so that ageing out of
  the 22–54 extract is not counted as attrition), exposure quintile of the current occupation (and a
  no-occupation group), period (pre, post) and MISH. Then the S3 entries PPML re-fitted with each
  linked entry weighted by the inverse of its band × quintile × period linkage rate (an attrition
  sensitivity; CR1). Also the observed-month normalization of the v8 check C2 is shown in a CPS table.
- **V9-C4. Crosswalk and coverage.** (a) **Coarser occupations:** OCC2010 cells merged to SOC minor
  groups (first four characters of the modal Census 2018 SOC pattern, the 2010 patterns where 2018 has
  none, as `occ_major`), exposure the OEWS May 2021-weighted mean of e within the group (not
  re-standardized); the H2 PPML on minor-group × band × year cells with CR1 and the test of record
  (clusters = minor groups, key "v9c4_minor"). (b) **Stable occupations:** OCC2010 cells fed by exactly
  one Census code in each of the 2010, 2012 and 2018 vintages; H2 on those cells (CR1 and test of
  record, key "v9c4_stable"). The other ("merged") cells are listed with their employment shares by
  band in 2015–2019 and 2023–2024, and the 2017→2018 log change in employment (the coding change) is
  summarized for stable and merged cells. (c) **Industry coverage:** per bridged QWI unit, the share of
  its OEWS May 2019 employment in detailed rows mapped to OCC2010 directly, by the broad-group
  fallback, and not at all; its distribution (employment-weighted); the H1 CR1 fit dropping units
  whose direct-plus-fallback coverage is below 0.9 and below 0.8 (thresholds fixed here); and the
  share of QWI new hires (22–24 and 35–54, both windows, published cells) in the industries without
  staffing weights.
- **V9-C5. Decomposition inference.** (a) The common-weight decomposition recomputed with each of
  the 80 ACS replicate weights (occupation set fixed at the 455; base weights replicated too), SDR
  standard errors for b_J, −b_S, b_rel, b_S + b_J and the share, beside the occupation-bootstrap
  standard errors. (b) A major-group cluster bootstrap: the 22 SOC major groups resampled with
  replacement, occupations kept together, 999 draws, seed 20261116; percentile intervals and the share
  of draws with b_S + b_J > 0.
- **V9-C6. Age-band contrasts.** (a) One PPML on occupation × band × year cells with bands 22–25,
  26–34, 35–54 (reference) and 55–64, a separate e × Post slope per non-reference band, effects
  occupation × band, band × year and occupation × year; CR1 by occupation; the slopes, the pairwise
  contrasts (22–25 vs 26–34, 22–25 vs 55–64, 26–34 vs 55–64) and Wald tests (CR1, F with G − 1) that
  the three slopes are zero and that they are equal. (b) The same with bands 22–25 and the four
  five-year bands 35–39, 40–44, 45–49, 50–54 (reference 35–39): the junior slope against each sub-band
  and a Wald test that the four sub-band slopes are equal.
- **V9-C7. Pay selection aligned with the windows.** For employed persons in the H3 frame (bands
  22–25 and 35–54, 2015–2019 and 2023–2024), the person-weighted share meeting the pay-sample flag and
  each restriction by occupation × band × year cell; the H3-form linear regression of that share on
  e × Post × J with occupation × band, band × year and occupation × year effects, weighted by cell
  employment (identical to the person-level weighted linear probability model), CR1 by occupation.
  The v8 check C4 pooled shares are shown beside it.
- **V9-C8. Planned quarterly hiring display.** The QWI event study of H1 (frozen cells, effects and
  CR1), quarterly, 2015Q1–2025Q4 including 2020Q1–2022Q4, reference the four quarters of 2019 (the
  frozen convention); all coefficients plotted, 2022Q1–Q4 reported. This is the preregistered
  exploratory display, computed now, after the freeze.
- **V9-C3 implementation note (fixed before running).** An entry's month-(m−1) record is not employed
  and has no occupation, so a forward rate by its band × period would be a constant within age ×
  quarter and absorbed by those effects. The inverse-linkage weight therefore uses the **backward**
  rate of the entry's own month-m record: among month-m records whose rotation had them in sample at
  m − 1 (MISH 2–4, 6–8) with m − 1 collected, the weighted share linked to an m − 1 record, by band
  × quintile of the current occupation × period. The forward rates are reported as specified.
- **Run notes (2026-11-16, while running).** The room-to-cut study's audit ended at 10:53; the checks started at
  10:56 on cores 7–9. (1) **V9-C4 code fixes.** The first `c4a` run computed the minor-group fit and
  then crashed in pyfixest on the stable-cell subset (non-contiguous effect codes); the subset is now
  built with contiguous codes, as the minor groups are. The second run found no stable cell, because
  the crosswalk stores no 2012 code where the 2010 code was kept; the 2012 vintage now counts the
  2012 code where the row has one and the unchanged 2010 code otherwise (the rule of `_occ_maps`),
  which is the specified "one code in each vintage". The minor-group result was the same in all three
  runs (to solver tolerance, 1e-12); no stable-cell result existed before the fix. (2) **Hiring
  replications** were restarted after 6 minutes as three chunks (replication i in chunk i mod 3), so
  they can share the three cores; each replication's random streams depend only on i, so the results
  are identical to a single job.

## 2026-11-16: The paper v9, checks V9-C1 to V9-C8 results (post-freeze, exploratory, no labels)

Run 2026-11-16, 10:56–12:38, on cores 7–9 from the pinned raw view (`exploratory_v9.py`,
`sims_v9.py`); about 1.7 h of wall time, less than the 4.2 h estimated (employment replications took
0.7–1.0 s, not 6 s). Outputs in `missing_juniors/analysis/exploratory_v9/`. The frozen record
is unchanged. MemAvailable stayed above 60 GB.

- **V9-C1.** From the stored draws: b_S + b_J = +0.0548; 90% [+0.003, +0.115]; 95% [−0.007, +0.129];
  positive in 95.4% of 999 draws (identical to −D of the v8 check C1).
- **V9-C2 (Wilson 95% MC intervals in `c2_sims_summary.json`).** Fresh seed 20261116. Employment test
  of record, β = 0 (R 1,000): size 0.044, 95% coverage 0.956, 90% coverage 0.895 [0.874, 0.913]; CR1
  90% coverage 0.866. β = +Δ: 95% 0.934, 90% 0.886, CR1 90% 0.847, rejection 0.991. Pay (CR3), β = 0:
  size 0.060, 95% 0.940, 90% 0.882; +Δ: 95% 0.940, 90% 0.889. Hiring, β = 0, φ = 3 (R 200): size 0.055,
  95% 0.945, 90% 0.910. Stress, employment β = 0 (R 500): AR(1) ρ = 0.6, size 0.034; major-group shock
  sd 0.04, size 0.160 and 95% coverage 0.840; sparse cells, size 0.078 and 95% coverage 0.922;
  pre-trend 0.1Δ/yr, mean estimate 0.0285, test of record rejects β = 0 in 80.2%, 95% coverage of the
  trend-shifted value 0.952, bootstrap pre-test rejects in 14.0%; pre-trend 0.2Δ/yr, mean 0.0590,
  rejects 100%, pre-test 43.4%. Pay AR(1): size 0.058.
- **V9-C3.** Forward link rates (weighted): 22–25 90.4% pre, 86.3% post; 35–53 93.9% and 89.9%;
  little variation by exposure quintile. Entries frozen −0.0214 reproduced; inverse-link weighted −0.0212.
- **V9-C4.** Minor groups (94): −0.0353, test of record p 0.071, 95% [−0.067, +0.003] (CR1 [−0.068,
  −0.003]). Stable cells (385; 90 merged cells hold 19.4% of junior and 24.4% of mid-career 2015–19
  employment): −0.0445, test of record p 0.003, 95% [−0.071, −0.013]. Industry coverage: 18 units below
  90% and 5 below 80%; dropping them +0.0079 and +0.0085 (all units +0.0079, CR1). The 25 industries
  without staffing hold 1.2% of published new hires (0.8% of junior hires).
- **V9-C5.** Replicate-weight SDR SEs: b_J 0.0039, b_S 0.0015, b_rel 0.0042, b_S + b_J 0.0042 (occupation
  bootstrap SDs 0.0199, 0.0163, 0.0110, 0.0347). Major-group bootstrap: b_S + b_J 95% [−0.051, +0.202],
  positive in 82.1%; b_rel 95% [−0.058, −0.004]; share 95% [−0.20, 12.76].
- **V9-C6.** Joint fit: 22–25 −0.040, 26–34 −0.002, 55–64 −0.034; 22–25 minus 26–34 −0.037 [−0.056,
  −0.019]; 22–25 minus 55–64 −0.006 [−0.040, +0.028]; slopes equal p 9.0e−7. Junior against sub-bands
  35–39 −0.049, 40–44 −0.042, 45–49 −0.020 [−0.048, +0.009], 50–54 −0.039; sub-band slopes equal p
  1.5e−4.
- **V9-C7.** Pay-sample share gradient −0.0038 [−0.0087, +0.0011]; hours −0.0002; full year −0.0005;
  wage and salary class −0.0039 [−0.0067, −0.0012]; earnings > 0 −0.0018; not enrolled +0.0068
  [+0.0034, +0.0102].
- **V9-C8.** Quarterly QWI event study including 2020–2022 (CR1): 2022Q1–Q4 −0.005, −0.004, −0.005,
  −0.018 (se 0.020–0.026); the path sits near its 2019 level through 2022.
- **PDFs:** missing_juniors_v9.pdf (20 pp), _v9_supplement.pdf (25 pp), _v9_popsci.pdf (4 pp).

## 2026-11-16: The paper v9.1, author decisions on v9 (logged before running)

- **(c) Major-group-clustered inference beside the headline (post-freeze, exploratory).** The frozen
  H2 PPML (same cells, effects and estimate) with clusters = the 22 SOC major groups instead of the
  475 occupations: CR1 and the restricted wild score bootstrap test of record machinery
  (`wild_record`, Webb, B = 999, key "v91_major", inverted 90/95% intervals). For b_S + b_J the
  major-group bootstrap of V9-C5 (seed 20261116) is reported. The frozen occupation-clustered result
  stays the record. Script: `exploratory_v9.py c9`; core 7.
- **(b)** One hedged abstract sentence on the V9-C2 pre-trend stress result, mirrored in the main text.
- **(a)** Supplement trimmed to about 18–20 pages by cutting legacy and redundant material; every current
  result is kept.
- **Permissions.** Webb, AIOE and Autor–Dorn permissions granted 2026-11-16; the "pending permission"
  marks are removed. Webb's raw scores are never redistributed.
- **v9.1 results (c).** Major-group clusters (22): CR1 se 0.0146 (occupation CR1 0.0128); test of record
  p 0.049, 95% [−0.0641, −0.00002], 90% [−0.060, −0.006]. b_S + b_J under the major-group bootstrap (V9-C5):
  95% [−0.051, +0.202]. PDFs v9.1: main 20 pp, supplement 20 pp (cut: two redundant robustness figures, the
  software placebo figure, the manifest table (JSON kept), the yearly employment-rate table (JSON kept),
  log-warning note, the design-search check list (in main Appendix A), table of contents), pop-sci 4 pp.

## 2026-11-17: The paper v9.2, post-freeze checks after the v9.1 critiques (logged before running)

Author-approved triage of the three v9.1 critiques (main, supplement, pop-sci). All checks below are exploratory and post-freeze: no label, outside every frozen family; the frozen
occupation-clustered record and the v9.1 outputs stay unchanged. Every result is reported whichever way it goes,
and none is re-run to move it. Scripts: `analysis/exploratory_v92.py` (real data) and `analysis/sims_v92.py`
(simulations), run from the pinned raw view (`<worktree>`), cores 0–1 at nice 10, single-threaded,
MemAvailable guard 40 GB. Outputs in `analysis/exploratory_v92/`.

- **V92-1 (precision fix, not a new test).** The v9.1 major-group test of record (`exploratory_v9.py c9`: frozen
  H2 PPML, clusters = 22 SOC major groups, restricted wild score bootstrap, Webb, inverted 90/95% intervals) is
  recomputed with **B = 99,999** draws, fixed here in advance, from one new stream (`A._rng` key
  "v92_major_B99999"), run once. Reported: p, its binomial Monte Carlo SE sqrt(p(1−p)/B), the inverted 90/95%
  intervals, and beside it the v9.1 B = 999 result (p 0.049, MC SE about 0.0068), which stays in the archive.
  No binary verdict: estimate, intervals and p are reported as they come. Same stage: leave-one-major-group-out
  frozen PPML (CR1 by occupation), the range of the 22 estimates (influence diagnostic).
- **V92-2 (validation of the major-group procedures under the shared-shock design).** `sims_v92.py`, seed
  20261117, the frozen generators and the V9-C2 stress generator (`sims_v9.acs_N_stress`) unchanged, real
  layout (fresh layout draw from seed 20261117). Per replication: the 22-group test of record (B = 999, the
  frozen machinery with cluster = major group) and the common-weight decomposition with a 22-group pairs bootstrap
  (999 draws; percentile intervals for b_J, b_S, b_rel and b_S + b_J). Decomposition targets: the same
  decomposition applied to the expected counts exp(base_log_N + β x) of the layout (weights from expected
  base-period counts). Cells, 500 replications each: (a) major-group shock sd 0.04, β = 0; (b) the same with
  β = −Δ (−0.045; the observed direction); (c) no major-group shock, β = 0 (do the 22-group procedures
  over-reject without shared shocks?). (d) Occupation-clustered test of record on fresh seeds at β = −Δ
  (500 replications), the negative direction that V9-C2 did not run. Failed fits, open endpoints and failed
  inversions are counted and reported; a failed replication stays in the denominator as a non-covering,
  non-rejecting draw, and its count is shown. Group sizes: the real (imbalanced) 22-group layout.
  If wall time on two contended cores exceeds about 6 h, cells (c) then (d) are cut to 250 replications,
  decided before any result is read, and reported as such.
- **V92-3 (2024 composition checks, descriptive).** ACS persons as the frozen H2 sample, with SCHL and NATIVITY.
  (i) The 2024 − 2023 increment of the yearly event study (2015–2019, 2021–2024, reference 2019), CR1 by
  occupation and by major group. (ii) The frozen pooled H2 form and the 2023, 2024 event-study coefficients and
  their increment (frozen years 2015–2019, 2023–2024) on: natives only (NATIVITY 1) and foreign-born only;
  bachelor's degree or more (SCHL ≥ 21) and less; each single year of age 22, 23, 24, 25 against 35–54.
  (iii) A standardization: each person reweighted by π(a,k,2015–19)/π(a,k,y), with k = single year of age ×
  BA+ × native within band a, so each band's national composition on these margins is held at its 2015–2019
  mix; the frozen pooled H2 form and the 2023/2024 coefficients refitted. CR1 by occupation throughout; these are
  diagnostics of where the widening sits, not tests, and a difference between subgroups is not tested.
  (iv) Crosswalk audit: per year 2015–2024, the weighted share of employed civilians aged 22–64 whose OCCP has
  no OCC2010 map (unmatched mass), and the feeding Census codes of each OCC2010 cell per vintage (CSV).
- **V92-4 (decomposition weights).** Junior-weighted decomposition (weights = juniors' base-period
  employment) with an occupation pairs bootstrap (999 draws, seed 20261117) and a major-group bootstrap
  (999 draws, seed 20261117): intervals for b_J, b_S, b_rel and b_S + b_J. The common-weight major-group
  bootstrap of V9-C5 is regenerated with its own seed (20261116), checked to reproduce the stored intervals,
  and its draws stored, to report how often b_rel ≥ 0 and |b_rel| < 0.01 (the ratio-share denominator) and to
  draw the joint (b_J, b_S) plot.
- **Text and figures** (no new estimates): reframing around the relative age gradient; the headline shown
  under occupation and major-group inference in one figure; the frozen employment event-study panel moved to the
  supplement; S16 split into calibration and stress tables with separate coverage targets; a bootstrap algorithm
  box; crosswalk and CPS-linkage documentation; pop-sci revised.
- **V92-2 run note (2026-11-17 20:04, before any simulation result was read).** At about 22 s per replication on
  the two contended cores (the CGE-model run also holds cores 0–1), 2,000 replications would take about 6 h, so the
  pre-set rule applied: cells (c) and (d) cut to 250 replications. Cells (a) and (b) keep 500, each split in two
  chunks (even/odd replications) over cores 0 and 1. The first 10 replications of the aborted launch were
  discarded unread.
- **v9.2 results (reported as they came; nothing re-run).**
  - *V92-1.* Major-group test of record, B = 99,999: p 0.047 (MC SE 0.0007; MC 95% 0.046–0.049), 95%
    [−0.0644, −0.0005], 90% [−0.060, −0.007], 17 fits, no open endpoint. v9.1 B = 999: p 0.049 (MC SE 0.0068).
    Borderline either way. Leave one major group out (CR1 by occupation): −0.043 to −0.025.
  - *V92-2.* Shared shock, β = 0: 22-cluster test of record size 0.052 [0.036, 0.075], 95% coverage 0.948;
    β = −Δ: coverage 0.948, power 0.824; no shared shock (250 reps): size 0.068 [0.043, 0.106], coverage 0.932.
    22-cluster CR1 liberal (size 0.118, 0.116). Major-group bootstrap of the split, 95% coverage: b_rel 0.922 /
    0.928 / 0.912 (somewhat low), b_S + b_J 0.962 / 0.950 / 0.956, b_J 0.930 / 0.932 / 0.936. Occupation test of
    record at β = −Δ (250 reps): 95% coverage 0.928, 90% 0.888. No failed fit, no open endpoint.
  - *V92-3.* 2024 − 2023 step −0.023 (95% [−0.039, −0.008] occupation CR1; [−0.046, −0.001] major-group CR1).
    Natives: pooled −0.035, step −0.021 [−0.038, −0.004]; foreign-born −0.102, step −0.046; BA+ −0.009, step −0.010
    [−0.041, +0.021]; less than BA −0.045, step −0.019; ages 22/23/24/25 pooled −0.068/−0.047/−0.029/−0.009, steps
    −0.022/−0.028/−0.039/−0.006. Standardized (age × BA × nativity at 2015–19 mix): pooled −0.037 [−0.062, −0.012],
    step −0.017 [−0.032, −0.003]. Unmatched occupation-code mass 0.00% every year 2015–2024.
  - *V92-4.* Junior weights: b_J −0.007 (occ 95% [−0.044, +0.038]; major [−0.060, +0.087]), b_rel −0.039
    ([−0.063, −0.010]; [−0.061, −0.006]), b_S + b_J +0.026 ([−0.034, +0.092]; [−0.063, +0.188]). Common-weight major
    bootstrap reproduces V9-C5 exactly; b_rel ≥ 0 in 1.0% of its draws, |b_rel| < 0.01 in 6.1%. Corr(b_J, b_S):
    0.83 (occupations), 0.93 (major groups).
  - *Text item.* Employment-weighted top-minus-bottom quintile separation of the primary score: 2.77 sd
    (arithmetic on exposure, no outcome).
- **Self-audit of the new rules.** (1) Failed replications count as non-rejecting, non-covering: none occurred
  (0 of 1,500), so the rule did not bind. (2) The 6 h cut rule bound once, before any result was read (logged).
  (3) Standardization weights: a composition cell absent from 2015–19 gets weight 0 (0 persons affected); a cell
  absent in a year contributes nothing; no division by zero. (4) Decomposition targets use expected counts, all
  positive, so the target keeps every occupation the replication keeps. (5) Major-group pairs bootstrap: a draw
  with no exposure variation (all from one group) would be dropped from the quantiles; probability ~22^−21, none
  seen. (6) B = 99,999 run once from one stream; no seed shopping possible from the log.
- **PDFs v9.2:** main 22 pp, supplement 27 pp, pop-sci 4 pp.
## 2026-11-18: The paper v9.3, the supplement cut to about 20 pages (author approved)

Cut, not moved: nothing goes into the main paper, whose text is unchanged except the version line. The
supplement goes from 27 to 21 pages. Every cut result stays reported, as a one-line summary with the path to
its stored output:
- Tables replaced by summaries and paths: ACS zero-cell coverage (`exploratory_v6/e4_acs_coverage.csv`); pay-sample
  shares by year (`exploratory_v6/e2_ftfy.csv`; the window averages are in the main text); normalized levels by
  quintile (`exploratory_v6/e1_levels.csv`; plotted in the main text); CPS forward and backward link rates
  (`exploratory_v9/c3_linkage.csv`, `c3_backward_linkage.csv`; ranges stated); the top-20 merged crosswalk cells
  (`exploratory_v9/c4_crosswalk_cells.csv`); the result-record hashes (`paper/manifest_v6.json`, which already
  held them); the archival next-stage table (`paper/tables/supp_m1.tex`, totals stated).
- Figures replaced by paths: the frozen event studies (`figures/es_h2_h3.pdf`, pre-test p values stated) and
  the joint bootstrap draws (`figures/decomp_joint.pdf`, correlations stated).
- Duplicated or narrative text removed: the opening summary (restates the abstract), the simulation-bootstrap
  paragraph (the algorithm box has it), merged-cell sentences repeated from S14, the long-form annex (kept as two
  paragraphs with every number), version and approval narration, a long run of AKM caveats condensed (each kept).
- Kept in full: data construction, sample flow, the frozen estimates, the decomposition, every robustness and
  heterogeneity table, prior work, the bootstrap box, the design search, all post-freeze checks with their
  simulation tables, the run, the wording gate and both deviations.
- Layout: section-level float barriers replaced by barriers before the post-freeze, run and annex sections; the
  bibliography is set in footnote size. No number changes.

## 2026-11-18: The paper v9.4, post-result checks after the v9.3 critiques (logged before computing)

The author approved the fix list for the three v9.3 critiques (main, supplement, pop-sci) on 2026-11-18. Every check below comes after the results. Each is exploratory: it has no
label and sits outside every frozen family. The frozen record and every earlier output stay unchanged. Every
result is reported whichever way it goes, and nothing is re-run to move it. Script:
`analysis/exploratory_v94.py`, stages m1 to m6. It runs from the pinned raw view (`<worktree>`,
`PYTHONPATH=src`), single-threaded at nice 10, on one core among 15–19 and only when that core is free (other studies'
runs are never preempted), with the 40 GB MemAvailable guard. Outputs go to `analysis/exploratory_v94/`.

- **V94-1 (influence and score concentration, major groups).** Frozen H2 cells and PPML. Score contributions
  S_g of the 22 SOC major groups at the restricted fit b0 = 0 (the statistic of the major-group test of record,
  frozen machinery). For each group: its share of sum S_g², its sign, its number of occupations, and its
  leave-one-group-out estimate (from the stored `exploratory_v92/k1_major_stable.json`, no refit). Kish
  effective number of clusters (sum S_g²)² / sum S_g⁴, the same for the 475 occupation clusters, and the share
  of the three largest groups. Descriptive; no test.
- **V94-2 (timing contrasts under the major-group test of record).** The frozen test-of-record machinery
  (`A.wild_record`, restricted wild score bootstrap, Webb weights, inverted 90/95% intervals) with clusters =
  22 major groups and **B = 99,999** (as V92-1), fitted on the contrast's own years so that the pooled
  regressor is the contrast. (a) 2024 − 2023: years 2023–2024, post from 2024. (b) The mean of 2023–24 minus
  2022: years 2022–2024, post from 2023. (c) 2024 − 2022: years 2022 and 2024. Streams `v94_mg_a`, `v94_mg_b`
  and `v94_mg_c`. For (a), also the occupation-clustered test of record with B = 999 (stream `v94_occ_a`),
  the frozen setting (as `exploratory_v6 c3` did for (b) and (c)). Path-level evidence: a simultaneous 95% sup-t
  band for the yearly all-years path (2015–2024 against 2019), from the CR1 covariance by occupation and by
  major group, 200,000 multivariate normal draws (seed 20261118). Reported beside the pointwise intervals.
- **V94-3 (occupation-concordance audit).** The 20 occupations with the largest share of the identifying
  variation v_o = w_o (e_o − ē_w)², with w_o both bands' 2015–2019 mean employment (the common decomposition
  weights). For each: OCC2010 cell, the Census codes and titles that feed it in the 2010/2012 and 2018
  vintages, a merged flag, exposure, its share of employment and of v, and the 2017-to-2018 log change in
  employment (both bands) beside the median for the other cells. I read the titles for conceptual continuity and
  report each cell as same concept, renamed, split/merged, or unclear, with the rule stated in the table note.
  Coverage: the cumulative shares of employment and of v covered by the 20. Machine-readable full mapping:
  the existing `exploratory_v92/k3_crosswalk_vintages.csv` plus a titles CSV.
- **V94-4 (pre-2020 exposure weights).** The primary score (eloundou_human_beta) re-aggregated from SOC to
  OCC2010 and re-standardized with OEWS **May 2019** national employment (`oews_2019_ind`,
  `national_owner_M2019_dl.xlsx`: detailed occupations, private (own_code 5) plus all government (123), with
  suppressed cells counted as zero), through the same builder functions (`juniors.build.exposure.to_occ2010`,
  `occ2010_employment`). Reported: the correlation and the largest differences against the May 2021 score; the
  frozen H2 PPML with this score (CR1 by occupation and by major group); and the occupation test of record
  (B = 999, stream `v94_w2019`). Industry exposure and hiring are not refitted.
- **V94-5 (survey-design uncertainty for the absolute-level display).** For each band and exposure quintile
  (all 475 occupations, frozen quintile bins), the 2023–24 index (2015–19 = 100) with successive-difference
  standard errors from the 80 ACS replicate weights (SE = sqrt(4/80 · sum (θ_r − θ)²)), and the same for the
  junior-minus-mid-career index difference. These intervals are labeled survey-sampling uncertainty of the counts,
  with occupations and their shocks held fixed. They are not the occupation-bootstrap concept.
- **V94-6 (ACS and CPS over a common window).** The CPS pooled gradient (frozen CPS construction and PPML,
  `A._cps_ppml`) with post = 2023Q1–2024Q4 only (pre 2015Q1–2019Q4), bands 22–25 and 35–54, the same 475 OCC2010
  cells and exposure score, CR1 by occupation and by major group, beside the ACS frozen pooled estimate (2023–24)
  with the same two CR1 calculations. The yearly 2023 and 2024 values: the ACS all-years event study and the
  CPS quarterly event study's yearly means. The difference between the surveys is not tested; a disagreement
  is reported as unresolved.
- **Declined (author, 2026-11-18):** occupation-level composition reweighting (a large new project; listed as
  a limitation). Not run, and listed as limitations: a wide-grid inversion diagnostic, more shared-shock
  magnitudes and cross-group dependence designs, CPS effective sample sizes and rotation sensitivities, and a
  combined uncertainty design.
- **Text (no new estimates):** an inference hierarchy (originally specified against preferred substantive
  assessment, with both intervals given equal prominence); a status legend in place of the status table; three
  findings; softer headings; corrected composition wording; a condensed pipeline section; the corrections listed
  in the critiques (smallest positive attainable p, placebo draws computed but not retained, HirN/HirA, figure
  reference, hash pointer, d = λΔ, single-code cells); and pop-sci items.

## 2026-11-20: The paper v9.4, fixes to checks V94-4 and V94-5 (logged before rerunning)

V94-1 to V94-3 and V94-6 ran and are reported unchanged. V94-4 and V94-5 stopped with errors before producing any
estimate. Both fixes are bugs, not design changes. Both checks stay exploratory, and both results are reported
whichever way they go.

- **V94-4 (ZeroDivisionError in `exposure.aggregate`'s `cell()`).** The script read the May 2019 OEWS file with
  suppressed employment ("**") set to **zero**, as the 2026-11-18 entry said. Two OCC2010 cells, 8920 (SOC
  51-9195) and 9750 (SOC 53-7121), are fed by a single SOC code whose private and government counts are both
  suppressed. Their weights summed to zero, and `np.average` raised. A suppressed count is unknown, not zero. The
  frozen builder reads the May 2021 file the same way (`oews_weights` coerces "**" to missing), and `aggregate`
  imputes a missing weight with the cell's mean weight, else equal weights, recording the imputed share. **Rule:**
  suppressed May 2019 counts are now missing, and a SOC code suppressed in every ownership stays missing
  (`sum(min_count=1)`), so the frozen builder's imputation applies unchanged. This replaces "suppressed cells
  counted as zero" in the 2026-11-18 entry, so the two weight vintages differ only in the year. Neither cell is
  empty: each has a score, and with one SOC code its weighted mean does not depend on the weight. Reported in
  addition: the suppressed codes and the number of cells whose weights are fully imputed under each vintage.
  `src/juniors/build/exposure.py` is not changed.
- **V94-5 (IndexError in `m5`).** `exploratory_v9._rep_sums` maps OCC2010 to the occupation index with
  `Series.map`, which returns float64 while unmatched rows can be missing. The frozen person rules
  (`exploratory_v6.persons`) cast the index to int once those rows are dropped; `_rep_sums` did not, so
  `bins[s.occ]` indexed a NumPy array with floats. **Fix:** `_rep_sums` now drops the unmatched rows and casts,
  exactly as `persons` does. Values are unchanged; only the dtype of the index differs. Its other user, check
  V9-C5, groups and reindexes on the same integer values, so its stored output is not rerun.
- **Run:** V94-4 and V94-5 only, single-threaded, `taskset -c 1` (shared with a CGE-model job for a few minutes, as
  allowed), with the 40 GB MemAvailable guard. Shared builder code is not touched, so V94-1 to V94-3 and V94-6
  are not rerun; their stored outputs are checked to be byte-identical before and after.

## 2026-11-22: The paper v9.4 follow-up, interpretation sentences for V94-2 and V94-6, V94-3 reading, V9-C5 rerun (logged before acting)

- **Sentences.** `\TmAbstract`, `\TmTiming` and `\CpsCwSentence` are filled from the stored outputs
  `exploratory_v94/m2_timing_major.json` and `m6_acs_cps.json` only (no new estimates), written by
  `make_tables.py` so that the numbers come from the files. Changes are given as percent per sd of exposure,
  100·(exp(b) − 1), with the major-group test-of-record intervals for V94-2 and the CR1 intervals for V94-6;
  no significance verdicts. The ACS–CPS difference stays untested, as the 2026-11-18 entry says.
- **V94-3 reading.** `m3_reading.csv` is not produced by any committed script: the 2026-11-18 entry specifies a
  reading of the Census titles by hand. It is not written in this step; the reading column stays [to read].
- **V9-C5 rerun.** The `_rep_sums` dtype fix (2026-11-20) is checked by rerunning V9-C5 (`exploratory_v9.py c5`,
  seed 20261116) and comparing its output with the stored `c5_decomp_inference.json` byte for byte. Estimated
  at about 1–2 CPU-minutes (the same `_rep_sums` pass as V94-5, which finished within a minute of V94-4, plus
  81 small WLS decompositions and 999 bootstrap draws). Run with `taskset -c 0` (no nice), single-threaded,
  with the 40 GB MemAvailable guard. A difference would be reported, not committed over the stored output.
- **Result (after the run).** V9-C5 rerun on core 0: 21.9 s user + 3.6 s system, 1 min 16 s wall, peak RSS 3.1 GB;
  `c5_decomp_inference.json` is byte-identical to the stored file, so the `_rep_sums` fix changed nothing in
  V9-C5. The three sentences render in the rebuilt paper; the V94-3 reading column still shows [to read].

## 2026-11-22: The paper v9.4, author decisions on the V94-3 reading and on percent wording

- **V94-3 reading (author).** An agent reads the Census titles of the 20 cells in
  `exploratory_v94/m3_concordance_top20.csv` against `m3_census_titles.csv` and writes
  `exploratory_v94/m3_reading.csv` (occ2010, short, reading, reason). Labels: same concept, renamed, split/merged,
  or unclear; in doubt, unclear. The 2026-11-18 entry states no rule beyond the four labels and "a judgment on
  titles, not on job content"; the rule used: one code with the same title in 2012 and 2018 (case aside) = same
  concept; one code with a different title = renamed; one code split into several (or several merged) whose
  titles together match = split/merged; a residual ("all other") category whose code or neighbours change =
  unclear. **The author checks the table before it enters the paper**: until then `make_tables.py` does not read
  the file (`M3_AUTHOR_CHECKED = False`) and the reading column shows [pending], awaiting author check.
- **Percent, not log points (author).** paper.tex "\IncTT{} log points" (the 2024 minus 2023 step) is converted
  to percent, 100·(exp(x) − 1) of the estimate and of each interval end, computed in `make_tables.py` from the
  stored `exploratory_v92/k3_composition.json` (new macros `\IncTTPct`, `\IncTTPctNinetyFive`,
  `\IncTTPctMgNinetyFive`), not typed by hand. Other "log point" prose in paper.tex and the supplement is fixed the
  same way; shares stay in pp. Table captions that label coefficient columns in log points are not converted in
  this step (the tables themselves are in log units).

## 2026-11-22: The paper v9.4, author accepts the V94-3 reading; coefficient tables to percent

Logged before any edit.

- **(a) V94-3 reading accepted (author, 2026-11-22).** The author checked
  `missing_juniors/analysis/exploratory_v94/m3_reading.csv` and accepts it as is. `make_tables.py`
  sets `M3_AUTHOR_CHECKED = True`, so the reading column and a sentence in the supplement's concordance paragraph
  are filled from the file. The counts in the sentence (same concept, renamed, split/merged, unclear) are computed
  from the file by `make_tables.py`, not typed; the brief named 16 / 3 / 2, and the file is the record if they
  differ. The sentence states the so-what: what the reading does to the concern that coding changes drive the
  hiring gradient, and its limit (titles, not job content).
- **(b) Coefficient tables to percent (author, 2026-11-22).** Every table whose caption says "log points per sd"
  (paper: frozen estimates, accounting split, hiring comparisons; supplement: CPS S3, decomposition, event study,
  age bands, timing contrasts, common window) is converted in `make_tables.py`: 100·(exp(x) − 1) applied to each
  estimate and to each interval end separately (so intervals stay asymmetric), and the captions say "percent per
  sd". Shares and share differences stay in pp; p-values, test statistics and counts are unchanged. No number is
  typed by hand. After the change no "log point" wording remains in the rendered paper, supplement or
  plain-language version. The plain-language `[POP-2024-PENDING]` placeholder is filled with the 2024-minus-2023
  step in percent, rounded from the manuscript macros `\IncTTPct`, `\IncTTPctNinetyFive`, `\IncTTPctMgNinetyFive`
  (the plain-language rule: every number from the manuscript, rounded).
- **Result (after the edits).** `m3_reading.csv` holds 20 cells: 15 same concept, 0 renamed, 3 split/merged,
  2 unclear (the brief's "16" does not match the file; the sentence uses the file's counts). Converted tables:
  paper `tab:hyp`, `tab:decomp`, `tab:hirepanel`; supplement `tab:cps`, `tab:decomp`, `tab:eventacs` (standard
  errors by the delta method, 100·exp(x)·se, stated in the caption), `tab:v9bands`, `tab:v94timing`,
  `tab:v94cps`. Macro values in log units are unchanged (macros.tex only gains `...Pc` twins). To leave no
  "log point" in the rendered documents, the five figures in the paper and supplement now label their log-scale
  axes in percent at round values (tick positions log(1 + p/100); presentation only, geometry unchanged), and
  the supplement's "0.5 log points" reads as a rise above 64.9% or a fall beyond 39.3% (macros). PDFs:
  missing_juniors_v9.4{,_supplement,_popsci}.pdf; no [pending] in any of them.

## 2026-11-23: The paper v9.5, response to the three v9.4 critiques (logged before any edit or computation)

Critiques: `missing_juniors/paper/critiques/v9.4_{main,supplement,popsci}.{pdf,txt}` (author-supplied,
23 November 2026). The coordinator triaged them as substantive but narrow; the author approved starting v9.5.
The core result (−3.7% per sd of exposure) stands. Every critique point is answered in
`critiques/v9.4_response.md`. Two checks on real data that are already analyzed (no new outcome) and one
descriptive tabulation are specified here, before they run. What each reports is fixed below; each is
exploratory, enters no family, and is reported whatever it shows. No method changes on their basis.

**Checks (script `missing_juniors/analysis/exploratory_v95.py`, outputs in `exploratory_v95/`).**

- **V95-1 (geometry of the inverted 22-group interval; supplement critique "verify the inverted interval near
  zero").** The emphasized result: the frozen pooled employment PPML with clusters = the 22 SOC major groups,
  B = 99,999, stored in `exploratory_v92/k1_major_stable.json` (p = 0.04738, 95% [−0.06439, −0.00046]).
  Cells, fixed effects and cluster codes are built exactly as `exploratory_v92.k1`. The common B × G Webb
  weights are regenerated from the stage's own stream (`analysis._rng(c, "v92_major_B99999", "wild")`, then
  `estimators.wild_draws(22, 99999, ·)`), the same draws `k1` used at every b0. **Reproduction gate:** p at
  b0 = 0 must equal the stored p exactly, and the Brent roots nearest the stored endpoints must match them to
  1e-5; otherwise the check stops and the mismatch is reported. **Grid:** b0 = β̂ + k·se, with se the
  major-group CR1 standard error (0.01461) and k = −20, −19.75, …, +20 (161 points, about −0.330 to +0.254,
  so 3.3 times the routine's ±6 se search limit), plus fine grids of step 0.0005 on [−0.010, +0.010] and on
  the stored lower endpoint ± 0.010. At each b0 the acceptance indicator f_α(b0) = |t(b0)| − c_α(b0) ≤ 0 for
  α = 0.05 and 0.10. Every sign change of f_α between adjacent grid points is refined by Brent's method
  (tolerance 1e-5). **Reported:** the accepted regions at each level (their number and endpoints), any
  region not containing β̂, whether either outermost grid point is accepted (a search-limit hit, reported as
  an unbounded side), the number of restricted fits and failed fits. **Reading rule (fixed now):** if the
  95% and 90% accepted sets are each one interval whose ends match the stored ends to 1e-4, the text says the
  wide-grid check found no other accepted region within ±20 se, and the limitation "the inversion was not
  checked on a wide grid" is removed. If any extra region or open side appears, the main text and abstract
  report the accepted set as found (a union, or unbounded), not the stored interval, and the headline wording
  of the 22-group interval changes accordingly. (b0 = 0 itself is rejected at 5% by construction, since
  p(0) < 0.05 with the same draws.)
- **V95-2 (observed influence against the simulated distributions; supplement critique "tie calibration to
  the influence actually observed").** Observed (stored, `exploratory_v94/m1_influence.json`): the largest
  group's share of the squared null score, max_g S_g²/Σ S_g² = 0.682 (office and administrative support),
  and the Kish effective number of groups (Σ S_g²)²/Σ S_g⁴ = 2.06, both at b0 = 0 with the 22 major-group
  scores. The stored simulation files do not hold these statistics, so each stored replication is
  regenerated from its logged stream and frozen generator (no new design, no new seed): `sims_v9`
  `emp_major_null` (Table S16; seed 20261116, cell index 3, 500 replications) and `sims_v92`
  `mg_shock_null`, `mg_shock_minus`, `mg_noshock_null` (Table S19; seed 20261117, cell indices 0, 1, 2; 500,
  500 and 250 replications), with the layouts of `realdry.RealACS(seed=...)`. For each replication: the
  restricted PPML at b0 = 0 and the 22 group scores, exactly as `exploratory_v94.scores_b0`. **Reproduction
  gate:** for the first 10 replications of each design the unrestricted PPML β is refitted and must equal the
  stored β to 1e-8. **Reported per design:** the 5th, 25th, 50th, 75th and 95th percentiles of the top-group
  share and of the Kish count; the share of replications with a top-group share ≥ 0.682 and with a Kish count
  ≤ 2.06 (Wilson 95% Monte Carlo intervals); and, among those replications, their number and the stored
  test-of-record rejection rate at 5% (null designs; occupation clusters for `emp_major_null`, 22 groups for
  the `mg_` designs) or 95% coverage (`mg_shock_minus`), labeled as conditional and small-sample. **Reading
  rule (fixed now):** the observed configuration is called *unusual* if its top-group share lies above the 95th
  percentile, or its Kish count below the 5th percentile, of `mg_shock_null` (the design behind the 5.2% size
  of the major-group test). If unusual, the main text and supplement qualify the calibration claim: the
  simulated designs rarely produce influence as concentrated as the data's, so their size and coverage
  describe typical configurations, not the observed one. If not, the text states where the observed values
  sit. No simulation with a planted concentration is run (a new design; declined, listed as a limitation).
- **V95-3 (range of the composition standardization weights; supplement critique on Table S20).** The
  person-level weights of the `exploratory_v92.k3` standardization, π_{a,k,pre}/π_{a,k,y} over the 96 cells k
  (single age × bachelor's degree × native-born; 16 junior, 80 mid-career), rebuilt with `persons_x` and the
  same code on the frozen years. **Reproduction gate:** the standardized pooled β must equal the stored
  `k3_composition.json` value to 1e-10. **Reported:** by band and year, the number of cells and the minimum,
  5th, 50th and 95th percentiles and maximum of the cell ratios, and the person-weighted share of weight with
  a ratio below 0.5 or above 2. Descriptive only.
- **Run:** one process at a time on core 0 (`taskset -c 0`, no nice), single-threaded, MemAvailable ≥ 40 GB
  guard, from `<worktree>` with `PYTHONPATH=src` (the pinned raw view). Estimated: V95-1 about 200
  restricted fits plus the ACS load (≤ 20 min); V95-2 about 1,800 restricted fits on simulated layouts
  (≤ 45 min); V95-3 the ACS load plus one fit (≤ 15 min).

**Text and table changes (no new estimates; numbers from stored outputs through `make_tables.py`).**

- *Overclaims.* Section 7 and S18: the synthetic-cohort ratios become the count statement "some occupations
  contain more members of these birth cohorts at ages 31–34 than at ages 22–25"; entry histories would need
  linkage. Section 4.2: the degree (and nativity) subgroup sentences give both point estimates and their
  populations, without "concentrated" or "much steeper"; a joint interaction is not estimated (the subset
  fits are separate PPMLs with their own fixed effects, so the code does not support it cheaply), and the
  difference is said to be unestimated. "A little more than half" is removed; the 2022→2024 increment (−3.1%,
  22-group test of record 95% −6.4% to −0.8%) gets its own sentence. Pay (+0.9%) and QWI hiring are framed as
  limits on what each source can resolve.
- *Errors.* Follow-ups paragraph: the named-null bound (a named true null rejected by BH at 0.025 in a look
  needs raw p ≤ 0.025, so across two looks the union bound gives ≤ 0.05 for that named null, even with the
  reused baseline) and the within-look FDR objective are stated; no 5% familywise claim across hypotheses and
  looks; "spend" is dropped. Table S22: the two "[c3]" cells come from `exploratory_v6/c3_timing_record.json`
  at full precision. Version and provenance: the freeze date (9 November 2026), latest analysis date and PDF
  build date are given separately, with the exact build commit and the sha256 of `manifest_v6.json`, written at
  build time by `make_tables.py` from `git rev-parse HEAD` (a generated, untracked file
  `tables/build_info.tex`); the manifest gains the v9.4 outputs (including `m4_weights2019.json` and its OEWS
  May 2019 input hash from `data/provenance.jsonl`) and the v9.5 outputs. "imes" restored to ×. Figure 4 and
  S5: exact additivity holds in log units only; percent components combine multiplicatively; Table S6 and the
  S4 interval columns are labeled as log-scale coefficients.
- *Presentation.* Opening: pooled and 2022–2024 timing results in separate sentences. Beside Figure 1:
  −0.038 → −0.025 without office support and the 68.2% concentration, with the statement that neither is a
  share of jobs lost. Joint age fit (Table S17) promoted in Section 3. Two-sentence derivation of
  exp(−0.0378) − 1 ≈ −3.71% after Equation 1. Stanford row dated: the July 2025 version's 13% firm-adjusted
  estimate stays the frozen margin's anchor; the 12 August 2026 revision (data through June 2026) headlines a
  descriptive 19% shortfall against less-exposed peers of the same age (verified against the primary source,
  `Canaries_August2026.pdf`, introduction, on 23 November 2026). Repeated simulation-calibration detail moves
  out of the main text (cut, not moved: the supplement already holds it). Supplement: sign convention in S16
  (the planted drift is upward; the concern in the data is downward), denominators in the S2–S3 headers,
  linear majority contrast (not the ratio) under group resampling. Plain-language version: every fix listed in
  its critique.

## 2026-11-26: The paper v9.6 (final), response to the three v9.5 critiques and one cheap check (logged before any edit or computation)

Critiques: `missing_juniors/paper/critiques/v9.5_{main,supplement,popsci}.txt` (author-supplied,
26 November 2026). **Author decision:** a targeted edit plus one cheap check, then v9.6 is final, with no
further external review; the author does a prose read afterwards. The core result (−3.7% per sd of exposure)
stands. Every point is answered in `critiques/v9.5_response.md`.

**Check V96-1 (supplement critique "bound the concordance claim").** Exploratory, no label, enters no family,
reported whatever it shows; no method or text-of-record change on its basis. The frozen pooled employment PPML
(H2 form, 2015–2019 vs 2023–2024, frozen exposure) refitted on the 475 OCC2010 cells minus the five audited
cells of Table S24 whose title reading is "split/merged" (5700 secretaries, 4250 grounds maintenance, 3600
nursing and home health aides) or "unclear" (8965 other production workers, 1107 other computer occupations),
i.e. 470 cells. Reported: β and percent per sd, CR1 by occupation (95%), the restricted wild score bootstrap
by occupation (Webb, B = 999, the test-of-record procedure, inverted 95% interval and p), and CR1 by the 22
major groups, printed beside the existing single-code-cell sensitivity (385 cells, −0.0445). Code:
`analysis/exploratory_v96.py` (reuses `exploratory_v9._cells_from`, frozen code unchanged). Run: one
process on one core, `taskset -c 0`, no nice, single-threaded, MemAvailable
≥ 40 GB guard, from `<worktree>` with `PYTHONPATH=src`. Estimated ≤ 15 min (ACS load, one fit, about
20 restricted fits). Reading rule fixed now: the result is described as a sensitivity of the point estimate
to these five cells; it cannot speak to the 55% of identifying variation outside the audit.

**Corrections and text (no new estimates other than V96-1).** Abstract and Fig. 4: young employment grew in
the four higher-exposure fifths; mid-career employment grew faster in three of those four (Table S25: second
fifth junior +6.2%, mid-career about 0). The 2010–11 sample: the code (`config/prereg.yaml`
`acs_placebo.pre = [2010, 2011, 2012, 2013]`; `analysis.acs_variants`; `load._occ_vintage`) shows the
ACS placebo-date fit used ACS 2010–2011 through the 2010-list map (H2 n = 6,629 cells, seven years), so the
S1 parenthesis is corrected, not the Table 3 label. S16's concordance claim is bounded to the audit's 20
cells (45% of identifying variation) and to its ranking proxy (base-employment-weighted dispersion, not PPML
influence). The 68.2% is described only as a share of the squared score under the zero null. Table 7 "flat"
wording replaced. CPS absent-worker wording made conditional. Presentation edits as listed by the author
(cut, not moved). Version "v9.6, final".

**V96-1 result (added after the run, 26 November 2026).** Gate passed (all-475-cell β = −0.0378059, the frozen
value). Without the five cells (470 left): β = −0.0421, −4.1% per sd; test of record 95% −6.5% to −1.4%,
p = 0.001; major-group CR1 −7.0% to −1.1%; single-code-cell sensitivity −4.4%. Reading under the rule above: the
recoding of these five cells does not produce the gradient (the estimate steepens slightly); the unaudited 55% of
the identifying variation is untouched. Reported in S16 and main §3.1. Supplement 25 pp (24-page target missed
without cutting the simulation-design documentation); main text 21 pp.

## 2026-11-26: The paper v9.6.1, the author's prose revision of v9.6 (final) ported

**Author decision.** The author rewrote the prose of the v9.6 main text, supplement and plain-language version
(his PDFs, 26 November 2026; the plain-language piece retitled "Where are the missing juniors?" and rebuilt around
main Figures 3, 2 and 1). v9.6.1 takes his wording throughout and departs from it only for correctness. No new
analysis and no new estimates: every number was checked against `paper/tables/macros.tex`, the generated tables
and v9.6. `make_tables.py` gains only presentation macros for the new wording (one-decimal percent forms,
"a to b" interval forms, number words, and the author's sentences for V95-1, V95-2, V95-3, V96-1 and the concordance
reading, generated from the same stored outputs); every existing table and macro is unchanged, so no figure was
rebuilt. `make_manifest.py`: labels of the two plain-language figures that are no longer used.

**Departures from the author's text (correctness only).** Main text: (1) abstract keeps "under an internally frozen
analysis plan"; (2) "per sd" on the 26-34 and 2022-2024 contrasts and "95% interval" on the 55-64 range (abstract,
Section 3); (3) footnote keeps "not a public time-stamped registration" and states this build's commit and date
rather than v9.6's; (4) "The estimates are associations, not AI effects" kept in the introduction; (5) the
22-group interval (-6.2% to -0.05%) printed where the introduction says the upper end is close to zero; (6) "the
four more exposed of the five exposure groups" (introduction, conclusion), since the least exposed fifth fell;
(7) the loader fix and the employment-rate correction named as the two exceptions to the freeze; (8) "the
gradient belongs to this measure of language-model task exposure, not to AI in general" kept after the placebo
treatments; (9) the Kish count (2.1) stated on its own, not as following from the three-group share; (10) Section 9:
the audit covers "only" 45% and the rest was not audited; (11) conclusion opens with the change between the windows
rather than a level ("made up a smaller share"); (12) follow-ups keep "not a familywise guarantee across
hypotheses" and that the original test is outside the bound; (13) Table 6 referenced in Section 8. Supplement:
(14) V95-2 places the observed share and Kish count in the simulated distributions (the draft said the 22 scores
were compared with the observed share) and says "at least" 68.2%; (15) V96-1 keeps the reading rule of the
2026-11-26 entry (the check cannot speak to the unaudited 55%); (16) S17 states the present build and that no
public registration or release exists yet (the draft described the v9.6 build); "in the decisions log" kept for
the logging of the 16 and 23 November checks. Plain-language version: (17) "step" defined as one standard
deviation at first use and "per step" added to the CPS comparison; (18) the freeze disclosure (internally frozen
before the outcome run; the two exceptions; not a time-stamped registration; added comparisons came after the main
results) restored in the source note.

**Left as the author wrote, flagged for him.** The plain-language piece drops the AI-assistant disclosure; the
level changes by quintile (3.9% and 17.5%, etc.) carry no base employment levels, which the stored outputs hold
only as indices (adding them would be new computation). Main 21 pp, supplement 25 pp, plain-language 5 pp.
## 2026-12-02: The paper v9.7, a post-results discussion addition (execution vs judgment), logged before any edit or computation

Author decisions of 2 December 2026. A **post-results discussion addition, not a design change**: no frozen number,
label, test, sample or preregistered result changes. Everything below is labeled in the paper as a hypothesis formed
after seeing the data, not preregistered.

1. **New discussion subsection "Execution and judgment"** (in Section 8, "What the answer means"). Hypothesis: AI is far
   more effective at execution (coding, drafting, first passes) than at judgment (design, scope, compliance, metrics,
   reliability, second-order effects, reading incentives, tailoring a message to one reader, choosing which questions
   are worth asking); hours saved at the occupation level, whoever saves them, would then show up mainly as fewer
   junior hires, because juniors do most of the execution. Prediction: a positive but imperfect cross-occupation relation
   between hours saved and the junior shortfall. The paper's own caveats stay beside it (55-64 lost ground too; the QWI hiring
   replication is inconclusive). Literature, each verified before citing: Deming (2017, QJE); Garicano (2000, JPE);
   Garicano and Rossi-Hansberg (2006, QJE); Ide and Talamas (2025, JPE) as recent work applying knowledge hierarchies to
   AI; Autor and Thompson (2025, JEEA, "Expertise").
2. **Units arithmetic (one back-of-the-envelope calculation, fixed now, before computing).** Junior headcount change
   ~= a x h / j, so a = s x j / h, where
   - h = RPS hours saved over all workers in computer and mathematical occupations, August 2026: 3.64% (68.8% use x
     5.3% per user; GenAI Adoption Tracker, tab GenAI_TimeSavings_Occ; file data/raw/stlfed_rps_genai/2026-12-01/
     genai_tracker_All_Results.xlsx, sha256 25d98339..., pinned on a companion branch; Bick, Blandin and Deming,
     Management Science 2026, doi 10.1287/mnsc.2025.02523);
   - s = the paper's SOC 15 junior shortfall from the frozen record: the M1 counterfactual of the frozen code
     (pipeline_m1: Delta J_o = (exp(beta e_o) - 1) N_{o,22-25,y} for occupations with e_o > 0, beta = the frozen H2
     estimate), summed over SOC 15 and divided by SOC 15 employment at ages 22-25 in the same year; computed for 2023
     (primary, as in the flagship-model draft) and 2024, from the frozen H2 person sample (exploratory_v6.persons, unchanged);
   - j = ages 22-25 as a share of SOC 15 employment at ages 22-64 in 2019 (headcount, primary, as in the flagship-model draft),
     with the usual-weekly-hours share (WKHP) and the 2023 share as sensitivities;
   - alternatives for s: the Canaries figures the paper already records (13% firm-adjusted, July 2025 data; 19% descriptive
     shortfall, June 2026 data; August 2026 revision); the flagship-model draft's "-11%" is used only if traced to a Canaries version;
   - sensitivity for h: the earliest tracker value (November 2024, 2.64%), nearer the 2023-2024 window.
   Reported whatever it shows; no threshold or verdict attached.
3. **Cross-occupation check.** Only if the paper has group-specific estimates not derived from the pooled slope. Its major-group
   shortfalls (M1) are slope x exposure, the leave-one-group-out fits are pooled slopes, the influence shares describe
   the test statistic, and the only group-specific estimate (software, S1) is a single, inconclusive group. So the check
   is not run; the paper says so and leaves it to future work (junior hiring by occupation from payroll or postings set
   against RPS hours saved).
4. **New citations** (verified): Ahn and Carollo, "Artificial Intelligence and Labor Market Reallocation" (Federal Reserve
   Board staff; NBER conference paper, 16 September 2026 version): unemployment of the top exposure group +1.3 pp to
   2026:M7 against +0.4 pp for the bottom group, driven mainly by job finding, separations edging up only slightly more.
   Wilmers, Catipon, Massenkoff and McCrory, "How employment is changing at Anthropic" (Anthropic, 16 October 2026): one
   firm's context, flagged as from the same institution as Massenkoff and McCrory (2026). Canaries checked: the 12 August
   2026 revision is the latest and is the one the paper cites.
5. **Small fixes:** American English, plain negation, % for changes and pp for shares, no internal labels in headings, the
   abstract answers the question (one sentence on the addition, flagged as a post-results hypothesis).
6. **Rebuild** as v9.7 (paper, supplement, pop-sci with a short plain-language version of the idea);
   missing_juniors_v9.7*.pdf. Light computation only: one pinned single-core script (core 0).

## 2026-12-02: The paper v9.7 results and build (post-results discussion addition)

Arithmetic of the entry above (analysis/exploratory_v97.py, core 0; output analysis/exploratory_v97/absorption.json):
h = 3.64% (SE 0.29 pp; 68.8% use x 5.3% per user, August 2026); j = 8.2% (411,500 of 4.99 million employed at 22-64 in
the 14 SOC 15 occupations, 2019; 7.9% by usual weekly hours); s = 4.5% (21,700 of 485,700 juniors in 2023; 4.4% in 2024).
**a = 0.10** (2024 shortfall 0.10; hours share 0.10; h +/- 2 SE 0.09-0.12; November 2024 hours saved 2.6% -> 0.14; frozen
95% interval 0.03-0.16; major-group 95% interval 0.001-0.17; Canaries 13% -> 0.29, 19% -> 0.43). The flagship-model draft's
a ~ 0.18 used 32,000 juniors (7.7%), the SOC 15 M1 next-stage figure (-97,000) divided by the group-level pi (3.02);
M1 weights each occupation by its own pi, so that division overstates the junior shortfall; the paper's direct figure is
21,700. The flagship-model draft's "Canaries -11%" was not found in any Canaries version the paper records (13% firm-adjusted, 16%
September 2025 data, 19% descriptive, long-difference -0.179), so it is not used. No frozen number changed (macros.tex
diff: additions only). Cross-occupation check not run (reason in the entry above). Built v9.7: main, supplement and
pop-sci (new page "Doing versus deciding"); missing_juniors_v9.7.pdf, _v9.7_supplement.pdf,
_v9.7_popsci.pdf. Not sent to the user.

## 2026-12-02: The paper v9.7, RPS path and source pin (maintenance; results unchanged)

The preprint dry run found an absolute path, `data/raw/stlfed_rps_genai/...`, in
`missing_juniors/analysis/exploratory_v97.py`. It now reads the file through the repo's data paths,
`io.paths()["raw"] / "stlfed_rps_genai" / "2026-12-01" / ...` (an explicit dated folder, not the latest pull), with the
existing sha256 check unchanged. The docstring gives the rerun recipe: the frozen run's pinned view
(`pin_raw_view --run-meta findings_meta.json`) with the post-cut-off RPS folder let through by name
(`--allow stlfed_rps_genai/2026-12-01`; the allowance is recorded in the view's marker). The RPS source was pinned only
on a companion branch; the paper now pins it too: the `stlfed_rps_genai` entry in config/sources.yaml (same text as on
the companion branch, with both studies listed and this paper's use named in `component`; no ingest registry filters on a list, so no
frozen ingest picks it up) and its three provenance lines (same lines as on the companion branch; all three sha256s rechecked
against the files). Identity evidence: rerun on core 0 from a worktree of this branch with that view,
`exploratory_v97/absorption.json` is byte-identical to the committed one (sha256 5c631e04…). The new view differs from
the one the 2 December run used (<worktree>) only by the allowed RPS folder and the undated
`manual/sectoral_drag`, which the paper doesn't read.

## 2026-12-02: The paper's tests skip with a reason without R packages or gitignored inputs (maintenance; results unchanged)

The preprint dry run's clean environment failed 16 of the paper's tests instead of skipping them. 12 are R cross-checks (fixest,
ShiftShareSE, HonestDiD absent; the skip condition looked only for `Rscript`): a new `tests/conftest.py` adds a
`needs_r(*packages)` marker that skips, with the reason, when Rscript, the renv library or a named package is absent
(it reads `renv/library` on disk and never starts R); `tests/crosscheck/test_fixest.py`,
`tests/estimators/test_fixes.py` and `test_rm_gap.py` use it. 4 structure tests in
`tests/unit/test_prefreeze.py` read gitignored inputs (raw `qwi`/`j2j` or `naics` pulls, or the displaced-worker study's
occupation crosswalks in `data/interim/derived/`) and now skip with the reason when those are absent. The README gives
the `renv::restore()` step and names the skips. Test-only change: no analysis code, output or number changed. The same
`tests/conftest.py` is used by the recession-timing study (identical file). Evidence: with the renv library and the pinned
data view, the four touched test files run in full, 42 passed (core 0, 1 h 43 min, the R HonestDiD cases 4 to 26
min each on a shared core); in a clean checkout of this commit (no renv library, no data), the 16 tests the dry run
failed all skip with the reason (12 "renv library is not restored", 4 naming the missing pulls or crosswalks). The public-repository path lists
need `tests/conftest.py` added.

## 2026-12-22: The paper v9.8, supplement attached and status statements updated (no result changed)

- **One PDF.** The working paper is `missing_juniors/paper/paper_with_supplement.tex`: the main text, one reference list and
  the supplement, with the S numbering of v9.7. The text moved unchanged into `paper_body.tex` and `supplement_body.tex`,
  which the separate builds (`paper.tex`, `supplement.tex`) also read.
- **Status statements.** The supplement's run section (S17) names the public repository and its Zenodo archive in place of "no
  immutable release yet", says that the freeze tag dates to 8 November 2026 (the title-page note said 9 November, the day
  it was logged and the outcome run took place) and that commit 09bd861 isn't in the public history. Inputs that aren't
  redistributed are listed in `WITHHELD.json` and `config/sources.yaml`. The authors of the Real-Time Population Survey
  tracker gave permission on 16 December 2026. Two reference entries were updated and one file pointer was removed.
- **Unchanged.** Every table, figure, estimate, interval and conclusion. `make_tables.py` and `make_manifest.py` reproduce the
  committed tables and manifest.

## 2026-12-23: The paper v9.9, reporting the plan asks for and a clearer hypothesis (no result changed)

- **Hypothesis (abstract, introduction, Section 7.1, conclusion).** It concerns where saved hours reduce headcount. The junior
  shortfall in computer and mathematical occupations would match about a tenth of the hours saved (0.001 to 0.17 across the
  major-group interval), so about nine tenths aren't explained by it.
- **Plan departures disclosed.** (1) Sizes in jobs, hires and pay, from the frozen record, are now in Section 3; percentages
  still come first. (2) The plan's reading of the nonzero 55-64 placebo as a sign of an age-composition artifact now stands
  beside that estimate and in the limitations. (3) The randomization p-values for employment (0.010), pay (0.044) and hiring
  (0.877) are now in the text.
- **Smaller additions.** The stored interval for the estimate without office and administrative support; the direction and size
  of the simulated drift. The citation of an unpublished study is removed.
- **This log.** Private folders, machine names, branch names, pull-request numbers and an unpublished title are replaced by
  neutral descriptions, as the header says. The frozen plan is unchanged.
- **Unchanged.** Every estimate, table, figure, sample and test. `make_tables.py` gains macros for the text only.

## 2026-12-29: The paper v9.10, a related study added (no result changed)

- **Added.** Verschuere and Cameron, "AI and (Not Only) the Young: Amdahl at Work" (SSRN 7613578, draft of 14 October 2026),
  proposed and tested a mechanism related to the hypothesis of Section 7.1 before this paper stated it. It is now cited in the
  introduction, described in Section 7.1 with its results and their uncertainty, and listed in the supplement's comparison of
  studies (S10), with their companion paper (SSRN 7195359).
- **Unchanged.** Every estimate, table of results, figure, sample and test.
