"""Cross-checks for Paper 4 (preregistration/p4_missing_juniors.md section 13, "Cross-checks"):
pyfixest fepois with the three-way H1 fixed effects and CR1 by industry against R fixest::fepois;
the H3 jackknife (NestedFEWLS; pyfixest's CRV3 up to its small-sample factor) against R fixest
refitted once per occupation (clubSandwich CR3 is singular with cluster-nested effects); the Python AKM standard error against R ShiftShareSE::reg_ss; and the R HonestDiD
relative-magnitudes script used for the section 8 gate (intervals nest in M-bar)."""
import json
import os
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from ailabor.analysis import p4_dryrun as dr
from ailabor.analysis import p4_estimators as est
from ailabor.analysis import p4_sim as sim

ROOT = Path(__file__).resolve().parents[2]
needs_r = pytest.mark.skipif(os.environ.get("CI") == "true" or shutil.which("Rscript") is None,
                             reason="needs the build machine's R and renv library")


def _r(script: str, tmp: Path, *args) -> dict:
    (tmp / "s.R").write_text(script)
    subprocess.run(["Rscript", str(tmp / "s.R"), *map(str, args)], cwd=ROOT, check=True,
                   capture_output=True)
    return json.loads((tmp / "out.json").read_text())


R_FEPOIS = """
suppressPackageStartupMessages({library(arrow); library(fixest); library(jsonlite)})
setFixest_nthreads(1)
a <- commandArgs(trailingOnly = TRUE)
d <- as.data.frame(read_parquet(a[1]))
m <- fepois(y ~ x | fe_siaq + fe_sat + fe_sit, data = d, cluster = ~unit, fixef.tol = 1e-10)
write_json(list(b = unname(coef(m)), se = unname(se(m)), n = nobs(m)), a[2], auto_unbox = TRUE,
           digits = NA)
"""


@needs_r
def test_h1_fepois_against_fixest(tmp_path):
    S = dr.H1Setup(n_states=8, n_ind=60)
    y = sim.panel_outcome(S.lay, 0.045, np.random.default_rng(1), phi=3.0)
    d = S.lay.cells.assign(y=y)
    d = d[d.y.notna()][["y", "x", "unit", *dr.H1_FE]]
    d.to_parquet(tmp_path / "d.parquet")
    r = _r(R_FEPOIS, tmp_path, tmp_path / "d.parquet", tmp_path / "out.json")
    p = est.ppml(d, "y", ["x"], dr.H1_FE, "unit", fixef_tol=1e-10)
    assert p["beta"] == pytest.approx(r["b"], rel=1e-5)
    assert p["se"] == pytest.approx(r["se"], rel=1e-3)
    # fixest and pyfixest detect separated zero cells differently (a few dozen of about 27,000
    # here); separated observations do not enter the estimate, as the equal coefficients show.
    assert abs(p["n_obs"] - r["n"]) < 0.005 * r["n"]


R_JK = """
suppressPackageStartupMessages({library(arrow); library(fixest); library(jsonlite)})
setFixest_nthreads(1)
a <- commandArgs(trailingOnly = TRUE)
d <- as.data.frame(read_parquet(a[1]))
f <- y ~ x + i(sex) + i(race) + i(state) + i(ayk) | oa + oy
fit <- function(dd, w) coef(feols(f, data = dd, weights = w, fixef.tol = 1e-10))[["x"]]
res <- list()
for (wt in c("w", "none")) {
  w <- if (wt == "w") ~w else NULL
  b <- fit(d, w)
  bg <- sapply(sort(unique(d$occ)), function(g) fit(d[d$occ != g, ], w))
  res[[wt]] <- list(b = b, J = sum((bg - b)^2))
}
write_json(res, a[2], auto_unbox = TRUE, digits = NA)
"""


@needs_r
def test_h3_jackknife_against_fixest_refits(tmp_path):
    """The exact leave-one-occupation-out formula against R fixest refitted once per occupation
    (the reference jackknife, as Paper 6's R/p6_jackknife.R). clubSandwich's CR3 cannot be the
    reference here: with occupation x age and occupation x year effects nested in the occupation
    clusters, I - H_gg is singular and vcovCR(type = "CR3") stops (checked 2026-10-29)."""
    lay = sim.acs_layout(4, n_occ=30, scale=0.25)
    pers = sim.acs_outcome(lay, 0.0, 0.0, np.random.default_rng([4, 601]),
                           replicates=0).persons.reset_index(drop=True)
    y = sim.h3_outcome(pers, len(lay.cells), 0.03, np.random.default_rng(2))
    d = pers.assign(y=y, oa=pers.occ * 2 + pers.age, oy=pers.occ * 10000 + pers.year,
                    ayk=pers.age.astype(str) + "_" + pers.year.astype(str) + "_"
                    + pers.educ.astype(str))
    d[["y", "x", "w", "occ", "oa", "oy", "ayk", "sex", "race", "state"]].to_parquet(
        tmp_path / "d.parquet")
    r = _r(R_JK, tmp_path, tmp_path / "d.parquet", tmp_path / "out.json")
    for weighted, key in [(True, "w"), (False, "none")]:
        Z, names, nested, cl, w = est.h3_design(pers, ["x"], weighted=weighted)
        m = est.NestedFEWLS(Z, names, 1, nested, cl, w)
        f = m.fit(y, ssc="jackknife")
        assert f["coef"][0] == pytest.approx(r[key]["b"], rel=1e-6)
        assert f["vcov"][0, 0] == pytest.approx(r[key]["J"], rel=1e-5)


R_AKM = """
suppressPackageStartupMessages({library(arrow); library(ShiftShareSE); library(jsonlite)})
a <- commandArgs(trailingOnly = TRUE)
d <- as.data.frame(read_parquet(a[1]))
W <- as.matrix(read_parquet(a[2]))
r <- reg_ss(y ~ 1, X = x, data = d, W = W, method = c("akm", "akm0"))
write_json(list(b = unname(r$beta), se_akm = unname(r$se[["AKM"]])), a[3], auto_unbox = TRUE,
           digits = NA)
"""


@needs_r
def test_akm_against_shiftsharese(tmp_path):
    rng = np.random.default_rng(3)
    n, J = 200, 20
    S = rng.dirichlet(np.full(J, 0.3), n)
    x = S @ rng.normal(size=J)
    y = 0.4 * x + S @ rng.normal(size=J) * 0.5 + rng.normal(size=n) * 0.3
    pd.DataFrame({"y": y, "x": x}).to_parquet(tmp_path / "d.parquet")
    pd.DataFrame(S, columns=[f"s{j}" for j in range(J)]).to_parquet(tmp_path / "W.parquet")
    r = _r(R_AKM, tmp_path, tmp_path / "d.parquet", tmp_path / "W.parquet",
           tmp_path / "out.json")
    p = est.akm_se(y, x, None, S)
    assert p["beta"] == pytest.approx(r["b"], rel=1e-8)
    assert p["se_akm"] == pytest.approx(r["se_akm"], rel=1e-6)


@needs_r
def test_akm_major_groups_against_shiftsharese(tmp_path):
    """The H1 AKM with major-group shocks (author decision 2026-10-29) against reg_ss with the
    industry x group share matrix and the occupation-built regressor."""
    rng = np.random.default_rng(5)
    n, J, G = 150, 60, 12
    grp = np.repeat(np.arange(G), J // G)
    S = rng.dirichlet(np.full(J, 0.1), n)
    SG = est.group_shares(S, grp)
    x = S @ (rng.normal(size=G)[grp] + 0.3 * rng.normal(size=J))
    y = 0.3 * x + SG @ rng.normal(size=G) * 0.4 + rng.normal(size=n) * 0.2
    pd.DataFrame({"y": y, "x": x}).to_parquet(tmp_path / "d.parquet")
    pd.DataFrame(SG, columns=[f"g{j}" for j in range(G)]).to_parquet(tmp_path / "W.parquet")
    r = _r(R_AKM, tmp_path, tmp_path / "d.parquet", tmp_path / "W.parquet",
           tmp_path / "out.json")
    p = est.akm_major_groups(y, x, S, grp)
    assert p["beta"] == pytest.approx(r["b"], rel=1e-8)
    assert p["se_akm"] == pytest.approx(r["se_akm"], rel=1e-6)


@needs_r
def test_honestdid_script_nests():
    """R/p4_honestdid.R on a planted event study: intervals widen with M-bar and the M-bar = 2
    interval contains the M-bar = 0.5 one."""
    rng = np.random.default_rng(4)
    k, npre = 6, 4
    V = np.diag(np.full(k, 0.0004))
    rows = []
    for rep in range(3):
        b = np.r_[rng.normal(0, 0.02, npre), -0.05 + rng.normal(0, 0.02, k - npre)]
        rows.append({"rep": rep, "n_pre": npre, **{f"b{i}": b[i] for i in range(k)},
                     **{f"V{i}": v for i, v in enumerate(V.ravel())}})
    out = est.rm_intervals(pd.DataFrame(rows))
    for _, g in out.groupby("rep"):
        g = g.set_index("Mbar")
        assert g.loc[2.0, "lb"] <= g.loc[0.5, "lb"] and g.loc[2.0, "ub"] >= g.loc[0.5, "ub"]


@needs_r
def test_honestdid_step_variant_reproduces_honestdid():
    """Variant (b) of the author decision 2026-11-01 builds the relative-magnitudes constraints
    itself (R/p4_honestdid.R, rm_A_vec) and calls HonestDiD's C-LF routines. With no gap the per-step
    bounds are all M-bar, and the intervals must equal HonestDiD's
    createSensitivityResults_relativeMagnitudes exactly (correlated covariance, 2 and 3 post
    periods, three M-bar values)."""
    rng = np.random.default_rng(5)
    for k, npre in ((6, 4), (8, 5)):
        A = rng.normal(size=(k, k))
        V = (A @ A.T / k + np.eye(k)) * 0.0004
        rows = []
        for rep in range(2):
            b = np.r_[0.01 * np.arange(-npre, 0) + rng.normal(0, 0.02, npre),
                      -0.05 + rng.normal(0, 0.02, k - npre)]
            rows.append({"rep": rep, "n_pre": npre, **{f"b{i}": b[i] for i in range(k)},
                         **{f"V{i}": v for i, v in enumerate(V.ravel())}})
        es = pd.DataFrame(rows)
        ref = est.rm_intervals(es, n_gap=0, mode="inflate")      # no insertion: HonestDiD itself
        got = est.rm_intervals(es, n_gap=0, mode="step")
        np.testing.assert_allclose(got[["lb", "ub"]].to_numpy(), ref[["lb", "ub"]].to_numpy(),
                                   rtol=0, atol=1e-12)
