# p4_missing_juniors

Paper 4, Fewer Juniors, or More Mid-Career Workers? (formerly "The Missing Juniors", then "Fewer Juniors, or More Seniors?"; renamed 2026-11-12, paths unchanged). Design: [preregistration/p4_missing_juniors.md](../../preregistration/p4_missing_juniors.md)
(Q1–Q17 decided by the author 2026-10-28; confirmatory family H2 and H3, H1 a secondary replication of
Tucker 2026). The calibrated overlapping-generations model of the plan goes to a later Paper 4b
preregistration (Q1).

**Status (2026-12-03).** The preregistration is frozen: tag `prereg-p4-v1` (2026-11-08, on 2a0f0277;
preregistration and config sha256 in the tag message). The frozen run finished on 2026-11-09 (post-freeze
deviation 1 logged before it, on the 2014 ACS outcome types), and every preregistered result is reported in
[analysis/RESULTS.md](analysis/RESULTS.md) whatever its sign: H2 detected (about 3.7% fewer juniors per sd
of exposure), H3 detected (its interval also lies inside the ±0.03 margin), H1 inconclusive. Deviation 2 (employment-rate denominator) came after the run.
Later analyses (v5 to v9.6) are post-freeze and exploratory, with no labels. The latest version is **v9.7**
(2026-12-02): v9.6 was final with the author's prose revision (v9.6.1), and v9.7 adds a discussion subsection,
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
uv run pytest tests/unit/test_p4_*.py tests/estimators/test_p4_*.py tests/crosscheck/test_p4_*.py
```

The R cross-checks (`tests/crosscheck/test_p4_fixest.py`: `fixest`, `ShiftShareSE` and `R/p4_honestdid.R`; and the
`R/p4_honestdid.R` cases in `tests/estimators/test_p4_fixes.py` and `test_p4_rm_gap.py`: `HonestDiD`, `pracma`,
`arrow`) need R and the restored renv library. Without them they are skipped, and pytest's `-rs` report gives the
reason (missing Rscript, renv library or named package; marker `needs_r` in `tests/conftest.py`). Four structure
tests in `tests/unit/test_p4_prefreeze.py` read the raw QWI, J2J or NAICS concordance pulls (`p4_qwi`, `p4_j2j`,
`p4_naics`) or Paper 3's occupation crosswalks in `data/interim/p3/`; all are gitignored, and the tests skip with
the reason when they are absent.
