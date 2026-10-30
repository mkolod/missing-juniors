"""Paper 4 section 11 and M1 formulas on a toy panel against hand-computed values (section 13
check 6, exact), plus the reporting machinery: Holm and Benjamini-Hochberg (section 7), the
section 2 labels, the pre-trend gate (section 8), the joint Wald test, SDR standard errors and
replicate factors, exposure quintile bins, and the leave-one-out loop (robustness 16)."""
import numpy as np
import pandas as pd
import pytest
from scipy import stats
from statsmodels.stats.multitest import multipletests

from ailabor.analysis import p4_estimators as est

E = np.array([-0.5, 0.0, 0.4, 1.2])
NJ = np.array([1000.0, 2000.0, 3000.0, 500.0])
EARN = np.array([30_000.0, 35_000.0, 40_000.0, 60_000.0])


def test_missing_jobs_by_hand():
    b = -0.045
    hand = (1 - np.exp(b * 0.4)) * 3000 + (1 - np.exp(b * 1.2)) * 500
    assert est.missing_jobs(b, E, NJ) == pytest.approx(hand, rel=1e-12)
    assert est.missing_jobs(0.0, E, NJ) == 0.0
    assert est.missing_jobs(0.045, E, NJ) < 0       # additional jobs, same formula


def test_wage_bill_by_hand():
    b = -0.045
    hand = (1 - np.exp(b * 0.4)) * 3000 * 40_000 + (1 - np.exp(b * 1.2)) * 500 * 60_000
    assert est.wage_bill(b, E, NJ, EARN) == pytest.approx(hand, rel=1e-12)


def test_magnitude_interval_orders_endpoints():
    lo, hi = est.magnitude_interval(lambda b: est.missing_jobs(b, E, NJ), -0.08, -0.01)
    assert lo == pytest.approx(est.missing_jobs(-0.01, E, NJ))
    assert hi == pytest.approx(est.missing_jobs(-0.08, E, NJ))


def test_lifetime_pv_by_hand():
    hand = sum(0.05 * (10 - t) / 9 * 40_000 / 1.03 ** (t - 1) for t in range(1, 11))
    assert est.lifetime_pv(0.05, 40_000) == pytest.approx(hand, rel=1e-12)
    assert est.lifetime_pv(0.09, 40_000) == pytest.approx(hand * 0.09 / 0.05, rel=1e-12)


def test_pipeline_m1_by_hand():
    N3134 = np.array([800.0, 1500.0, 2400.0, 450.0])
    N2225 = np.array([1000.0, 2000.0, 2000.0, 500.0])
    grp = np.array([0, 0, 1, 1])
    b = -0.045
    r = est.pipeline_m1(b, E, NJ, N3134, N2225, grp)
    d2 = (np.exp(b * 0.4) - 1) * 3000 * 1.2
    d3 = (np.exp(b * 1.2) - 1) * 500 * 0.9
    assert r["total"] == pytest.approx(d2 + d3, rel=1e-12)
    assert r["by_group"][0] == 0.0
    assert r["by_group"][1] == pytest.approx(d2 + d3, rel=1e-12)
    np.testing.assert_allclose(r["pi"], N3134 / N2225)


def test_m1_band_contains_both_endpoints():
    rng = np.random.default_rng(1)
    N3134 = np.array([800.0, 1500.0, 2400.0, 450.0])
    N2225 = np.array([1000.0, 2000.0, 2000.0, 500.0])
    R3 = N3134[:, None] * (1 + 0.02 * rng.normal(size=(4, 80)))
    R2 = N2225[:, None] * (1 + 0.02 * rng.normal(size=(4, 80)))
    band = est.m1_band(-0.08, -0.01, E, NJ, N3134, N2225, R3, R2, 1.96)
    t_lo = est.pipeline_m1(-0.08, E, NJ, N3134, N2225)["total"]
    t_hi = est.pipeline_m1(-0.01, E, NJ, N3134, N2225)["total"]
    assert band.lo.iloc[0] < min(t_lo, t_hi) and band.hi.iloc[0] > max(t_lo, t_hi)
    zero = est.m1_band(-0.08, -0.01, E, NJ, N3134, N2225, np.repeat(N3134[:, None], 80, 1),
                       np.repeat(N2225[:, None], 80, 1), 1.96)
    assert zero.lo.iloc[0] == pytest.approx(min(t_lo, t_hi))
    assert zero.hi.iloc[0] == pytest.approx(max(t_lo, t_hi))


def test_holm_and_bh_match_statsmodels():
    p = [0.01, 0.04, 0.03, 0.2, 0.004]
    np.testing.assert_allclose(est.holm(p), multipletests(p, method="holm")[1])
    np.testing.assert_allclose(est.bh(p), multipletests(p, method="fdr_bh")[1])
    np.testing.assert_allclose(est.holm([0.03, 0.02]), [0.04, 0.04])


def test_decide_labels():
    assert est.decide(-0.08, -0.01, 0.01, 0.045) == "detected"
    assert est.decide(-0.03, 0.02, 0.4, 0.045) == "no difference of practical size"
    assert est.decide(-0.06, 0.01, 0.2, 0.045) == "inconclusive"
    assert est.decide(-0.06, 0.01, 0.08, 0.045, alpha=0.10) == "detected"


def test_pretrend_gate():
    assert est.pretrend_gate(0.01, -0.1, 0.2) == "descriptive"
    assert est.pretrend_gate(0.01, 0.05, 0.2) == "causal"
    assert est.pretrend_gate(0.2, -0.1, 0.2) == "causal"


def test_wald_pre():
    b = np.array([0.1, -0.2])
    V = np.diag([0.01, 0.04])
    W = 0.1 ** 2 / 0.01 + 0.2 ** 2 / 0.04
    assert est.wald_pre(b, V) == pytest.approx(stats.chi2.sf(W, 2))
    assert est.wald_pre(b, V, 50) == pytest.approx(stats.f.sf(W / 2, 2, 50))


def test_sdr():
    assert est.sdr_se(1.0, np.array([1.1, 0.9] * 40)) == pytest.approx(np.sqrt(4 / 80 * 80 * 0.01))
    f = est.sdr_factors(200_000, 2, np.random.default_rng(2))
    assert set(np.round(np.unique(f), 4)) == {0.2929, 1.0, 1.7071}
    assert np.mean((f - 1) ** 2) == pytest.approx(0.25, abs=0.005)


def test_quantile_bins():
    e = np.arange(10.0)
    w = np.ones(10)
    np.testing.assert_array_equal(est.weighted_quantile_bins(e, w, 5),
                                   [0, 0, 1, 1, 2, 2, 3, 3, 4, 4])
    w2 = np.r_[np.ones(9), 9.0]
    assert est.weighted_quantile_bins(e, w2, 2)[-1] == 1
    assert est.weighted_quantile_bins(e, w2, 2)[:9].max() == 0


def test_leave_one_out():
    d = pd.DataFrame({"g": [0, 0, 1, 1, 2], "y": [1.0, 2, 3, 4, 5]})
    r = est.leave_one_out(d, "g", lambda s: {"beta": s.y.mean(), "se": 0.0})
    np.testing.assert_allclose(r.beta, [4.0, 8 / 3, 2.5])


def test_mc_summary_and_pass_checks():
    """The dry-run summary on fabricated replications with known coverage and size."""
    from ailabor.analysis import p4_dryrun as dr
    rng = np.random.default_rng(3)
    cells = {}
    for tr in (0.0, 0.045, -0.045):
        b = tr + rng.normal(0, 0.01, 2000)
        d = pd.DataFrame({"true": tr, "beta": b, "se": 0.01, "lo95": b - 0.0196,
                          "hi95": b + 0.0196, "lo90": b - 0.01645, "hi90": b + 0.01645,
                          "p": 2 * stats.norm.sf(np.abs(b / 0.01)), "p_ri": rng.uniform(size=2000)})
        cells[tr] = dr.mc_summary(d, 0.045)
    assert cells[0.0]["cover95"] == pytest.approx(0.95, abs=0.015)
    assert cells[0.0]["reject"] == pytest.approx(0.05, abs=0.015)
    chk = dr.pass_checks(cells, 0.045)
    assert chk["bias_ok"]
    assert chk["mde"] == pytest.approx((1.96 + 0.8416) * 0.01, rel=1e-3)
    assert chk["power_at_delta"] == pytest.approx(stats.norm.sf(1.96 - 4.5), abs=0.02)


def test_band_rule_two_mcse():
    """Author decision 2026-10-29: a band is missed only beyond 2 MCSE (at the nominal rate)."""
    from ailabor.analysis import p4_dryrun as dr
    m200 = 2 * np.sqrt(0.95 * 0.05 / 200)          # 0.0308
    assert dr.in_band(0.92, 0.93, 0.97, 0.95, 200)
    assert not dr.in_band(0.93 - m200 - 0.001, 0.93, 0.97, 0.95, 200)
    assert dr.in_band(0.075, 0.04, 0.06, 0.05, 200)       # 0.06 + 0.0308 = 0.0908
    assert not dr.in_band(0.095, 0.04, 0.06, 0.05, 200)
    assert dr.in_band(0.01, 0.04, 0.06, 0.05, 200)         # lower edge 0.04 - 0.0308 = 0.0092
    assert not dr.in_band(0.0, 0.04, 0.06, 0.05, 200)
