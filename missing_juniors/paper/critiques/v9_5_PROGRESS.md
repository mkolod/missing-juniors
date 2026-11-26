# Paper 4 v9.5: progress at pause (23 November 2026)

The author paused v9.5 to save tokens. Branch `p4-v8`, worktree `~/ai-labor-wt-p4v8`, PR 191. The work is in a
WIP commit and no PDFs were built for v9.5. The decisions log entry of 2026-11-23 was committed before any edit
(7caa8b56). Critiques are archived as `v9.4_{main,supplement,popsci}.{pdf,txt}`. A draft response note is
`v9.4_response.md`: its placeholders RESULT_V1/V2/V3, PAGES_MAIN and EXPECTATION are still unfilled, and the
table numbers it cites (S22 etc.) must be checked after the rebuild.

## Check results so far

- **V95-1 (done).** Output: `analysis/exploratory_v95/v1_inversion_grid.json`. The p at 0 reproduced exactly
  (0.04738). On 244 null values from −0.330 to 0.254 (±20 CR1 se), the 95% and 90% acceptance sets are each one
  interval matching the stored ends: 95% [−0.06439, −0.00046], 90% [−0.05996, −0.00673]. There is no other
  region and no search-limit hit. Under the logged rule, the headline stays and the wide-grid limitation is
  removed for this result. The text is written (macros `VoneMain`, `VoneSupp`).
- **V95-2 (done, not yet in the text).** Output: `exploratory_v95/v2_influence_sims.{json,csv}`; the
  reproduction gates passed. The observed top-group share is 0.682 and the Kish count 2.06. In `mg_shock_null`,
  the share is ≥ the observed value in 10.4% of replications (95th percentile 0.78) and the Kish count is
  ≤ 2.06 in 10.6% (5th percentile 1.61), so the configuration is **not unusual** under the logged rule
  (`"unusual": false`). Conditional on a share ≥ the observed value: `mg_shock_null` rejects 0/52;
  `mg_noshock_null` 4/33 (0.12); `emp_major_null`, with occupation clusters, 20/60 (0.33); and
  `mg_shock_minus` covers 0.96 (n = 84). The non-null conditional rates must be reported as found, with the
  small-n caveat. The sentence macros `VtwoMain`, `VtwoMainShort` and `VtwoSupp` and the table
  `supp_v95_infl.tex` are coded in `make_tables.py`, but `make_tables.py` has not been rerun since V95-2
  finished. The "not unusual" wording now reads "uncommon but inside the simulated range (about one replication
  in ten)", and `VtwoMain` (hence `VtwoSupp`) adds the conditional counts: 22-group test 0 of 52 (shared shock)
  and 4 of 33 (12%, no shared shock), occupation clusters 20 of 60 (33%), with the small-count caveat and a
  so-what (26 November 2026, not yet rendered).
- **V95-3 (not run).** Next: `cd ~/ai-labor-wt-p4v2 && PYTHONPATH=src taskset -c 0
  /home/marek/ai-labor-program/.venv/bin/python ~/ai-labor-wt-p4v8/papers/p4_missing_juniors/analysis/exploratory_v95.py v3`.
  Then fix the "So what" in `VthreeSentence` (`make_tables.py`, `v95_tables`) so it follows the result. That
  sentence currently presumes a modest range.

## Critique points

Main: M1 timing in the opening, M2 office support beside Figure 1, M3 joint age fit, M4 subgroup wording (joint
interaction declined: not supported cheaply), M5 log-unit additivity (text and figure caption code), M6 count
wording in §7, M7 pay and hiring as limits, M8 exp(−0.0378) derivation, M9 error-rate wording and M10 the
Stanford row are **done in source**. Stanford was verified against `Canaries_August2026.pdf`: 19% descriptive,
two most exposed quintiles against the three least exposed, data through June 2026; earlier versions
headlined 13% firm-adjusted as of July 2025. M11 (calibration paragraph cut, abstract, version date) is
**done**; the page count is still to be checked.

Supplement: S1 version, dates, build stamp and manifest are **done in code** (`make_manifest.py` writes the
untracked `tables/build_info.tex`; the manifest lists the v9.4 and v9.5 outputs plus the raw-input hashes for
m4); make_manifest has not been run yet. S2 [c3] cells, S3 headers, S4 "imes" typo, S7 sign convention, S8 log
labels and linear contrast, and S9 annex are **done**. S4 weight range is **partial**, waiting on V95-3. S5
(V95-1) is **done**. S6 (V95-2) is **partial**: run, but the text has not been generated or reviewed.

Plain-language: P1–P9 are **done in source**, including the enlarged figure labels in
`make_popsci_figures.R`. The figures have not been regenerated.

## Exact next steps

1. Run V95-3 on core 0 (above). Fix the `VthreeSentence` "So what" to match its result. Add the
   occupation-cluster conditional-size sentence to `VtwoSupp`/`VtwoMain`.
2. Run `python make_tables.py` in `paper/` and check that no "[pending" remains.
3. Regenerate the figures: `Rscript papers/p4_missing_juniors/analysis/figures/make_v92_figures.R` (Figure 4
   caption) and `make_popsci_figures.R` (taskset -c 0).
4. Commit all sources and outputs (specific paths). Then run `python make_manifest.py` (it writes the build
   stamp from HEAD) and commit `manifest_v6.json`, `supp_manifest.tex` and `supp_hashes.tex` if they changed.
   Rerun `make_manifest.py` so the stamp names that commit and reads "clean".
5. Build: `~/.local/bin/tectonic -k supplement.tex && ~/.local/bin/tectonic -k paper.tex` (twice each), and
   `tectonic -X compile popsci.tex --outdir $B`. Copy to `~/ai-labor-papers/p4_missing_juniors_v9.5{,_supplement,_popsci}.pdf`.
   Text checks: no "??", no "log point", no "[pending". Target length: paper about 25 pp or less (the test
   build was 22); the supplement no longer than 24 pp.
6. Fill the placeholders in `v9.4_response.md`, commit and push. Retitle PR 191 "DRAFT, do not merge: Paper 4
   v9.5 (v9.4 critique fixes …)". Don't merge, tag or send PDFs.

## 26 November 2026 resume: blocked on compute

V95-3 was not run. Every allowed spark-5856 core (0, 1, 5–9) is held by the P13 scheduler
(`scratchpad/p13tt/sched.py`, `P13 = 5–9, 0, 1`; 437 jobs of 1–8 h each), so no core is free and none will
free up until that queue drains or the author releases one. Steps 1 (V95-3 only) to 6 remain.
