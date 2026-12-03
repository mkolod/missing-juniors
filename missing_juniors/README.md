# p4_missing_juniors

Paper 4, Fewer Juniors, or More Mid-Career Workers? (formerly "The Missing Juniors", then "Fewer Juniors, or More Seniors?"; renamed 2026-11-12, paths unchanged). Design: [preregistration/p4_missing_juniors.md](../../preregistration/p4_missing_juniors.md)
(approved text, not yet frozen; Q1–Q17 decided by the author 2026-10-28; confirmatory family H2
and H3, H1 a secondary replication of Tucker 2026). The calibrated overlapping-generations model
of the plan goes to a later Paper 4b preregistration (Q1).
Freeze prepared 2026-11-05 (not frozen; tag `prereg-p4-v1` on the author's go-ahead): sources
pulled, layout check (`analysis/layout/layout.json`), dry run on the real layout
(`analysis/dryrun/real_layout/`), loaders, analysis code and the guarded runner
(`python -m ailabor.analysis.p4_run`, refuses before the tag). No real outcome computed.
2026-11-07: author decisions P4-a (H1/H2 test of record = restricted wild score bootstrap with
inverted intervals; coverage checked on the real layout, all cells pass) and P4-b (S1 QWI
descriptive) implemented; OEWS 2019 file verified against the author's bls.gov download; config
`pending` empty. Freeze checklist: docs/decisions.md, 2026-11-07 entry.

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
