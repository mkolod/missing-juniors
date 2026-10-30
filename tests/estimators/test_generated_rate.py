"""Paper 4 robustness 9, the rate-sensitivity control as a generated regressor
(preregistration/p4_missing_juniors.md section 6.5, 13 check 4): step 1 recovers each industry's
sensitivity of the junior-senior hires gap to the 2-year yield; step 2 removes the bias that the
correlated rate exposure puts into beta_1; the two-step pairs bootstrap (industries resampled,
both steps refitted) tracks the sampling spread of beta_1."""
import numpy as np
import pytest

from ailabor.analysis import p4_estimators as est
from ailabor.analysis import p4_sim as sim

EST_W = sim.QWI_PRE + sim.QWI_POST


@pytest.fixture(scope="module")
def lay():
    return sim.rate_layout(4, n_ind=60)


def test_step1_recovers_rho(lay):
    y = sim.rate_outcome(lay, 0.0, np.random.default_rng(1))
    rho = est.rate_sensitivity(lay.cells, y, sim.RATE_PRE)
    assert np.corrcoef(rho, lay.rho)[0, 1] > 0.8
    assert np.mean(rho - lay.rho) == pytest.approx(0, abs=0.01)


def test_two_step_removes_rate_bias(lay):
    """beta_1 = 0 planted; the rate exposure is correlated with E (corr -0.4), so the estimate
    without the control is shifted by the rate rise; with rho_hat x Post x J it is centred on 0."""
    rng = np.random.default_rng(2)
    c = est.national_fe(lay.cells.copy())
    naive, two = [], []
    msk = c.t.isin(EST_W).to_numpy()
    for _ in range(15):
        y = sim.rate_outcome(lay, 0.0, rng)
        naive.append(est.ppml(c[msk].assign(y=y[msk]), "y", ["x"],
                              ["fe_iaq", "fe_at", "fe_it"], "unit")["beta"])
        two.append(est.two_step_fit(c, y, sim.RATE_PRE, EST_W, est.fe_cols_of(c))["beta"])
    naive, two = np.array(naive), np.array(two)
    assert abs(two.mean()) < 3 * two.std(ddof=1) / np.sqrt(len(two)) + 0.005
    assert abs(naive.mean()) > abs(two.mean())


def test_two_step_bootstrap_tracks_spread(lay):
    """Bootstrap SE within a factor 0.6-1.6 of the Monte Carlo sd of the two-step beta_1
    (20 replications, B = 49: a smoke-level check; the dry run's check 4 is the real one)."""
    rng = np.random.default_rng(3)
    c = est.national_fe(lay.cells.copy())
    b, se = [], []
    for _ in range(20):
        y = sim.rate_outcome(lay, 0.045, rng)
        r = est.two_step_bootstrap(c, y, sim.RATE_PRE, EST_W, est.national_fe, 49, rng)
        b.append(r["beta"])
        se.append(r["se_boot"])
    ratio = np.mean(se) / np.std(b, ddof=1)
    assert 0.6 < ratio < 1.6


def test_occupation_analogue():
    mix = np.array([[0.5, 0.5, 0.0], [0.0, 0.2, 0.8]])
    np.testing.assert_allclose(est.occupation_rate_sensitivity(mix, np.array([1.0, 2.0, 4.0])),
                               [1.5, 3.6])
