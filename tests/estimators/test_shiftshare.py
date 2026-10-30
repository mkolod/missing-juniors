"""Paper 4 shift-share diagnostics (preregistration/p4_missing_juniors.md section 6.1): the AKM
standard error on simulated shift-share data with exogenous shocks covers near nominal where the
heteroskedasticity-robust one does not; the AKM formula refuses share matrices with more shocks
than units (the H1 industry x occupation case, a question for the author)."""
import numpy as np
import pytest

from ailabor.analysis import p4_estimators as est


def _draw(rng, S, beta):
    shocks = rng.normal(size=S.shape[1])
    x = S @ shocks
    # Residuals share the shares' structure (sector-level unobservables), the AKM setting.
    u = S @ rng.normal(size=S.shape[1]) * 0.5 + rng.normal(size=S.shape[0]) * 0.2
    return beta * x + u, x


def test_akm_coverage():
    rng = np.random.default_rng(1)
    n, J = 300, 30
    S = rng.dirichlet(np.full(J, 0.2), n)
    cov_akm, cov_ehw = [], []
    for _ in range(300):
        y, x = _draw(rng, S, 0.5)
        r = est.akm_se(y, x, None, S)
        cov_akm.append(abs(r["beta"] - 0.5) < 1.96 * r["se_akm"])
        X = np.column_stack([x, np.ones(n)])
        b = np.linalg.lstsq(X, y, rcond=None)[0]
        e = y - X @ b
        A = np.linalg.inv(X.T @ X)
        V = A @ (X.T * e ** 2) @ X @ A
        cov_ehw.append(abs(b[0] - 0.5) < 1.96 * np.sqrt(V[0, 0]))
    assert np.mean(cov_akm) > 0.88
    assert np.mean(cov_ehw) < np.mean(cov_akm)


def test_akm_needs_full_column_rank():
    rng = np.random.default_rng(2)
    S = rng.dirichlet(np.ones(50), 20)          # 20 units, 50 shocks
    y = rng.normal(size=20)
    with pytest.raises(ValueError):
        est.akm_se(y, S @ rng.normal(size=50), None, S)


def test_akm_major_groups_coverage():
    """Author decision 2026-10-29: AKM with major-group shocks. Occupation exposure = group
    shock + within-group noise; residuals share group-level unobservables; 300 industries,
    110 occupations in 22 groups (the design's count). AKM-by-group covers about 0.91 here
    (AKM under-covers somewhat with few shocks: about 0.82 with 10 groups) and beats EHW."""
    rng = np.random.default_rng(3)
    n, J, G = 300, 110, 22
    grp = np.repeat(np.arange(G), J // G)
    S = rng.dirichlet(np.full(J, 0.05), n)
    SG = est.group_shares(S, grp)
    cov_akm, cov_ehw = [], []
    for _ in range(300):
        e = rng.normal(size=G)[grp] + 0.3 * rng.normal(size=J)
        x = S @ e
        y = 0.5 * x + SG @ rng.normal(size=G) * 0.5 + rng.normal(size=n) * 0.2
        r = est.akm_major_groups(y, x, S, grp)
        cov_akm.append(abs(r["beta"] - 0.5) < 1.96 * r["se_akm"])
        X = np.column_stack([x, np.ones(n)])
        b = np.linalg.lstsq(X, y, rcond=None)[0]
        u = y - X @ b
        A = np.linalg.inv(X.T @ X)
        cov_ehw.append(abs(b[0] - 0.5) < 1.96 * np.sqrt((A @ (X.T * u ** 2) @ X @ A)[0, 0]))
    assert np.mean(cov_akm) > 0.88
    assert np.mean(cov_ehw) < np.mean(cov_akm)
    assert 1 <= r["eff_n_shocks"] <= G and r["n_shocks"] == G


def test_h1_industry_change_by_hand():
    import pandas as pd

    from ailabor.analysis import p4_sim as sim
    pre, post = [sim.qtr(2019, 1)], [sim.qtr(2023, 1)]
    cells = pd.DataFrame({"unit": [0, 0, 0, 0], "age": [1, 0, 1, 0],
                          "t": [pre[0], pre[0], post[0], post[0]], "E": 0.7})
    y = np.array([10.0, 40.0, 8.0, 40.0])
    d = est.h1_industry_change(cells, y, pre, post)
    assert d.dgap.item() == pytest.approx(np.log(8 / 40) - np.log(10 / 40))
    assert d.E.item() == 0.7


def test_group_shares():
    S = np.array([[0.2, 0.3, 0.5]])
    np.testing.assert_allclose(est.group_shares(S, np.array([0, 1, 1])), [[0.2, 0.8]])
