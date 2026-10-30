"""Paper 4 PPML triple differences on simulated data with known parameters
(preregistration/p4_missing_juniors.md sections 6.1, 6.2, 13 checks 1-2): beta_1 with
cell x age x calendar-quarter, state x age x quarter and state x industry x quarter effects (H1),
beta_2 with occupation x age, age x year and occupation x year effects (H2), the restricted fit and
one-step score used by the randomisation tests, the event-study reference set, binned level
effects (S6) and the offset form used for Wu's split (robustness 18)."""
import numpy as np
import pyfixest as pf
import pytest

from ailabor.analysis import p4_dryrun as dr
from ailabor.analysis import p4_estimators as est
from ailabor.analysis import p4_sim as sim


@pytest.fixture(scope="module")
def h1():
    return dr.H1Setup(n_states=8, n_ind=60)


@pytest.fixture(scope="module")
def acs():
    return dr.ACSSetup(scale=0.3)


def test_h1_recovers_beta(h1):
    """Mean of beta_1 hat over replications within 3 Monte Carlo SE of 2 Delta (phi = 3), and
    the CR1 interval covers in most replications."""
    rng = np.random.default_rng(11)
    b, cov = [], []
    for _ in range(25):
        y = sim.panel_outcome(h1.lay, 0.09, rng, phi=3.0)
        r = est.ppml(h1.lay.cells.assign(y=y), "y", ["x"], dr.H1_FE, "unit")
        b.append(r["beta"])
        cov.append(r["lo95"] <= 0.09 <= r["hi95"])
    b = np.array(b)
    assert abs(b.mean() - 0.09) < 3 * b.std(ddof=1) / np.sqrt(len(b))
    assert np.mean(cov) >= 0.8


def test_h2_recovers_beta(acs):
    rng = np.random.default_rng(12)
    b = []
    for _ in range(25):
        draw = sim.acs_outcome(acs.lay, -0.09, 0.0, rng, replicates=0, persons=False)
        b.append(est.ppml(acs.lay.cells.assign(N=draw.N), "N", ["x"], dr.H2_FE, "occ")["beta"])
    b = np.array(b)
    assert abs(b.mean() + 0.09) < 3 * b.std(ddof=1) / np.sqrt(len(b))


def test_restricted_fit_solves_fe_equations(h1):
    """The restricted fit's residuals sum to zero within every fixed-effect group (the Poisson
    likelihood equations for the effects)."""
    y = sim.panel_outcome(h1.lay, 0.0, np.random.default_rng(3), phi=1.0)
    d = h1.lay.cells.assign(y=y)
    pos, mu0 = est.ppml_restricted(d, "y", dr.H1_FE)
    r = y[pos] - mu0
    for c in h1.codes:
        tot = np.bincount(c[pos], weights=r)
        scale = np.bincount(c[pos], weights=y[pos]) + 1
        assert np.max(np.abs(tot) / scale) < 1e-5


def test_score_is_exact_at_the_estimate(h1):
    """With the offset beta_hat x, the fixed-effects-only fit reproduces the unrestricted fit,
    so the exposure score sum_u E_u s_u is zero: the one-step score uses the exact x'(y - mu)."""
    y = sim.panel_outcome(h1.lay, 0.045, np.random.default_rng(4), phi=1.0)
    d = h1.lay.cells.assign(y=y)
    b = est.ppml(d, "y", ["x"], dr.H1_FE, "unit")["beta"]
    d["off"] = b * d.x
    pos, mu = est.ppml_restricted(d, "y", dr.H1_FE, offset="off")
    ck = [c[pos] for c in h1.codes]
    s, h = est.onestep_units(y[pos], mu, h1.D[pos], h1.unit[pos], [ck[0], ck[2]],
                             G=len(h1.lay.E_unit))
    assert abs(h1.lay.E_unit @ s) / np.sqrt(h1.lay.E_unit ** 2 @ h) < 1e-4


def test_onestep_close_to_estimate(h1):
    """The one-step estimate from the restricted fit is within one CR1 standard error of the PPML
    estimate (it is the randomisation statistic; any statistic gives an exact test, this checks
    that it measures beta; its information term ignores the state x age x quarter effects that
    cross industries, so it is not the full Newton step)."""
    rng = np.random.default_rng(5)
    diffs = []
    for _ in range(5):
        y = sim.panel_outcome(h1.lay, 0.045, rng, phi=1.0)
        d = h1.lay.cells.assign(y=y)
        m = est.ppml(d, "y", ["x"], dr.H1_FE, "unit")
        pos, mu0 = est.ppml_restricted(d, "y", dr.H1_FE)
        ck = [c[pos] for c in h1.codes]
        s, h = est.onestep_units(y[pos], mu0, h1.D[pos], h1.unit[pos], [ck[0], ck[2]],
                                 G=len(h1.lay.E_unit))
        diffs.append(((h1.lay.E_unit @ s) / (h1.lay.E_unit ** 2 @ h) - m["beta"]) / m["se"])
    assert np.max(np.abs(diffs)) < 1.0


def test_event_study_needs_a_reference_year(h1):
    """With cell x age x calendar-quarter effects, one reference quarter leaves three event
    dummies collinear (pyfixest drops them); the 2019 reference year identifies all of them."""
    y = sim.panel_outcome(h1.lay, 0.0, np.random.default_rng(6))
    d = h1.lay.cells.assign(y=y)
    one = est.event_columns(d, "t", sim.QWI_REF)
    m = pf.fepois("y ~ " + " + ".join(one) + " | " + " + ".join(dr.H1_FE), data=d[d.y.notna()])
    assert len(m.coef()) == len(one) - 3
    d2 = h1.lay.cells.assign(y=y)
    four = est.event_columns(d2, "t", sim.QWI_REFS)
    m2 = pf.fepois("y ~ " + " + ".join(four) + " | " + " + ".join(dr.H1_FE),
                   data=d2[d2.y.notna()])
    assert len(m2.coef()) == len(four)


def test_event_study_recovers_planted_pretrend(acs):
    """H2 event study: with a planted linear pre-trend lambda e J (year - 2019) and no effect,
    the mean coefficients follow lambda (year - 2019)."""
    rng = np.random.default_rng(7)
    lam = 0.02
    B = []
    for _ in range(15):
        draw = sim.acs_outcome(acs.lay, 0.0, 0.0, rng, pretrend2=lam, replicates=0,
                               persons=False)
        d = acs.lay.cells.assign(N=draw.N)
        cols = est.event_columns(d, "year", sim.ACS_REF, exposure="e")
        B.append(est.ppml(d, "N", cols, dr.H2_FE, "occ")["coef"][cols].to_numpy())
    B = np.array(B)
    years = np.array([int(c[3:]) for c in cols])
    np.testing.assert_allclose(B.mean(axis=0), lam * (years - 2019), atol=0.02)


def test_binned_level_effects(acs):
    """S6 / binned levels: with a planted effect beta e, the quintile-bin x Post x J
    coefficients (reference: bottom quintile) increase across bins."""
    rng = np.random.default_rng(8)
    bins = est.weighted_quantile_bins(acs.e, acs.lay.exposure.occ_emp, 5)
    draw = sim.acs_outcome(acs.lay, 0.2, 0.0, rng, replicates=0, persons=False)
    d = acs.lay.cells.assign(N=draw.N)
    cols = est.bin_columns(d, bins, "occ")
    b = est.ppml(d, "N", cols, dr.H2_FE, "occ")["coef"][cols].to_numpy()
    assert np.all(np.diff(b) > -0.02) and b[-1] > b[0] + 0.1


def test_offset_gives_rate(h1):
    """Robustness 18 (Wu's split): PPML of hires with offset log(base) estimates the effect on
    the hire rate; planting the effect on the base only gives a zero rate effect."""
    rng = np.random.default_rng(9)
    c = h1.lay.cells
    base = np.exp(rng.normal(3, 0.5, len(c)) + 0.05 * c.x.to_numpy())
    y = rng.poisson(base * 0.1).astype(float)
    d = c.assign(y=y, lbase=np.log(base))
    r = est.ppml(d, "y", ["x"], dr.H1_FE, "unit", offset="lbase")
    assert abs(r["beta"]) < 3 * r["se"]
    r2 = est.ppml(d, "y", ["x"], dr.H1_FE, "unit")
    assert abs(r2["beta"] - 0.05) < 3 * r2["se"]
