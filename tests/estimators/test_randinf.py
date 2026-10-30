"""Paper 4 randomisation inference (preregistration/p4_missing_juniors.md sections 6.4, 7, 13
checks 1, 2 and 5): permutation of exposure across units with the one-step statistic (size,
inversion), the S1 placebo-group test, and the S2 restricted wild score bootstrap with Webb
weights (size)."""
import numpy as np
import pytest

from ailabor.analysis import p4_dryrun as dr
from ailabor.analysis import p4_estimators as est
from ailabor.analysis import p4_sim as sim


def test_ri_pvalue_bounds_and_identity():
    rng = np.random.default_rng(1)
    E = rng.normal(size=50)
    s = rng.normal(size=50)
    h = rng.uniform(1, 2, 50)
    r = est.ri_permutation(E, s, h, 999, rng)
    assert 1 / 1000 <= r["p_ri"] <= 1
    assert r["b_onestep"] == pytest.approx(E @ s / (E * E @ h))


def test_ri_size_under_sharp_null():
    """Unit scores independent of exposure: rejection at 5% close to 5% (400 draws; binomial
    3-sigma band)."""
    rng = np.random.default_rng(2)
    E = rng.normal(size=80)
    h = rng.uniform(0.5, 3, 80)
    rej = [est.ri_permutation(E, rng.normal(size=80) * np.sqrt(h), h, 199, rng)["p_ri"] < 0.05
           for _ in range(400)]
    assert abs(np.mean(rej) - 0.05) < 3 * np.sqrt(0.05 * 0.95 / 400)


@pytest.fixture(scope="module")
def h3_small():
    lay = sim.acs_layout(4, n_occ=60, scale=0.4)
    pers = sim.acs_outcome(lay, 0.0, 0.0, np.random.default_rng([4, 601]),
                           replicates=0).persons.reset_index(drop=True)
    Z, names, nested, cl, w = est.h3_design(pers, ["x"])
    m = est.NestedFEWLS(Z, names, 1, nested, cl, w)
    return lay, pers, m


def _h3_scores(lay, pers, m, y, b0=0.0):
    x = pers.x.to_numpy()
    yt = est.partial_out(y - b0 * x, m.nested, m.w)[:, 0]
    fitted = m.restricted_fitted(yt)
    D = pers.age.to_numpy() * pers.post.to_numpy().astype(float)
    return est.onestep_units(yt, fitted, D, pers.occ.to_numpy(), m.nested, w=m.w, linear=True,
                             G=len(lay.occ))


def test_h3_ri_size(h3_small):
    lay, pers, m = h3_small
    rng = np.random.default_rng(3)
    rej = []
    for _ in range(200):
        y = sim.h3_outcome(pers, len(lay.cells), 0.0, rng)
        s, h = _h3_scores(lay, pers, m, y)
        rej.append(est.ri_permutation(lay.occ.e.to_numpy(), s, h, 199, rng)["p_ri"] < 0.05)
    assert np.mean(rej) <= 0.05 + 3 * np.sqrt(0.05 * 0.95 / 200)


def test_h3_ri_inversion_covers(h3_small):
    """The inverted randomisation interval covers the planted beta_3 in most replications and
    is of the order of the CV3 interval."""
    lay, pers, m = h3_small
    rng = np.random.default_rng(4)
    E = lay.occ.e.to_numpy()
    cover, ratio = [], []
    for k in range(20):
        y = sim.h3_outcome(pers, len(lay.cells), 0.06, rng)
        t = m.tidy(m.fit(y))
        grid = np.linspace(t["beta"] - 4 * t["se"], t["beta"] + 4 * t["se"], 41)
        h = _h3_scores(lay, pers, m, y)[1]
        ci = est.ri_invert(E, lambda b0, y=y: _h3_scores(lay, pers, m, y, b0)[0], h, grid, 199,
                           seed=k)
        cover.append(ci["lo"] <= 0.06 <= ci["hi"])
        ratio.append((ci["hi"] - ci["lo"]) / (t["hi95"] - t["lo95"]))
    assert np.mean(cover) >= 0.8
    assert 0.5 < np.median(ratio) < 2.0


def test_s1_group_test_size():
    """S1: a group of three units against placebo groups from a pool; size under exchangeable
    unit scores."""
    rng = np.random.default_rng(5)
    rej = []
    for _ in range(300):
        s = rng.normal(size=100)
        h = np.ones(100)
        rej.append(est.ri_group(s, h, np.array([0, 1, 2]), np.arange(3, 100), 199,
                                rng)["p_ri"] < 0.05)
    assert abs(np.mean(rej) - 0.05) < 3 * np.sqrt(0.05 * 0.95 / 300)


def test_s1_onestep_matches_refit():
    """H2 S1: the one-step group estimate is close to the PPML group-indicator estimate."""
    S = dr.ACSSetup(scale=0.3)
    r, _ = dr.h2_rep(S, 0.0, np.random.default_rng(6), sdr=False, beta_s1=0.1, s1_fit=True)
    assert r["s1_b_onestep"] == pytest.approx(r["s1_beta"], abs=0.01)


def test_webb_weights():
    assert np.mean(est.WEBB) == pytest.approx(0)
    assert np.mean(est.WEBB ** 2) == pytest.approx(1)


def test_s2_wild_score_size():
    """S2 (20 sector clusters): the restricted wild score bootstrap rejects near 5% under no
    effect (small layout, 150 replications; binomial 3-sigma band)."""
    S = dr.S2Setup(n_states=10)
    rng = np.random.default_rng(7)
    rej = [dr.s2_rep(S, 0.0, rng)["p_wild"] < 0.05 for _ in range(150)]
    assert np.mean(rej) <= 0.05 + 3 * np.sqrt(0.05 * 0.95 / 150)


def test_s2_wild_score_power():
    S = dr.S2Setup(n_states=10)
    rng = np.random.default_rng(8)
    rej = [dr.s2_rep(S, 0.5, rng)["p_wild"] < 0.05 for _ in range(20)]
    assert np.mean(rej) >= 0.7
