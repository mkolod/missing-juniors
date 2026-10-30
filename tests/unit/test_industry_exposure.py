"""Paper 4 industry exposure E_i = sum_o s_io e_o (preregistration section 3.2, Q6) and the
shock-level effective sample size (section 6.1)."""
import numpy as np
import pytest

from ailabor.analysis import p4_estimators as est
from ailabor.analysis import p4_sim as sim


def test_staffing_share_aggregation():
    shares = np.array([[0.5, 0.5, 0.0], [0.1, 0.0, 0.9]])
    e = np.array([1.0, -1.0, 2.0])
    np.testing.assert_allclose(est.industry_exposure(shares, e), [0.0, 1.9])


def test_single_occupation_industry_has_its_exposure():
    e = np.array([0.3, -1.2])
    np.testing.assert_allclose(est.industry_exposure(np.eye(2), e), e)


def test_effective_n():
    assert est.shock_effective_n(np.eye(4), np.ones(4)) == pytest.approx(4.0)
    S = np.array([[1.0, 0.0], [1.0, 0.0], [0.0, 1.0]])
    # shock weights 2/3 and 1/3: 1 / (4/9 + 1/9) = 1.8
    assert est.shock_effective_n(S, np.ones(3)) == pytest.approx(1.8)


def test_simulated_exposure_is_standardised():
    ex = sim.simulate_exposure(4)
    assert np.sum(ex.occ_emp * ex.e_occ) == pytest.approx(0, abs=1e-12)
    assert np.sum(ex.occ_emp * ex.e_occ ** 2) == pytest.approx(1, abs=1e-12)
    np.testing.assert_allclose(ex.shares.sum(axis=1), 1)
    np.testing.assert_allclose(ex.E_ind, ex.shares @ ex.e_occ)
    assert 0.3 < ex.meta["sd_E_ind"] < 0.7
