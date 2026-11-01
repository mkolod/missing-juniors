"""Paper 4 H3, the junior-senior pay gap (preregistration/p4_missing_juniors.md sections 6.3, 7, 9,
13 check 2): NestedFEWLS (person-level WLS, occupation x age and occupation x year effects nested
in the occupation clusters partialled out, CV3 by the exact leave-one-cluster-out formula) against
pyfixest feols with CRV3, beta_3 recovery, the SDR replicate operator, and the RIF median."""
import numpy as np
import pyfixest as pf
import pytest

from ailabor.analysis import p4_estimators as est
from ailabor.analysis import p4_sim as sim


@pytest.fixture(scope="module")
def small():
    """A small person file: 40 occupations, about 20,000 H3 persons."""
    lay = sim.acs_layout(4, n_occ=40, scale=0.4)
    pers = sim.acs_outcome(lay, 0.0, 0.0, np.random.default_rng([4, 601]), replicates=0).persons
    return lay, pers.reset_index(drop=True)


def _pyfixest(pers, y, weighted):
    d = pers.assign(y=y, oa=pers.occ * 2 + pers.age, oy=pers.occ * 10000 + pers.year,
                    ayk=pers.age.astype(str) + "_" + pers.year.astype(str) + "_"
                    + pers.educ.astype(str))
    return pf.feols("y ~ x + C(sex) + C(race) + C(state) + C(ayk) | oa + oy", data=d,
                    weights="w" if weighted else None, vcov={"CRV3": "occ"}, fixef_tol=1e-10)


# pyfixest's CRV3 refit peaks at about 10.7 GB per case (measured 2026-11-01), more than the
# GitHub-hosted runner has (this private repo gets 2 vCPU and about 7 GB)
@pytest.mark.heavy
@pytest.mark.parametrize("weighted", [True, False])
def test_matches_pyfixest_crv3(small, weighted):
    lay, pers = small
    y = sim.h3_outcome(pers, len(lay.cells), 0.03, np.random.default_rng(1))
    Z, names, nested, cl, w = est.h3_design(pers, ["x"], weighted=weighted)
    m = est.NestedFEWLS(Z, names, 1, nested, cl, w)
    t = m.tidy(m.fit(y))
    ref = _pyfixest(pers, y, weighted)
    assert t["beta"] == pytest.approx(float(ref.coef()["x"]), rel=1e-6, abs=1e-9)
    assert t["se"] == pytest.approx(float(ref.se()["x"]), rel=1e-6)
    assert t["p"] == pytest.approx(float(ref.pvalue()["x"]), rel=1e-3, abs=1e-6)


def test_recovers_beta3(small):
    lay, pers = small
    Z, names, nested, cl, w = est.h3_design(pers, ["x"])
    m = est.NestedFEWLS(Z, names, 1, nested, cl, w)
    rng = np.random.default_rng(2)
    b, cov = [], []
    for _ in range(200):
        t = m.tidy(m.fit(sim.h3_outcome(pers, len(lay.cells), -0.06, rng)))
        b.append(t["beta"])
        cov.append(t["lo95"] <= -0.06 <= t["hi95"])
    b = np.array(b)
    assert abs(b.mean() + 0.06) < 3 * b.std(ddof=1) / np.sqrt(len(b))
    assert 0.88 <= np.mean(cov) <= 0.99


def test_sdr_operator_matches_refit(small):
    """beta under a replicate weighting equals the operator row times y."""
    lay, pers = small
    y = sim.h3_outcome(pers, len(lay.cells), 0.03, np.random.default_rng(3))
    Z, names, nested, cl, w = est.h3_design(pers, ["x"])
    f = est.sdr_factors(len(pers), 2, np.random.default_rng(4))
    for r in range(2):
        m = est.NestedFEWLS(Z, names, 1, nested, cl, w * f[:, r], cv3=False)
        full = est.NestedFEWLS(Z, names, 1, nested, cl, w * f[:, r])
        assert m.operator_rows(0) @ y == pytest.approx(full.fit(y, vcov=False)["coef"][0],
                                                       rel=1e-8)


def test_restricted_residual_orthogonal(small):
    lay, pers = small
    y = sim.h3_outcome(pers, len(lay.cells), 0.0, np.random.default_rng(5))
    Z, names, nested, cl, w = est.h3_design(pers, ["x"])
    m = est.NestedFEWLS(Z, names, 1, nested, cl, w)
    r = m.restricted_residual(y)
    assert np.max(np.abs(m.WZr.T @ r)) < 1e-6 * np.sum(w)


def test_rif_median():
    """E[RIF] is the quantile, and the RIF regression recovers a location shift of the median."""
    rng = np.random.default_rng(6)
    n = 40_000
    g = rng.integers(0, 2, n)
    y = rng.normal(0, 1, n) + 0.2 * g
    w = rng.uniform(0.5, 2, n)
    rif = est.rif_quantile(y, w, 0.5)
    # mean RIF = q up to the discreteness of the weighted empirical distribution function
    assert np.average(rif, weights=w) == pytest.approx(est.weighted_quantile(y, w, 0.5), abs=1e-3)
    X = np.column_stack([np.ones(n), g])
    b = np.linalg.lstsq(X * np.sqrt(w)[:, None], rif * np.sqrt(w), rcond=None)[0]
    assert b[1] == pytest.approx(0.2, abs=0.04)
