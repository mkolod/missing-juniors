"""Paper 4 estimators added for the author's decisions of 2026-11-01 on the dry run (PR #124),
on simulated data with known parameters:

- item 1: Rambachan-Roth with the excluded years as (a) inserted periods without variance
  inflation ("zero") or (b) one step with M-bar scaled by elapsed steps ("step"): a planted linear
  pre-trend continuing through the gap is covered at M-bar = 1, and the interval is bounded within
  the wide grid (the first run's "inflate" treatment is not, with no pre-trend);
- item 2: the bootstrap-calibrated joint pre-trend test for PPML (restricted wild score
  bootstrap): size under parallel trends, power under a planted trend, and k = 1 identity with the
  S2 score bootstrap;
- item 3: the year-clustered step-1 standard errors and the regression calibration of rho_hat;
- item 4: the size-matched S1 placebo pool.
"""
import os
import shutil

import numpy as np
import pandas as pd
import pytest

from ailabor.analysis import p4_dryrun as dr
from ailabor.analysis import p4_estimators as est
from ailabor.analysis import p4_sim as sim

needs_r = pytest.mark.skipif(os.environ.get("CI") == "true" or shutil.which("Rscript") is None,
                             reason="needs the build machine's R and renv library")

# ---------------------------------------------------------------------------- item 1

REL = np.array([-4, -3, -2, -1, 4, 5])          # ACS: years from 2019 of the coefficients


def _frame(lam, sd, reps, seed):
    rng = np.random.default_rng(seed)
    V = np.diag(np.full(len(REL), sd ** 2))
    rows = []
    for rep in range(reps):
        b = lam * REL + rng.normal(0, sd, len(REL))
        rows.append({"rep": rep, "n_pre": 4, **{f"b{i}": b[i] for i in range(len(b))},
                     **{f"V{i}": v for i, v in enumerate(V.ravel())}})
    return pd.DataFrame(rows)


@needs_r
@pytest.mark.parametrize("mode", ["zero", "step"])
def test_gap_variants_cover_trend_and_are_bounded(mode):
    es = _frame(0.045, 0.01, 20, 11)
    r = est.rm_intervals(es, mbar=(1.0,), n_gap=3, mode=mode, grid="wide")
    cover = ((r.lb <= 0) & (0 <= r.ub)).mean()
    assert r.lb.notna().all()
    assert cover >= 0.9
    assert r.edge.astype(bool).mean() <= 0.1
    # the bound scales with the gap: one unscaled step does not cover the trend
    one = est.rm_intervals(es, mbar=(1.0,), n_gap=0, mode="step", grid="wide")
    assert ((one.lb <= 0) & (0 <= one.ub)).mean() <= 0.5


@needs_r
def test_gap_variants_bounded_without_trend_inflate_is_not():
    es = _frame(0.0, 0.01, 6, 12)
    out = {m: est.rm_intervals(es, mbar=(1.0,), n_gap=3, mode=m, grid="wide")
           for m in ("zero", "step", "inflate")}
    for m in ("zero", "step"):
        assert not out[m].edge.astype(bool).any()
        assert ((out[m].lb <= 0) & (0 <= out[m].ub)).all()
    assert out["inflate"].edge.astype(bool).mean() >= 0.5
    # (a) and (b) restrict the same identified set: their widths agree to within 25%
    w = {m: (out[m].ub - out[m].lb).to_numpy() for m in ("zero", "step")}
    assert np.all(np.abs(w["zero"] / w["step"] - 1) < 0.25)


@needs_r
def test_wide_grid_contains_default_grid():
    es = _frame(0.0, 0.01, 2, 13)
    d = est.rm_intervals(es, mbar=(1.0,), n_gap=3, mode="step", grid="default")
    w = est.rm_intervals(es, mbar=(1.0,), n_gap=3, mode="step", grid="wide")
    assert (w.ub - w.lb >= d.ub - d.lb - 1e-9).all()


# ---------------------------------------------------------------------------- item 2


@pytest.fixture(scope="module")
def h1_small():
    S = dr.H1Setup(n_states=4, n_ind=60)
    c = S.lay.cells.copy()
    cols = est.event_columns(c, "t", sim.QWI_REFS, exposure="E")
    pre = [k for k in cols if int(k[3:]) < sim.QWI_REFS[0]]
    post = [k for k in cols if k not in pre]
    return S, c, pre, post


def _pretest(S, c, pre, post, y, rng):
    d = c.assign(y=y)
    pos, mu0 = est.ppml_restricted(d, "y", dr.H1_FE, x=post)
    codes = [k[pos] for k in S.codes]
    xt = est.partial_out_on(c[pre].to_numpy()[pos], c[post].to_numpy()[pos], codes, mu0)
    return est.score_wild_wald(xt, y[pos] - mu0, S.unit[pos], 399, rng)


def test_score_wald_size(h1_small):
    """No pre-trend: the bootstrap-calibrated test rejects near 5% (120 replications; 3-sigma)."""
    S, c, pre, post = h1_small
    rng = np.random.default_rng(21)
    rej = [_pretest(S, c, pre, post, sim.panel_outcome(S.lay, 0.0, rng), rng)["p_boot"] < 0.05
           for _ in range(120)]
    assert abs(np.mean(rej) - 0.05) <= 3 * np.sqrt(0.05 * 0.95 / 120)


def test_score_wald_power(h1_small):
    S, c, pre, post = h1_small
    rng = np.random.default_rng(22)
    rej = [_pretest(S, c, pre, post, sim.panel_outcome(S.lay, 0.0, rng, pretrend=1.0),
                    rng)["p_boot"] < 0.05 for _ in range(10)]
    assert np.mean(rej) >= 0.7


def test_score_wald_k1_equals_s2_score_bootstrap():
    rng = np.random.default_rng(23)
    n, G = 3000, 40
    cl = rng.integers(0, G, n)
    x = rng.normal(size=n)
    r = rng.normal(size=n) + 0.3 * rng.normal(size=G)[cl]
    a = est.score_wild_wald(x, r, cl, 999, np.random.default_rng(5))
    b = est.score_wild_bootstrap(x, r, cl, 999, np.random.default_rng(5))
    assert a["lm"] == pytest.approx(b["t_score"] ** 2, rel=1e-10)
    assert a["p_boot"] == pytest.approx(b["p_wild"], abs=1e-12)


def test_partial_out_on_matches_dummy_regression():
    rng = np.random.default_rng(24)
    n = 400
    f1, f2 = rng.integers(0, 7, n), rng.integers(0, 5, n)
    Z = rng.normal(size=(n, 2))
    X = rng.normal(size=(n, 3)) + Z @ rng.normal(size=(2, 3))
    w = rng.uniform(0.5, 2, n)
    got = est.partial_out_on(X, Z, [f1, f2], w)
    D = np.column_stack([np.eye(7)[f1], np.eye(5)[f2][:, 1:], Z])
    sw = np.sqrt(w)[:, None]
    coef = np.linalg.lstsq(D * sw, X * sw, rcond=None)[0]
    np.testing.assert_allclose(got, X - D @ coef, atol=1e-7)


# ---------------------------------------------------------------------------- item 3


@pytest.fixture(scope="module")
def rate_lay():
    return sim.rate_layout(4, n_ind=80)


def test_step1_cluster_se_tracks_error_variance(rate_lay):
    """The year-clustered step-1 SE: mean squared SE within a factor 0.6-1.6 of the variance of
    rho_hat - rho over 10 replications (15 year clusters, so a rough check)."""
    rng = np.random.default_rng(31)
    err, se2 = [], []
    for _ in range(10):
        y = sim.rate_outcome(rate_lay, 0.0, rng)
        rho, s2 = est.rate_sensitivity(rate_lay.cells, y, sim.RATE_PRE, return_se=True)
        err.append(rho - rate_lay.rho)
        se2.append(s2)
    ratio = np.mean(se2) / np.var(np.concatenate(err))
    assert 0.6 < ratio < 1.6


def test_calibrate_rho_removes_attenuation():
    """rho = a + b E + v, rho_hat = rho + e (reliability about 0.5 given E): the slope of rho on
    rho_hat given E is about 0.5, on the calibrated rho_tilde about 1."""
    rng = np.random.default_rng(32)
    n = 4000
    E = rng.normal(size=n)
    rho = -0.02 - 0.008 * E + 0.018 * rng.normal(size=n)
    se2 = np.full(n, 0.018 ** 2) * rng.uniform(0.5, 1.5, n)
    rho_hat = rho + np.sqrt(se2) * rng.normal(size=n)
    til = est.calibrate_rho(rho_hat, se2, E)

    def slope(xx):
        X = np.column_stack([np.ones(n), xx, E])
        return np.linalg.lstsq(X, rho, rcond=None)[0][1]
    assert slope(rho_hat) == pytest.approx(0.5, abs=0.05)
    assert slope(til) == pytest.approx(1.0, abs=0.08)


def test_two_step_calibrated_reduces_bias():
    """beta_1 = 0, 300 industries, rho correlated with E: the uncalibrated two-step estimate keeps
    part of the rate effect (attenuated rho_hat); the calibrated one is centred on 0."""
    lay = sim.rate_layout(4, n_ind=300)
    rng = np.random.default_rng(33)
    c = est.national_fe(lay.cells.copy())
    w = sim.QWI_PRE + sim.QWI_POST
    raw, cal = [], []
    for _ in range(12):
        y = sim.rate_outcome(lay, 0.0, rng)
        raw.append(est.two_step_fit(c, y, sim.RATE_PRE, w, est.fe_cols_of(c))["beta"])
        cal.append(est.two_step_fit(c, y, sim.RATE_PRE, w, est.fe_cols_of(c),
                                    calibrate=True)["beta"])
    mcse = np.std(cal, ddof=1) / np.sqrt(len(cal))
    assert abs(np.mean(cal)) < abs(np.mean(raw))
    assert abs(np.mean(cal)) < 3 * mcse


def test_bootstrap_picks_reproduce_draws(rate_lay):
    c = est.national_fe(rate_lay.cells.copy())
    w = sim.QWI_PRE + sim.QWI_POST
    y = sim.rate_outcome(rate_lay, 0.0, np.random.default_rng(34))
    units = np.sort(c.unit.unique())
    r1 = est.two_step_bootstrap(c, y, sim.RATE_PRE, w, est.national_fe, 5,
                                np.random.default_rng(9))
    g = np.random.default_rng(9)
    picks = [g.choice(units, len(units), replace=True) for _ in range(5)]
    r2 = est.two_step_bootstrap(c, y, sim.RATE_PRE, w, est.national_fe, 5, None, picks=picks)
    np.testing.assert_allclose(r1["draws"], r2["draws"])


# ---------------------------------------------------------------------------- item 4


def test_matched_pools_are_nearest_in_size():
    size = np.exp(np.arange(50) / 10.0)
    pools = est.matched_pools(size, np.array([10, 30]), m=4)
    assert set(pools[0]) == {8, 9, 11, 12}
    assert set(pools[1]) == {28, 29, 31, 32}


def test_matched_ri_size_with_size_dependent_noise():
    """Unit noise falls with size; the group is three small units. Placebo groups from units
    larger than the group's median member over-reject; size-matched groups do not (300 draws)."""
    rng = np.random.default_rng(41)
    n = 300
    size = np.exp(rng.normal(0, 1.2, n))
    h = np.ones(n)
    sd = 0.05 + 0.3 / np.sqrt(size)
    order = np.argsort(size)
    group = np.sort(order[[30, 45, 60]])
    pool_big = np.setdiff1d(np.flatnonzero(size > np.median(size[group])), group)
    pools = est.matched_pools(size, group, m=20)
    old, new = [], []
    for _ in range(300):
        s = sd * rng.normal(size=n)
        old.append(est.ri_group(s, h, group, pool_big, 199, rng)["p_ri"] < 0.05)
        new.append(est.ri_group_matched(s, h, group, pools, 199, rng)["p_ri"] < 0.05)
    band = 3 * np.sqrt(0.05 * 0.95 / 300)
    assert abs(np.mean(new) - 0.05) <= band
    assert np.mean(old) > 0.05 + band


def test_matched_groups_have_distinct_members():
    rng = np.random.default_rng(42)
    pools = [np.array([1, 2, 3]), np.array([2, 3, 4]), np.array([3, 4, 5])]
    s, h = rng.normal(size=8), np.ones(8)
    r = est.ri_group_matched(s, h, np.array([0, 6, 7]), pools, 500, rng)
    assert np.isfinite(r["placebo"]).all() and len(r["placebo"]) == 500


def test_calibrate_rho_split_removes_attenuation():
    """Split-half reliability (candidate F3): rho_a, rho_b with independent errors of twice the
    full-sample error variance; the calibrated rho_tilde has slope about 1 given E."""
    rng = np.random.default_rng(35)
    n = 4000
    E = rng.normal(size=n)
    rho = -0.02 - 0.008 * E + 0.018 * rng.normal(size=n)
    sd = 0.018
    ea, eb = sd * np.sqrt(2) * rng.normal(size=(2, n))
    rho_a, rho_b = rho + ea, rho + eb
    rho_hat = rho + (ea + eb) / 2
    til = est.calibrate_rho_split(rho_hat, rho_a, rho_b, E)
    X = np.column_stack([np.ones(n), til, E])
    assert np.linalg.lstsq(X, rho, rcond=None)[0][1] == pytest.approx(1.0, abs=0.08)


def test_two_step_split_calibration_runs(rate_lay):
    c = est.national_fe(rate_lay.cells.copy())
    y = sim.rate_outcome(rate_lay, 0.0, np.random.default_rng(36))
    r = est.two_step_fit(c, y, sim.RATE_PRE, sim.QWI_PRE + sim.QWI_POST, est.fe_cols_of(c),
                         calibrate="split")
    assert np.isfinite(r["beta"]) and np.isfinite(r["rho_hat"]).all()


# ---------------------------------------------------------------------------- round 2 (2026-11-02)


def test_annualize_keeps_target_and_covariance():
    rng = np.random.default_rng(51)
    k = 27
    A = rng.normal(size=(k, k))
    V = A @ A.T / k
    b = rng.normal(size=k)
    es = pd.DataFrame([{"rep": 0, "n_pre": 16, "n_gap": 12, **{f"b{i}": b[i] for i in range(k)},
                        **{f"V{i}": v for i, v in enumerate(V.ravel())}}])
    a = est.annualize_qwi_es(es).iloc[0]
    bA = np.array([a[f"b{i}"] for i in range(7)])
    lw = np.array([a[f"l{i}"] for i in range(3)])
    assert a["n_pre"] == 4 and a["n_gap"] == 3
    assert bA[0] == pytest.approx(b[:4].mean())
    assert bA[6] == pytest.approx(b[24:27].mean())
    assert lw @ bA[4:] == pytest.approx(b[16:].mean())          # same target as quarterly
    VA = np.array([a[f"V{i}"] for i in range(49)]).reshape(7, 7)
    assert VA[0, 0] == pytest.approx(V[:4, :4].sum() / 16)


@needs_r
def test_annual_bound_covers_trend_and_is_tighter():
    """Quarterly H1 layout with a linear trend of 0.045 a year, constant within years (as the
    first run's 2019 reference makes it): the annual bound covers 0 at M-bar = 1 and is narrower
    than the quarterly one (one replication's coefficients, sd 0.03 each)."""
    rng = np.random.default_rng(52)
    yrs = np.r_[np.repeat([-4, -3, -2, -1], 4), np.repeat([4, 5], 4), [6, 6, 6]].astype(float)
    k = len(yrs)
    V = np.diag(np.full(k, 0.03 ** 2))
    rows = []
    for rep in range(4):
        b = 0.045 * yrs + rng.normal(0, 0.03, k)
        rows.append({"rep": rep, "n_pre": 16, "n_gap": 12, **{f"b{i}": b[i] for i in range(k)},
                     **{f"V{i}": v for i, v in enumerate(V.ravel())}})
    es = pd.DataFrame(rows)
    q = est.rm_intervals(es, mbar=(1.0,), n_gap=12, mode="step", grid="wide")
    a = est.rm_intervals(est.annualize_qwi_es(es), mbar=(1.0,), n_gap=3, mode="step",
                         grid="wide")
    assert ((a.lb <= 0) & (0 <= a.ub)).all()
    assert ((a.ub - a.lb).to_numpy() < (q.ub - q.lb).to_numpy()).all()


def test_ri_group_interval_inverts_the_test():
    rng = np.random.default_rng(53)
    pl = rng.normal(size=999)
    lo, hi = est.ri_group_interval(0.3, pl, 0.05)
    s, h = np.zeros(1000), np.ones(1000)

    def p_at(b0):
        return (1 + np.sum(np.abs(pl) >= abs(0.3 - b0) - 1e-15)) / 1000
    assert p_at(lo + 1e-9) > 0.05 and p_at(hi - 1e-9) > 0.05
    assert p_at(lo - 1e-6) <= 0.05 and p_at(hi + 1e-6) <= 0.05
    del s, h


def test_ri_group_interval_coverage_exchangeable():
    """Group and placebo statistics exchangeable (same noise): the 95% interval covers the
    planted shift in about 95% of 600 draws (3-sigma band)."""
    rng = np.random.default_rng(54)
    cov = []
    for _ in range(600):
        noise = rng.normal(size=1000)
        lo, hi = est.ri_group_interval(0.7 + noise[0], noise[1:], 0.05)
        cov.append(lo <= 0.7 <= hi)
    assert abs(np.mean(cov) - 0.95) <= 3 * np.sqrt(0.95 * 0.05 / 600)


def test_wls_pretest_size_and_power():
    """H3 WLS event study on a small ACS layout: the bootstrap-calibrated pre-test rejects near
    5% without a pre-trend (120 replications; 3-sigma) and nearly always with a strong one."""
    lay = sim.acs_layout(4, n_occ=60, scale=0.4)
    pers = sim.acs_outcome(lay, 0.0, 0.0, np.random.default_rng([4, 601]),
                           replicates=0).persons.reset_index(drop=True)
    p = pers.copy()
    cols = est.event_columns(p, "year", sim.ACS_REF, exposure="e")
    Z, names, nested, cl, w = est.h3_design(p, cols)
    m = est.NestedFEWLS(Z, names, 4, nested, cl, w, cv3=False)
    rng = np.random.default_rng(55)
    rej = []
    for _ in range(120):
        y = sim.h3_outcome(pers, len(lay.cells), 0.0, rng)
        xt, rw = est.wls_pretest_scores(m, y, 4)
        rej.append(est.score_wild_wald(xt, rw, pers.occ.to_numpy(), 399, rng)["p_boot"] < 0.05)
    assert abs(np.mean(rej) - 0.05) <= 3 * np.sqrt(0.05 * 0.95 / 120)
    pw = []
    for _ in range(10):
        y = sim.h3_outcome(pers, len(lay.cells), 0.0, rng, pretrend3=0.1)
        xt, rw = est.wls_pretest_scores(m, y, 4)
        pw.append(est.score_wild_wald(xt, rw, pers.occ.to_numpy(), 399, rng)["p_boot"] < 0.05)
    assert np.mean(pw) >= 0.7


def test_wls_pretest_score_is_exact_fwl():
    """Frisch-Waugh: the unrestricted pre coefficients equal (X~' W X~)^-1 S, with S the score
    at the restricted fit, exactly (the WLS score test is built on the right pieces)."""
    lay = sim.acs_layout(4, n_occ=40, scale=0.4)
    pers = sim.acs_outcome(lay, 0.0, 0.0, np.random.default_rng([4, 601]),
                           replicates=0).persons.reset_index(drop=True)
    p = pers.copy()
    cols = est.event_columns(p, "year", sim.ACS_REF, exposure="e")
    Z, names, nested, cl, w = est.h3_design(p, cols)
    m = est.NestedFEWLS(Z, names, 4, nested, cl, w, cv3=False)
    y = sim.h3_outcome(pers, len(lay.cells), 0.0, np.random.default_rng(56), pretrend3=0.2)
    xt, rw = est.wls_pretest_scores(m, y, 4)
    fe = m.fit(y, vcov=False)
    S = xt.T @ rw
    b = np.linalg.solve(xt.T @ (xt * m.w[:, None]), S)
    np.testing.assert_allclose(b, fe["coef"][:4], rtol=1e-6, atol=1e-9)


def test_h2_ppml_pretest_size():
    """H2 PPML event study, small ACS layout (60 occupations): bootstrap pre-test size near 5%."""
    lay = sim.acs_layout(4, n_occ=60, scale=0.4)
    c = lay.cells.copy()
    cols = est.event_columns(c, "year", sim.ACS_REF, exposure="e")
    pre = [k for k in cols if int(k[3:]) < sim.ACS_REF]
    post = [k for k in cols if k not in pre]
    codes = [c[f].to_numpy() for f in dr.H2_FE]
    rng = np.random.default_rng(57)
    rej = []
    for _ in range(120):
        N = sim.acs_outcome(lay, 0.0, 0.0, rng, replicates=0, persons=False).N
        d = c.assign(N=N)
        pos, mu0 = est.ppml_restricted(d, "N", dr.H2_FE, x=post)
        xt = est.partial_out_on(c[pre].to_numpy()[pos], c[post].to_numpy()[pos],
                                [k[pos] for k in codes], mu0)
        rej.append(est.score_wild_wald(xt, N[pos] - mu0, c.occ.to_numpy()[pos], 399,
                                       rng)["p_boot"] < 0.05)
    assert abs(np.mean(rej) - 0.05) <= 3 * np.sqrt(0.05 * 0.95 / 120)
