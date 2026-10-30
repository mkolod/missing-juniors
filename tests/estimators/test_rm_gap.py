"""Paper 4 Rambachan-Roth bound across the excluded years (author decision 2026-10-29, before the
freeze; preregistration section 8): with 2020-2022 entered as unobserved periods, the
relative-magnitudes bound scales with elapsed time, so a planted linear pre-trend that continues
through the gap is covered at M-bar = 1; treating 2019 -> 2023 as one step is not. Simulated
event-study coefficients with the ACS layout (pre 2015-2018, reference 2019, post 2023-2024)."""
import os
import shutil

import numpy as np
import pandas as pd
import pytest

from ailabor.analysis import p4_estimators as est

needs_r = pytest.mark.skipif(os.environ.get("CI") == "true" or shutil.which("Rscript") is None,
                             reason="needs the build machine's R and renv library")
REL = np.array([-4, -3, -2, -1, 4, 5])          # years from 2019 of the coefficients
LAM, SD, REPS = 0.045, 0.01, 30


def _frame(rng):
    V = np.diag(np.full(len(REL), SD ** 2))
    rows = []
    for rep in range(REPS):
        b = LAM * REL + rng.normal(0, SD, len(REL))       # no effect; trend continues
        rows.append({"rep": rep, "n_pre": 4, **{f"b{i}": b[i] for i in range(len(b))},
                     **{f"V{i}": v for i, v in enumerate(V.ravel())}})
    return pd.DataFrame(rows)


@needs_r
def test_linear_trend_covered_with_gap():
    es = _frame(np.random.default_rng(1))
    gap = est.rm_intervals(es, mbar=(1.0,), n_gap=3)
    nogap = est.rm_intervals(es, mbar=(1.0,), n_gap=0)
    cover_gap = ((gap.lb <= 0) & (0 <= gap.ub)).mean()
    cover_nogap = ((nogap.lb <= 0) & (0 <= nogap.ub)).mean()
    assert gap.lb.notna().all()
    assert "edge" in gap
    assert cover_gap >= 0.9
    assert cover_nogap <= 0.5
