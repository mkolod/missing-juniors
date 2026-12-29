# missing_juniors

Young Workers Lost Relative Ground in AI-Exposed Occupations: Timing, Age Composition and Uncertainty in US Public Data (formerly "The Missing Juniors", then "Fewer Juniors, or More Seniors?", then "Fewer Juniors, or More Mid-Career Workers?"; paths unchanged). Design: [preregistration/missing_juniors.md](../preregistration/missing_juniors.md)
(Q1–Q17 decided by the author 2026-10-28; confirmatory family H2 and H3, H1 a secondary replication of
Tucker 2026). The calibrated overlapping-generations model of the plan goes to a later, separate
preregistration (Q1).

**Status (2026-12-29).** The preregistration is frozen: tag `prereg-v1` (2026-11-08, on commit 9a33274;
preregistration and config sha256 in the tag message). The frozen run finished on 2026-11-09 (post-freeze
deviation 1 logged before it, on the 2014 ACS outcome types), and every preregistered result is reported in
[analysis/RESULTS.md](analysis/RESULTS.md) whatever its sign: H2 detected (about 3.7% fewer juniors per sd
of exposure), H3 detected (its interval also lies inside the ±0.03 margin), H1 inconclusive. Deviation 2 (employment-rate denominator) came after the run.
Later analyses (v5 to v9.6) are post-freeze and exploratory, with no labels. The latest version is **v9.10**
(2026-12-29), which adds a related study; v9.9 (2026-12-23) added reporting the plan asks for and clarified the
hypothesis on saved hours; v9.8 (2026-12-22) attached the supplement. No estimate, table of results or figure differs from v9.7 (2026-12-02): v9.6 was final with the author's prose revision (v9.6.1), and v9.7 adds a discussion subsection,
"Execution and judgment", a hypothesis formed **after seeing the results** (post hoc, not preregistered),
with one back-of-the-envelope calculation; no frozen number changed. Each step is in docs/decisions.md
(entries of 2026-11-08 onward).

analysis/: scripts producing tables and figures from data/processed.
paper/: LaTeX source.

## Tests and R cross-checks

From the repository root:

```bash
uv sync --locked                    # Python environment from uv.lock
Rscript -e 'renv::restore()'        # once: R packages from renv.lock (R 4.6.1) into renv/library
uv run pytest tests/unit/test_*.py tests/estimators/test_*.py tests/crosscheck/test_*.py
```

The R cross-checks (`tests/crosscheck/test_fixest.py`: `fixest`, `ShiftShareSE` and `R/honestdid.R`; and the
`R/honestdid.R` cases in `tests/estimators/test_fixes.py` and `test_rm_gap.py`: `HonestDiD`, `pracma`,
`arrow`) need R and the restored renv library. Without them they are skipped, and pytest's `-rs` report gives the
reason (missing Rscript, renv library or named package; marker `needs_r` in `tests/conftest.py`). Four structure
tests in `tests/unit/test_prefreeze.py` read the raw QWI, J2J or NAICS concordance pulls (`qwi`, `j2j`,
`naics`) or the displaced-worker study's occupation crosswalks in `data/interim/derived/`; all are gitignored, and the tests skip with
the reason when they are absent.
