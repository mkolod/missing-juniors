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
