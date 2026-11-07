"""Paper 4 test of record for H1 and H2 (author decision P4-a, docs/decisions.md 2026-11-05): the
restricted wild score bootstrap (Kline-Santos 2012, Webb weights, clusters = units; section 7) and
the 90/95% intervals that invert it (`p4_estimators.ppml_wild_record`), on simulated data with
known parameters: agreement with the S2 bootstrap and with an analytic score interval, size under
the null, power against a planted effect, coverage of the inverted interval, and the agreement of
the interval with the test."""
import numpy as np
import pytest

from ailabor.analysis import p4_dryrun as dr
from ailabor.analysis import p4_estimators as est
from ailabor.analysis import p4_sim as sim


def test_crit_matches_pvalue_and_s2_bootstrap():
    """With the same rng state the weights equal score_wild_bootstrap's, so p is identical; and
    p >= alpha exactly when |t| <= c_alpha."""
    rng = np.random.default_rng(31)
    n, G, B = 4000, 60, 999
    cl = rng.integers(0, G, n)
    x = rng.normal(size=n)
    for k in range(40):
        r = rng.normal(size=n) + 0.4 * rng.normal(size=G)[cl] + 0.02 * k * x
        a = est.score_wild_bootstrap(x, r, cl, B, np.random.default_rng([5, k]))
        W = est.wild_draws(G, B, np.random.default_rng([5, k]))
        b = est.score_wild_crit(x, r, cl, W, (0.05, 0.10))
        assert b["t_score"] == pytest.approx(a["t_score"], rel=1e-12)
        assert b["p_wild"] == pytest.approx(a["p_wild"], abs=1e-12)
        for al in (0.05, 0.10):
            assert (b["p_wild"] >= al) == (abs(b["t_score"]) <= b["crit"][al])


def _linear(seed, G=400, beta=0.3):
    rng = np.random.default_rng(seed)
    m = rng.integers(5, 40, G)
    cl = np.repeat(np.arange(G), m)
    x = rng.normal(size=len(cl)) + 0.5 * rng.normal(size=G)[cl]
    y = beta * x + rng.normal(size=G)[cl] * 0.8 + rng.normal(size=len(cl))
    return x, y, cl


def test_linear_inversion_matches_analytic_score_interval():
    """Linear model without fixed effects: t(b0) = sum_g (A_g - b0 C_g) / sqrt(sum (A_g -
    b0 C_g)^2) with A_g = sum x y, C_g = sum x^2 over cluster g. With 400 clusters the bootstrap
    critical values are close to z, so the inverted interval is close to the analytic interval
    {b0 : t(b0)^2 <= z^2}, the roots of a quadratic; every endpoint solves |t| = c_alpha."""
    from scipy import stats
    x, y, cl = _linear(32)
    G = cl.max() + 1
    W = est.wild_draws(G, 999, np.random.default_rng(1))
    A, C = np.bincount(cl, x * y), np.bincount(cl, x * x)
    b_hat = A.sum() / C.sum()
    se = np.sqrt(np.sum((A - b_hat * C) ** 2)) / C.sum()

    def stat(b0):
        return est.score_wild_crit(x, y - b0 * x, cl, W, (0.05, 0.10))

    ci = est.wild_invert(stat, b_hat, se)
    for lev, a in ((95, 0.05), (90, 0.10)):
        z2 = stats.norm.ppf(1 - a / 2) ** 2
        # (sA - b sC)^2 = z2 * sum (A - b C)^2  ->  quadratic in b
        sA, sC = A.sum(), C.sum()
        qa = sC ** 2 - z2 * np.sum(C * C)
        qb = -2 * sA * sC + 2 * z2 * np.sum(A * C)
        qc = sA ** 2 - z2 * np.sum(A * A)
        lo, hi = np.sort(np.roots([qa, qb, qc]).real)
        width = hi - lo
        assert ci[f"lo{lev}"] == pytest.approx(lo, abs=0.03 * width)
        assert ci[f"hi{lev}"] == pytest.approx(hi, abs=0.03 * width)
        for key in ("lo", "hi"):
            r = stat(ci[f"{key}{lev}"])
            assert abs(r["t_score"]) == pytest.approx(r["crit"][a], abs=1e-3)
    assert ci["lo95"] < ci["lo90"] < b_hat < ci["hi90"] < ci["hi95"]


def test_open_side_is_reported():
    """A statistic that never rejects on one side gives an open endpoint (nan, edge flag)."""
    def stat(b0):
        t = max(b0, 0.0) * 10.0
        return {"t_score": t, "crit": {0.05: 2.0, 0.10: 1.7}}

    ci = est.wild_invert(stat, 0.0, 0.1)
    assert np.isnan(ci["lo95"]) and ci["edge"]["lo95"]
    assert ci["hi95"] == pytest.approx(0.2, abs=1e-4) and not ci["edge"]["hi95"]


@pytest.fixture(scope="module")
def acs():
    return sim.acs_layout(7, n_occ=120, scale=0.3)


def _draw(lay, beta, rng):
    N = sim.acs_outcome(lay, beta, 0.0, rng, replicates=0, persons=False).N
    return lay.cells.assign(N=N)


def test_ppml_p_equals_s2_bootstrap_at_zero(acs):
    d = _draw(acs, 0.0, np.random.default_rng(33))
    rec = est.ppml_wild_record(d, "N", "x", dr.H2_FE, "occ", 0.0, 1.0, 999,
                               np.random.default_rng(9), levels=())
    pos, mu0 = est.ppml_restricted(d, "N", dr.H2_FE)
    xt = est.partial_out(d.x.to_numpy()[pos], [d[f].to_numpy()[pos] for f in dr.H2_FE], mu0)
    wb = est.score_wild_bootstrap(xt[:, 0], d.N.to_numpy()[pos] - mu0, d.occ.to_numpy()[pos],
                                  999, np.random.default_rng(9))
    assert rec["p"] == pytest.approx(wb["p_wild"], abs=1e-12)
    assert rec["t_score"] == pytest.approx(wb["t_score"], rel=1e-8)


def test_ppml_size_under_null(acs):
    """beta_2 = 0: rejection at 5% within the binomial 3-sigma band (300 replications)."""
    rng = np.random.default_rng(34)
    rej = [est.ppml_wild_record(_draw(acs, 0.0, rng), "N", "x", dr.H2_FE, "occ", 0.0, 1.0, 199,
                                rng, levels=())["p"] < 0.05 for _ in range(300)]
    assert abs(np.mean(rej) - 0.05) < 3 * np.sqrt(0.05 * 0.95 / 300)


def test_ppml_power_against_planted_effect(acs):
    """beta_2 = 2 Delta = 0.09 (about 4 SE on this layout): rejection in at least 80%."""
    rng = np.random.default_rng(35)
    rej = [est.ppml_wild_record(_draw(acs, 0.09, rng), "N", "x", dr.H2_FE, "occ", 0.0, 1.0, 199,
                                rng, levels=())["p"] < 0.05 for _ in range(40)]
    assert np.mean(rej) >= 0.8


def test_ppml_inverted_interval_covers_and_agrees_with_test(acs):
    """beta_2 = 0.045: the inverted 95% interval covers the truth (60 replications, at least
    0.85, the 3-sigma edge of 0.95), excludes 0 exactly when p < 0.05, nests the 90% interval and
    is of the width of the CR1 interval (many clusters)."""
    rng = np.random.default_rng(36)
    cover, ratio = [], []
    for k in range(60):
        d = _draw(acs, 0.045, rng)
        m = est.ppml(d, "N", ["x"], dr.H2_FE, "occ")
        r = est.ppml_wild_record(d, "N", "x", dr.H2_FE, "occ", m["beta"], m["se"], 399,
                                 np.random.default_rng([36, k]))
        cover.append(r["lo95"] <= 0.045 <= r["hi95"])
        assert (r["p"] < 0.05) == (r["lo95"] > 0 or r["hi95"] < 0)
        assert r["lo95"] <= r["lo90"] < m["beta"] < r["hi90"] <= r["hi95"]
        ratio.append((r["hi95"] - r["lo95"]) / (m["hi95"] - m["lo95"]))
    assert np.mean(cover) >= 0.85
    assert 0.8 < np.median(ratio) < 1.3
