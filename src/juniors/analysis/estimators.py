"""Paper 4 estimators (preregistration/p4_missing_juniors.md, sections 6-13).

Every function is validated on simulated data with known parameters in tests/estimators/test_p4_*
and, where R has the reference implementation, cross-checked in tests/crosscheck/test_p4_fixest.py
(fixest, clubSandwich, ShiftShareSE). This module depends on no other paper's module.

Contents
  ppml                      PPML with high-dimensional fixed effects and CR1 (pyfixest), H1/H2/S2
  ppml_restricted           Poisson ML of the fixed effects alone (restricted fits for RI, S2)
  partial_out               weighted within-transformation (pyfixest demean)
  NestedFEWLS               H3: person-level WLS, fixed effects nested in the occupation clusters
                            partialled out, CV3 (CR3) by the exact leave-one-cluster-out formula,
                            linear operators for fast replications, SDR replicate coefficients
  onestep_units / ri_*      randomisation inference by permuting exposure over units (one-step
                            score statistic; exact under the sharp null), test inversion, S1 groups
  score_wild_bootstrap      S2: restricted wild score bootstrap (Kline-Santos) with Webb weights
  ppml_wild_record          H1/H2 test of record (P4-a): that bootstrap's p and inverted intervals
                            (wild_draws, score_wild_crit, wild_invert)
  wald_pre                  joint pre-trend Wald test; pretrend_gate (section 8)
  rate_sensitivity, two_step_bootstrap   robustness 9 (section 6.5): generated regressor
  holm, bh, decide          section 7 multiplicity and the section 2 labels
  sdr_se                    ACS successive-difference replicate standard errors
  rif_quantile              RIF of an unconditional quantile (robustness 13, median gap)
  weighted_quantile_bins    employment-weighted exposure quintiles (binned level effects, S6)
  industry_exposure, shock_effective_n, akm_se    section 3.2, 6.1 shift-share diagnostics
  missing_jobs, wage_bill, lifetime_pv, pipeline_m1, m1_band      section 11 and M1
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

Z95, Z90 = stats.norm.ppf(0.975), stats.norm.ppf(0.95)

# ============================================================================ PPML


def ppml(df: pd.DataFrame, y: str, x: list[str], fe: list[str], cluster: str,
         offset: str | None = None, weights: str | None = None, fixef_tol: float = 1e-8) -> dict:
    """PPML with absorbed fixed effects and CR1 standard errors by `cluster` (section 7). Rows
    with missing y are dropped (suppressed QWI cells); pyfixest drops singletons and separated
    observations. Returns the first regressor's estimate with 90/95% intervals (pyfixest's own
    reference distribution) and the full coefficient vector and vcov."""
    import pyfixest as pf
    d = df[df[y].notna()]
    fml = f"{y} ~ {' + '.join(x)} | {' + '.join(fe)}"
    m = pf.fepois(fml, data=d, vcov={"CRV1": cluster}, offset=offset, weights=weights,
                  fixef_tol=fixef_tol, iwls_tol=1e-9)
    b, se = m.coef(), m.se()
    ci95, ci90 = m.confint(alpha=0.05), m.confint(alpha=0.10)
    k = x[0]
    return {"beta": float(b[k]), "se": float(se[k]), "p": float(m.pvalue()[k]),
            "lo95": float(ci95.loc[k].iloc[0]), "hi95": float(ci95.loc[k].iloc[1]),
            "lo90": float(ci90.loc[k].iloc[0]), "hi90": float(ci90.loc[k].iloc[1]),
            "n_obs": int(m._N), "n_dropped": int(len(d) - m._N), "coef": b, "vcov": m._vcov,
            "df_t": int(m._df_t) if m._df_t is not None else None, "model": m}


def ppml_restricted(df: pd.DataFrame, y: str, fe: list[str], offset: str | None = None,
                    fixef_tol: float = 1e-8, x: list[str] | None = None
                    ) -> tuple[np.ndarray, np.ndarray]:
    """Restricted fit (beta = 0, or the offset b0 x for test inversion): Poisson ML of the fixed
    effects alone (pyfixest `y ~ 1 | fe`), or of the fixed effects and the regressors `x` that
    the null leaves free (`y ~ x | fe`; the pre-trend score test, `score_wild_wald`). Returns the
    positions (in df) of the observations kept after pyfixest drops missing outcomes, singletons
    and separated observations, and their fitted means mu0."""
    import pyfixest as pf
    d = df.assign(_pos=np.arange(len(df)))
    d = d[d[y].notna()]
    rhs = " + ".join(x) if x else "1"
    m = pf.fepois(f"{y} ~ {rhs} | {' + '.join(fe)}", data=d, offset=offset, fixef_tol=fixef_tol,
                  iwls_tol=1e-10)
    pos = m._data["_pos"].to_numpy()
    return pos, np.asarray(m._Y_hat_response, float).ravel()


def partial_out(X: np.ndarray, codes: list[np.ndarray], w: np.ndarray,
                tol: float = 1e-10, strict: bool = True, maxiter: int = 100_000):
    """Weighted within-transformation of the columns of X on the fixed effects `codes`
    (with strict=False, returns (result, converged))."""
    from pyfixest.estimation import demean
    X = np.ascontiguousarray(X.reshape(len(w), -1), float)
    fl = np.column_stack(codes).astype(np.uint64)
    Xd, ok = demean(X, fl, np.ascontiguousarray(w, float), tol=tol, maxiter=maxiter)
    if not strict:
        return Xd, bool(ok)
    if not ok:
        raise RuntimeError("demeaning did not converge")
    return Xd


# ============================================================================ one-step RI


def onestep_units(y: np.ndarray, mu0: np.ndarray, D: np.ndarray, unit: np.ndarray,
                  codes_within: list[np.ndarray], w: np.ndarray | None = None,
                  linear: bool = False, G: int | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Per-unit score and information pieces for a regressor x = E_unit * D (D = J x Post) at the
    restricted fit (beta = 0). Score s_u = sum over unit u of D (y - mu0) [x weights]; information
    h_u = sum over unit u of v D_tilde^2, with D_tilde the within-unit projection residual of D on
    the fixed effects nested in the unit (codes_within) under weights v (mu0 for PPML, w for WLS).
    The score is exact (x - x_tilde lies in the fixed-effect span, which the restricted residuals
    are orthogonal to); h ignores the cross-unit fixed effects, so b = sum E s / sum E^2 h is a
    one-step approximation of the estimate. Any statistic gives an exact randomisation test."""
    G = G or int(unit.max()) + 1
    if linear:
        r = (y - mu0) * w            # mu0 = restricted fitted values; w = regression weights
        v = w
    else:
        r = y - mu0
        v = mu0
    s = np.bincount(unit, weights=D * r, minlength=G)
    Dt = partial_out(D, codes_within, v)[:, 0]
    h = np.bincount(unit, weights=v * Dt * Dt, minlength=G)
    return s, h


def ri_permutation(E: np.ndarray, s: np.ndarray, h: np.ndarray, B: int,
                   rng: np.random.Generator) -> dict:
    """Randomisation p-value permuting exposure E across units (section 7, 999 draws), with the
    one-step statistic b(E) = sum E s / sum E^2 h. p = (1 + #{|b*| >= |b|}) / (B + 1)."""
    b0 = float(E @ s / (E * E @ h))
    P = np.argsort(rng.random((B, len(E))), axis=1)
    Ep = E[P]
    bp = (Ep @ s) / ((Ep * Ep) @ h)
    return {"b_onestep": b0, "p_ri": float((1 + np.sum(np.abs(bp) >= abs(b0) - 1e-15)) / (B + 1))}


def ri_group(s: np.ndarray, h: np.ndarray, group: np.ndarray, pool: np.ndarray, B: int,
             rng: np.random.Generator) -> dict:
    """S1: one-step group estimate b_G = sum_G s / sum_G h for the software group against B
    placebo groups of the same size drawn without replacement from `pool` (section 6.4)."""
    k = len(group)
    bG = float(s[group].sum() / h[group].sum())
    idx = np.argsort(rng.random((B, len(pool))), axis=1)[:, :k]
    g = pool[idx]
    bp = s[g].sum(axis=1) / h[g].sum(axis=1)
    return {"b_group": bG, "p_ri": float((1 + np.sum(np.abs(bp) >= abs(bG) - 1e-15)) / (B + 1)),
            "placebo": bp}


def ri_invert(E: np.ndarray, s_of_b0, h: np.ndarray, grid: np.ndarray, B: int, seed: int,
              level: float = 0.95) -> dict:
    """Confidence set by inverting the randomisation test: b0 is kept if the test of the sharp
    null beta = b0 (the outcome adjusted for b0 x, the restricted fit redone) has p > 1 - level.
    `s_of_b0(b0)` returns the per-unit scores at b0; the same permutations are used at every b0.
    The statistic at b0 is the one-step increment, so the observed one is near 0 when b0 is near
    the estimate."""
    keep = []
    for b0 in grid:
        r = ri_permutation(E, s_of_b0(b0), h, B, np.random.default_rng(seed))
        keep.append(r["p_ri"] > 1 - level)
    keep = np.array(keep)
    if not keep.any():
        return {"lo": np.nan, "hi": np.nan, "edge": True}
    lo, hi = grid[keep].min(), grid[keep].max()
    return {"lo": float(lo), "hi": float(hi), "edge": bool(keep[0] or keep[-1])}


# ============================================================================ S2 wild bootstrap

WEBB = np.array([-np.sqrt(1.5), -1.0, -np.sqrt(0.5), np.sqrt(0.5), 1.0, np.sqrt(1.5)])


def score_wild_bootstrap(x_tilde: np.ndarray, r: np.ndarray, cluster: np.ndarray, B: int,
                         rng: np.random.Generator, weights: str = "webb") -> dict:
    """Restricted wild score bootstrap (Kline and Santos 2012) for H0: beta = 0 in a PPML model:
    cluster score contributions S_g = sum_g x_tilde (y - mu0) at the restricted fit, with x_tilde
    the regressor partialled on all fixed effects under weights mu0; t = sum S_g / sqrt(sum S_g^2);
    t* = sum w_g S_g / sqrt(sum w_g^2 S_g^2) with Webb six-point (or Rademacher) weights."""
    G = int(cluster.max()) + 1
    S = np.bincount(cluster, weights=x_tilde * r, minlength=G)
    t = S.sum() / np.sqrt(np.sum(S * S))
    pts = WEBB if weights == "webb" else np.array([-1.0, 1.0])
    W = pts[rng.integers(0, len(pts), (B, G))]
    ts = (W @ S) / np.sqrt((W * W) @ (S * S))
    return {"t_score": float(t), "p_wild": float(np.mean(np.abs(ts) >= abs(t) - 1e-15)),
            "G": G}


def score_wild_wald(x_tilde: np.ndarray, r: np.ndarray, cluster: np.ndarray, B: int,
                    rng: np.random.Generator, weights: str = "webb") -> dict:
    """Bootstrap-calibrated joint pre-trend test for PPML (author decision 2026-11-01 on the QWI
    pre-test, as Paper 6's decision B): the restricted wild score bootstrap of
    `score_wild_bootstrap` (Kline and Santos 2012) for the joint null that k coefficients are 0.

    x_tilde (n x k) are the k tested regressors partialled, under weights mu0, on everything the
    null leaves free (fixed effects and the untested regressors) at the restricted fit; r = y - mu0.
    Cluster scores S_g = sum over g of x_tilde r (k-vectors), S = sum_g S_g. Statistic (the score
    form of the cluster-robust Wald test, asymptotically equal to it under the null):
    LM = S' (sum_g S_g S_g')^-1 S. Draws: S* = sum_g w_g S_g, LM* = S*' (sum_g w_g^2 S_g S_g')^-1 S*
    with Webb six-point (or Rademacher) weights; p = mean(LM* >= LM). Also returns the asymptotic
    chi2(k) p of LM."""
    from scipy import stats as _st
    x_tilde = np.asarray(x_tilde, float).reshape(len(r), -1)
    G = int(cluster.max()) + 1
    k = x_tilde.shape[1]
    Sg = np.column_stack([np.bincount(cluster, weights=x_tilde[:, j] * r, minlength=G)
                          for j in range(k)])
    S = Sg.sum(axis=0)
    lm = float(S @ np.linalg.pinv(Sg.T @ Sg) @ S)
    pts = WEBB if weights == "webb" else np.array([-1.0, 1.0])
    W = pts[rng.integers(0, len(pts), (B, G))]
    Ss = W @ Sg                                                    # B x k
    outer = (Sg[:, :, None] * Sg[:, None, :]).reshape(G, k * k)
    Om = ((W * W) @ outer).reshape(B, k, k)
    lms = np.einsum("bi,bi->b", Ss, np.linalg.solve(Om, Ss[:, :, None])[:, :, 0])
    return {"lm": lm, "p_boot": float(np.mean(lms >= lm * (1 - 1e-12))),
            "p_chi2": float(_st.chi2.sf(lm, k)), "k": k, "G": G}


# ---------------------------------------------------------------- H1/H2 test of record (P4-a)
# Author decision P4-a (docs/decisions.md 2026-11-05): the test of record for H1 and H2 is the
# restricted wild score bootstrap of section 7 (Kline-Santos 2012, Webb weights, B = 999, clusters
# = the units: bridged NAICS units for H1, OCC2010 cells for H2), and their intervals invert it.


def wild_draws(G: int, B: int, rng: np.random.Generator, weights: str = "webb") -> np.ndarray:
    """B x G bootstrap weights, drawn exactly as `score_wild_bootstrap` draws them (same rng
    call), so that one set of draws serves every b0 of a test inversion."""
    pts = WEBB if weights == "webb" else np.array([-1.0, 1.0])
    return pts[rng.integers(0, len(pts), (B, G))]


def score_wild_crit(x_tilde: np.ndarray, r: np.ndarray, cluster: np.ndarray, W: np.ndarray,
                    alphas: tuple = (0.05, 0.10)) -> dict:
    """The statistic of `score_wild_bootstrap` with given weights W (B x G): t = sum S_g /
    sqrt(sum S_g^2), t*_b = sum w_bg S_g / sqrt(sum w_bg^2 S_g^2), p = mean(|t*| >= |t|).
    For each alpha the critical value c_alpha is the m-th largest |t*| with m = ceil(alpha B), so
    that p >= alpha (not rejected) exactly when |t| <= c_alpha (up to ties of measure zero).
    `crit` maps alpha to c_alpha; f_alpha = |t| - c_alpha is continuous in the null value b0
    (restricted fit, scores and the order statistics all move continuously), which the
    inversion uses for root finding."""
    B, G = W.shape
    S = np.bincount(cluster, weights=x_tilde * r, minlength=G)
    if len(S) != G:
        raise ValueError("cluster codes exceed the columns of W")
    t = float(S.sum() / np.sqrt(np.sum(S * S)))
    ts = np.abs(W @ S) / np.sqrt((W * W) @ (S * S))
    srt = np.sort(ts)[::-1]
    crit = {a: float(srt[int(np.ceil(a * B - 1e-9)) - 1]) for a in alphas}
    return {"t_score": t, "p_wild": float(np.mean(ts >= abs(t) - 1e-15)), "crit": crit, "G": G}


def wild_invert(stat, b_hat: float, se: float, levels: tuple = (0.90, 0.95), span: float = 6.0,
                xtol: float = 1e-5, cache: dict | None = None) -> dict:
    """Confidence intervals by inverting a test: {b0 : p(b0) >= 1 - level}, i.e. the b0 with
    f(b0) = |t(b0)| - c_alpha(b0) <= 0, where `stat(b0)` returns score_wild_crit's dict for the
    null beta = b0 (restricted fit at b0, the SAME bootstrap weights at every b0). As Paper 3b's
    inverted interval, the set is taken to be an interval around the estimate b_hat (where the
    score is 0, so f < 0), searched on each side out to b_hat +/- span x se (se: the CR1 SE, for
    scale only); a side whose f stays <= 0 out there is open (endpoint nan, edge True). Each
    endpoint is the root of f between the nearest evaluated points inside and outside, by Brent's
    method to xtol (Paper 3b bisected p itself to 1e-4; the set is the same). The first probe on
    each side is the CR1 Wald endpoint b_hat +/- z se; evaluations are cached and shared across
    levels and sides. Returns lo/hi per level (keys lo90, hi90, lo95, hi95), edge flags and the
    number of restricted fits."""
    from scipy import optimize
    from scipy import stats as _st
    cache = {} if cache is None else cache

    def ev(b: float) -> dict:
        b = float(b)
        if b not in cache:
            cache[b] = stat(b)
        return cache[b]

    def f(b: float, a: float) -> float:
        r = ev(b)
        return abs(r["t_score"]) - r["crit"][a]

    out: dict = {"edge": {}}
    b_hat = float(b_hat)
    for lev in sorted(levels):
        a = round(1 - lev, 10)
        if f(b_hat, a) > 0:
            raise RuntimeError("the test rejects at the estimate; b_hat is not the PPML estimate")
        tag = f"{round(100 * lev):d}"
        z = float(_st.norm.ppf(1 - a / 2))
        for side, key in ((-1, "lo"), (1, "hi")):
            def on_side(b, side=side):
                return side * (b - b_hat) >= 0
            outside = [b for b in list(cache) if on_side(b) and f(b, a) > 0]
            far = b_hat + side * span * se
            step = z * se
            while not outside:
                b = b_hat + side * step
                if side * (b - far) >= 0:
                    b = far
                if f(b, a) > 0:
                    outside = [b]
                    break
                if b == far:
                    break
                step *= 1.5
            if not outside:
                out[f"{key}{tag}"], out["edge"][f"{key}{tag}"] = float("nan"), True
                continue
            bo = min(outside, key=lambda b: abs(b - b_hat))
            inside = [b for b in list(cache) if on_side(b) and abs(b - b_hat) < abs(bo - b_hat)
                      and f(b, a) <= 0]
            bi = max(inside, key=lambda b: abs(b - b_hat))
            root = optimize.brentq(lambda b, a=a: f(b, a), min(bi, bo), max(bi, bo), xtol=xtol)
            out[f"{key}{tag}"], out["edge"][f"{key}{tag}"] = float(root), False
    out["n_fits"] = len(cache)
    return out


def ppml_wild_record(df: pd.DataFrame, y: str, x: str, fe: list[str], cluster: str,
                     b_hat: float, se: float, B: int, rng: np.random.Generator,
                     levels: tuple = (0.90, 0.95), xtol: float = 1e-5, span: float = 6.0,
                     weights: str = "webb") -> dict:
    """H1/H2 test of record (P4-a): the restricted wild score bootstrap p-value of beta = 0 and
    the 90/95% intervals inverting it. For each b0 the PPML restricted fit has offset b0 x and
    the fixed effects free (`ppml_restricted`), x is partialled on all fixed effects under
    weights mu0(b0), r = y - mu0(b0), cluster scores by `cluster` (codes 0..G-1 in df); the
    B x G Webb weights are drawn once from rng (G = number of cluster codes in df), so the p at
    b0 = 0 equals `score_wild_bootstrap` with the same rng state when every cluster keeps an
    observation. b_hat and se: the unrestricted PPML estimate and its CR1 SE (scale only)."""
    xv = df[x].to_numpy(float)
    cl_all = df[cluster].to_numpy()
    G = int(cl_all.max()) + 1
    W = wild_draws(G, B, rng, weights)
    alphas = tuple(round(1 - lv, 10) for lv in levels) or (0.05,)
    codes_all = [df[f].to_numpy() for f in fe]

    def stat(b0: float) -> dict:
        d = df.assign(_off_wild=b0 * xv)
        pos, mu0 = ppml_restricted(d, y, fe, offset="_off_wild")
        xt = partial_out(xv[pos], [k[pos] for k in codes_all], mu0)[:, 0]
        return score_wild_crit(xt, d[y].to_numpy(float)[pos] - mu0, cl_all[pos], W, alphas)

    s0 = stat(0.0)
    if not levels:                       # the p-value alone (size checks)
        return {"beta": float(b_hat), "p": s0["p_wild"], "t_score": s0["t_score"], "G": G,
                "B": B, "n_fits": 1}
    inv = wild_invert(stat, b_hat, se, levels, span, xtol, cache={0.0: s0})
    return {"beta": float(b_hat), "p": s0["p_wild"], "t_score": s0["t_score"], "G": G, "B": B,
            **{k: v for k, v in inv.items() if k != "n_fits"}, "n_fits": inv["n_fits"],
            "inference": "restricted wild score bootstrap (Webb), inverted intervals"}


def partial_out_on(X: np.ndarray, Z: np.ndarray, codes: list[np.ndarray], w: np.ndarray
                   ) -> np.ndarray:
    """Weighted residuals of the columns of X on the fixed effects `codes` and the columns of Z
    (Frisch-Waugh: both demeaned, then X on Z by weighted least squares)."""
    X = np.asarray(X, float).reshape(len(w), -1)
    Z = np.asarray(Z, float).reshape(len(w), -1)
    D = partial_out(np.column_stack([X, Z]), codes, w)
    Xd, Zd = D[:, :X.shape[1]], D[:, X.shape[1]:]
    if Zd.shape[1] == 0:
        return Xd
    sw = np.sqrt(w)[:, None]
    coef = np.linalg.lstsq(Zd * sw, Xd * sw, rcond=None)[0]
    return Xd - Zd @ coef


def matched_pools(size: np.ndarray, group: np.ndarray, m: int = 20) -> list[np.ndarray]:
    """S1 size-matched placebo pools (author decision 2026-11-01): for each member of the group,
    the m units outside the group closest to it in log size (2019 junior employment, ACS; 2019
    junior hires, QWI); ties broken by unit index."""
    ls = np.log(np.asarray(size, float))
    out = []
    others = np.setdiff1d(np.arange(len(size)), group)
    for j in group:
        dist = np.abs(ls[others] - ls[j])
        out.append(others[np.lexsort((others, dist))[:m]])
    return out


def ri_group_matched(s: np.ndarray, h: np.ndarray, group: np.ndarray, pools: list[np.ndarray],
                     B: int, rng: np.random.Generator) -> dict:
    """S1 with a size-matched placebo pool (author decision 2026-11-01): each placebo group takes
    one unit from each member's matched pool (`matched_pools`), drawn uniformly, redrawn if a unit
    repeats; same one-step group statistic and p-value convention as `ri_group`."""
    k = len(group)
    bG = float(s[group].sum() / h[group].sum())
    P = np.array([len(p) for p in pools])
    g = np.column_stack([pools[j][rng.integers(0, P[j], B)] for j in range(k)])
    for _ in range(1000):
        bad = np.flatnonzero(np.array([len(set(row)) < k for row in g]))
        if not len(bad):
            break
        g[bad] = np.column_stack([pools[j][rng.integers(0, P[j], len(bad))] for j in range(k)])
    bp = s[g].sum(axis=1) / h[g].sum(axis=1)
    return {"b_group": bG, "p_ri": float((1 + np.sum(np.abs(bp) >= abs(bG) - 1e-15)) / (B + 1)),
            "placebo": bp}


def ri_group_interval(b_group: float, placebo: np.ndarray, alpha: float = 0.05) -> tuple:
    """S1 interval by inverting the (matched) placebo-group test (author decision 2026-11-02):
    the sharp null beta_G = b0 is tested with the shifted statistic b_G - b0 against the placebo
    statistics, which contain no group unit and so do not move with b0 (exact for the linear H3
    model; for PPML the restricted fit's response to the offset is ignored, a first-order
    reading, checked by the dry run's coverage). b0 is kept when p = (1 + #{|b_p| >= |b_G - b0|})
    / (B + 1) > alpha, i.e. |b_G - b0| <= the (floor(alpha (B + 1)))-th largest |b_p|.
    Returns (lo, hi)."""
    a = np.sort(np.abs(np.asarray(placebo, float)))[::-1]
    k = int(np.floor(alpha * (len(a) + 1)))         # need #{|b_p| >= t} >= k
    if k < 1:
        return (-np.inf, np.inf)
    c = float(a[k - 1])
    return (b_group - c, b_group + c)


def annualize_qwi_es(es: pd.DataFrame, n_pre_q: int = 16, post_q: tuple = (4, 4, 3)
                     ) -> pd.DataFrame:
    """H1 event study on annual averages (author decision 2026-11-02): the quarterly
    coefficients (16 pre quarters 2015Q1-2018Q4, then 11 post quarters 2023Q1-2025Q3) become
    yearly means b_A = A b with covariance A V A' (4 pre years, 3 post years). Columns l0.. carry
    the target weights (quarters per post year / 11), so the target stays the average of the 11
    quarterly post coefficients. n_gap = 3 (2020-2022)."""
    k = n_pre_q + sum(post_q)
    rows = [np.r_[np.zeros(4 * j), np.full(4, 0.25), np.zeros(k - 4 * j - 4)]
            for j in range(n_pre_q // 4)]
    start = n_pre_q
    for nq in post_q:
        r = np.zeros(k)
        r[start:start + nq] = 1.0 / nq
        rows.append(r)
        start += nq
    A = np.array(rows)
    m = A.shape[0]
    out = []
    for _, row in es.iterrows():
        b = row[[f"b{i}" for i in range(k)]].to_numpy(float)
        V = row[[f"V{i}" for i in range(k * k)]].to_numpy(float).reshape(k, k)
        bA, VA = A @ b, A @ V @ A.T
        rec = {"rep": int(row["rep"]), "n_pre": n_pre_q // 4, "n_gap": 3,
               **{f"b{i}": bA[i] for i in range(m)},
               **{f"V{i}": v for i, v in enumerate(VA.ravel())},
               **{f"l{i}": nq / sum(post_q) for i, nq in enumerate(post_q)}}
        out.append(rec)
    return pd.DataFrame(out)


def wls_pretest_scores(model: NestedFEWLS, y: np.ndarray, m_pre: int) -> tuple:
    """Pieces of the bootstrap-calibrated joint pre-trend test for the H3 WLS event study
    (author decision 2026-11-02, as H1's PPML version): `model` has the m_pre pre-period columns
    first, then the post columns and the controls; the null sets the pre coefficients to 0.
    Returns (x_tilde, r_w): the pre columns partialled (under w) on the nested effects and every
    other column, and w times the restricted residual, so that score_wild_wald(x_tilde, r_w, ...)
    is the WLS score test (Kline-Santos)."""
    w = model.w
    yt = partial_out(y, model.nested, w)[:, 0]
    r = yt - model.restricted_fitted(yt)
    Zp = model.WZ[:, :m_pre] / w[:, None]
    if model.WZr.shape[1]:
        Zp = Zp - (model.WZr / w[:, None]) @ (model.Arinv @ (model.WZr.T @ Zp))
    return Zp, w * r


# ============================================================================ H3 WLS with CV3


class NestedFEWLS:
    """Person-level WLS of y on regressors Z (the first m columns are of interest), with fixed
    effects nested in the clusters partialled out (section 6.3: occupation x age and occupation x
    year are nested in the occupation clusters; age x year x education and the covariates enter
    as explicit dummies in Z). Because every absorbed effect is nested in a cluster, the
    leave-one-cluster-out estimates follow exactly from the partialled data:
        beta_(-g) = (A - A_g)^{-1} (b - b_g),  A_g = Zt_g' W_g Zt_g,  b_g = Zt_g' W_g y_g,
    and the jackknife sum J = sum_g (beta_(-g) - beta)(beta_(-g) - beta)'. The default scaling
    (ssc="pyfixest") reproduces pyfixest's CRV3 (test): G/(G - 1) (N - 1)/(N - k - 1) J, with k
    the explicit regressors (effects nested in the clusters are not counted), the convention of the
    program's other CR3 results (Paper 3); "mnw" gives (G - 1)/G J (MacKinnon-Nielsen-Webb CV3)
    and "jackknife" gives J (clubSandwich CR3 for OLS).
    The design is fixed, so beta, every beta_(-g) and the restricted residuals are linear in y;
    `fit` costs O(N k) per outcome. Collinear columns of Z after partialling are dropped (pivoted
    Cholesky), never the first m."""

    def __init__(self, Z: np.ndarray, names: list[str], m: int, nested: list[np.ndarray],
                 cluster: np.ndarray, w: np.ndarray | None = None, tol: float = 1e-9,
                 cv3: bool = True):
        n = Z.shape[0]
        if np.any(np.diff(cluster) < 0):
            raise ValueError("sort the rows by cluster first (no copies of the design are made)")
        self.w = np.ones(n) if w is None else np.asarray(w, float)
        self.nested = nested
        self.cluster = cluster
        Zt = partial_out(Z, nested, self.w)
        keep = _independent_columns(Zt, self.w, m, tol)
        self.names = [names[j] for j in keep]
        self.dropped = [names[j] for j in range(Z.shape[1]) if j not in set(keep)]
        if len(keep) < Zt.shape[1]:
            Zt = np.ascontiguousarray(Zt[:, keep])
        self.m = m
        # Only W Zt is kept (memory): fitted values are (W Zt) g / w.
        WZ = Zt * self.w[:, None]
        self.WZ = WZ
        A = _chunked_gram(Zt, WZ)
        self.Ainv = np.linalg.inv(A)
        k = WZ.shape[1]
        self.WZr = WZ[:, m:]
        Ar = A[m:, m:]
        self.Arinv = np.linalg.inv(Ar) if k > m else np.zeros((0, 0))
        if not cv3:          # point estimates only (SDR replicate operators)
            return
        bounds = np.flatnonzero(np.diff(cluster)) + 1
        self.starts = np.concatenate([[0], bounds])
        self.ends = np.concatenate([bounds, [n]])
        self.G = len(self.starts)
        self.Ag_inv = np.empty((self.G, k, k))
        for g, (a, b) in enumerate(zip(self.starts, self.ends, strict=True)):
            Ag = Zt[a:b].T @ WZ[a:b]
            self.Ag_inv[g] = np.linalg.pinv(A - Ag)
        self.gid = np.repeat(np.arange(self.G), self.ends - self.starts)
        del Zt

    def _bg(self, y: np.ndarray) -> np.ndarray:
        """Per-cluster Zt_g' W_g y_g (G x k), from the cluster slices (rows sorted by cluster)."""
        return np.stack([self.WZ[a:b].T @ y[a:b] for a, b in zip(self.starts, self.ends,
                                                                  strict=True)])

    def fit(self, y: np.ndarray, vcov: bool = True, ssc: str = "pyfixest") -> dict:
        if not vcov or not hasattr(self, "starts"):
            beta = self.Ainv @ (self.WZ.T @ y)
            return {"coef": beta, "names": self.names}
        bg = self._bg(y)
        b = bg.sum(axis=0)
        beta = self.Ainv @ b
        out = {"coef": beta, "names": self.names, "G": self.G, "df_t": self.G - 1}
        loo = np.einsum("gij,gj->gi", self.Ag_inv, b[None, :] - bg)
        d = loo - beta[None, :]
        J = d.T @ d
        n, k = self.WZ.shape
        fac = {"pyfixest": self.G / (self.G - 1) * (n - 1) / (n - k - 1),
               "mnw": (self.G - 1) / self.G, "jackknife": 1.0}[ssc]
        out["vcov"] = fac * J
        out["loo"] = loo
        return out

    def tidy(self, fit: dict, j: int = 0) -> dict:
        b = float(fit["coef"][j])
        se = float(np.sqrt(fit["vcov"][j, j]))
        tq = stats.t(fit["df_t"])
        return {"beta": b, "se": se, "p": float(2 * tq.sf(abs(b / se))),
                "lo95": b - tq.ppf(0.975) * se, "hi95": b + tq.ppf(0.975) * se,
                "lo90": b - tq.ppf(0.95) * se, "hi90": b + tq.ppf(0.95) * se}

    def restricted_fitted(self, y: np.ndarray) -> np.ndarray:
        """Fitted values (on the partialled scale) of the model without the first m columns;
        y - fitted is orthogonal (in W) to every absorbed and explicit nuisance term, so
        y_partialled - this = the restricted residual."""
        if self.WZr.shape[1] == 0:
            return np.zeros_like(y)
        g = self.Arinv @ (self.WZr.T @ y)
        return (self.WZr @ g) / self.w

    def restricted_residual(self, y: np.ndarray) -> np.ndarray:
        yt = partial_out(y, self.nested, self.w)[:, 0]
        return yt - self.restricted_fitted(yt)

    def operator_rows(self, j: int = 0) -> np.ndarray:
        """The N-vector c with beta_j = c' y for this design (used for SDR replicates)."""
        return self.WZ @ self.Ainv[j]


def _chunked_gram(X: np.ndarray, WX: np.ndarray, chunk: int = 200_000) -> np.ndarray:
    G = np.zeros((X.shape[1], X.shape[1]))
    for a in range(0, X.shape[0], chunk):
        G += X[a:a + chunk].T @ WX[a:a + chunk]
    return G


def _independent_columns(X: np.ndarray, w: np.ndarray, m: int, tol: float) -> list[int]:
    """Greedy pivoted Cholesky on the weighted Gram matrix: keep the first m columns, then each
    further column whose residual variance (relative to its own) exceeds tol."""
    G = np.zeros((X.shape[1], X.shape[1]))
    for a in range(0, X.shape[0], 200_000):
        G += X[a:a + 200_000].T @ (X[a:a + 200_000] * w[a:a + 200_000, None])
    k = G.shape[0]
    keep: list[int] = []
    for j in range(k):
        if G[j, j] <= 0:
            continue
        if keep:
            S = G[np.ix_(keep, keep)]
            c = G[keep, j]
            res = G[j, j] - c @ np.linalg.solve(S, c)
        else:
            res = G[j, j]
        if j < m or res / G[j, j] > tol:
            keep.append(j)
    return keep


def h3_design(pers: pd.DataFrame, x_cols: list[str], weighted: bool = True) -> tuple:
    """Z for section 6.3: the regressors of interest, age x year x education dummies, sex, race
    and Hispanic origin (simulated as one 4-category race variable), and state dummies; nested
    fixed effects occupation x age and occupation x year; clusters = occupation. The person file
    must be sorted by occupation (sim.acs_outcome sorts it)."""
    n = len(pers)
    blocks = [("ayk", pd.factorize(pers.age.astype(str) + "_" + pers.year.astype(str) + "_"
                                   + pers.educ.astype(str), sort=True), False)]
    for v, pre in (("sex", "sex"), ("race", "race"), ("state", "st")):
        blocks.append((pre, pd.factorize(pers[v], sort=True), True))
    width = len(x_cols) + sum(len(u) - drop for _, (_, u), drop in blocks)
    Z = np.zeros((n, width))                  # filled in place: no dummy DataFrame copy
    Z[:, :len(x_cols)] = pers[x_cols].to_numpy(float)
    names = list(x_cols)
    j = len(x_cols)
    rows = np.arange(n)
    for pre, (codes, uniq), drop in blocks:
        for lev in range(int(drop), len(uniq)):
            names.append(f"{pre}_{uniq[lev]}")
        sel = codes >= int(drop)
        Z[rows[sel], j + codes[sel] - int(drop)] = 1.0
        j += len(uniq) - int(drop)
    ny = int(pers.year.max()) + 1
    nested = [(pers.occ * 2 + pers.age).to_numpy(), (pers.occ * ny + pers.year).to_numpy()]
    return Z, names, nested, pers.occ.to_numpy(), (pers.w.to_numpy() if weighted else None)


# ============================================================================ event study


def event_columns(df: pd.DataFrame, time_col: str, ref, exposure: str = "E",
                  junior: str = "age", prefix: str = "es_") -> list[str]:
    """Adds exposure x junior x 1[time = k] for every k not in the reference set `ref` (a value
    or a list); returns the names. With cell x age x calendar-quarter effects (H1), the dummies of
    each calendar quarter sum to a term those effects absorb, so the QWI event study needs one
    reference quarter per calendar quarter: all of 2019 (design note, question to the author)."""
    refs = set(ref) if isinstance(ref, (list, tuple, set)) else {ref}
    cols = []
    for k in sorted(df[time_col].unique()):
        if k in refs:
            continue
        c = f"{prefix}{k}"
        df[c] = (df[exposure] * df[junior] * (df[time_col] == k)).astype(float)
        cols.append(c)
    return cols


def wald_pre(b: np.ndarray, V: np.ndarray, df2: int | None = None) -> float:
    """Joint Wald test that the pre-period event-study coefficients are zero: F(k, df2) with
    df2 = G - 1 for cluster-robust V, chi2(k) / k if df2 is None. Pseudo-inverse if V is
    singular."""
    k = len(b)
    W = float(b @ np.linalg.pinv(V) @ b)
    if df2 is None:
        return float(stats.chi2.sf(W, k))
    return float(stats.f.sf(W / k, k, df2))


def pretrend_gate(wald_p: float, rm_lb: float, rm_ub: float) -> str:
    """Section 8: if the joint pre-trend test has raw p < 0.05 and the M-bar = 1 Rambachan-Roth
    interval includes zero, the hypothesis is worded descriptive, otherwise causal. Wording only;
    the numbers are the same in both branches."""
    if wald_p < 0.05 and rm_lb <= 0.0 <= rm_ub:
        return "descriptive"
    return "causal"


# ============================================================================ generated regressor


def rate_sensitivity(cells: pd.DataFrame, y: np.ndarray, window: list[int],
                     return_se: bool = False):
    """Step 1 of robustness 9 (section 6.5): for each industry, OLS of the national junior-senior
    log hires gap g_{i,t} = ln H_{i,J,t} - ln H_{i,S,t} on the 2-year yield with calendar-quarter
    dummies, over `window` (2005Q1-2019Q4). Returns rho_hat by industry (log points per pp).
    The specification (no trend; quarter dummies because QWI is unadjusted) is this module's
    reading of section 6.5 and is listed in the design note for the author. With `return_se`,
    also the squared CR1 standard error of each rho_hat clustered by calendar year (the
    unabsorbed shocks are annual), used by `calibrate_rho`."""
    d = cells.assign(y=y)
    d = d[d.t.isin(window)]
    g = d.pivot_table(index=["unit", "t"], columns="age", values="y", aggfunc="sum")
    g = np.log(g[1]) - np.log(g[0])
    meta = d[d.age == 1].set_index(["unit", "t"])[["y2", "q"]]
    gd = pd.DataFrame({"g": g}).join(meta).reset_index()
    gd["yr"] = gd.t // 4
    rho = np.full(int(cells.unit.max()) + 1, np.nan)
    se2 = np.full_like(rho, np.nan)
    for u, s in gd.groupby("unit"):
        s = s[np.isfinite(s.g)]
        X = np.column_stack([s.y2, *(s.q == k for k in range(4))]).astype(float)
        gv = s.g.to_numpy()
        coef = np.linalg.lstsq(X, gv, rcond=None)[0]
        rho[u] = coef[0]
        if return_se:
            e = gv - X @ coef
            A = np.linalg.pinv(X.T @ X)
            yr = s.yr.to_numpy()
            _, gi = np.unique(yr, return_inverse=True)
            G = int(gi.max()) + 1
            sc = np.column_stack([np.bincount(gi, weights=X[:, j] * e, minlength=G)
                                  for j in range(X.shape[1])])
            n, k = X.shape
            V = A @ (sc.T @ sc) @ A * G / (G - 1) * (n - 1) / (n - k)
            se2[u] = V[0, 0]
    return (rho, se2) if return_se else rho


def calibrate_rho(rho: np.ndarray, se2: np.ndarray, E: np.ndarray) -> np.ndarray:
    """Regression calibration of the step-1 sensitivities (check 4 fix candidate F2, author
    decision 2026-11-01 item 3): rho_hat = rho + e with e the step-1 estimation error, so rho_hat
    used as a regressor is attenuated and leaves part of the rate effect correlated with E in
    beta_1. Replaced by E[rho | rho_hat, E] under a normal linear model: rho = a + b E + v,
    rho_tilde = a + b E + lambda_u (rho_hat - a - b E), lambda_u = s_v^2 / (s_v^2 + se_u^2), with
    a, b from OLS of rho_hat on E across units, s_v^2 = residual variance - mean se_u^2 (floored
    at 0) and se_u^2 the step-1 squared standard errors."""
    ok = np.isfinite(rho) & np.isfinite(se2)
    X = np.column_stack([np.ones(ok.sum()), E[ok]])
    ab = np.linalg.lstsq(X, rho[ok], rcond=None)[0]
    fit = ab[0] + ab[1] * E
    res = rho[ok] - fit[ok]
    s_v2 = max(float(res @ res) / (ok.sum() - 2) - float(np.mean(se2[ok])), 0.0)
    lam = s_v2 / (s_v2 + se2)
    return fit + lam * (rho - fit)


def calibrate_rho_split(rho: np.ndarray, rho_a: np.ndarray, rho_b: np.ndarray, E: np.ndarray
                        ) -> np.ndarray:
    """Regression calibration with a common reliability from split halves (check 4 candidate
    F3, defined 2026-11-02 from the screening diagnosis, design.md 8.3): rho_hat (all years),
    rho_a, rho_b (step 1 on the odd and on the even calendar years of the window, whose estimation
    errors are independent when the unabsorbed shocks are independent across years). With e, e_a,
    e_b the residuals of rho_hat, rho_a, rho_b on (1, E) across units: signal variance
    s_v^2 = mean(e_a e_b) (floored at 0), lambda = min(s_v^2 / (sum e^2 / (n - 2)), 1),
    rho_tilde = fit + lambda (rho_hat - fit), fit the projection of rho_hat on (1, E). Unlike F2
    it needs no step-1 standard errors."""
    ok = np.isfinite(rho) & np.isfinite(rho_a) & np.isfinite(rho_b)
    X = np.column_stack([np.ones(ok.sum()), E[ok]])

    def res(v):
        return v[ok] - X @ np.linalg.lstsq(X, v[ok], rcond=None)[0]
    ab = np.linalg.lstsq(X, rho[ok], rcond=None)[0]
    fit = ab[0] + ab[1] * E
    e = res(rho)
    s_v2 = max(float(np.mean(res(rho_a) * res(rho_b))), 0.0)
    lam = min(s_v2 / (float(e @ e) / (ok.sum() - 2)), 1.0)
    return fit + lam * (rho - fit)


def two_step_fit(cells: pd.DataFrame, y: np.ndarray, rate_window: list[int],
                 est_window: list[int], fe: list[str], cluster: str = "unit",
                 calibrate: bool | str = False) -> dict:
    """Both steps on one sample: rho_hat from step 1, then H1 with rho_hat x Post x J added.
    `calibrate` True or "se": the regression-calibrated rho_tilde of `calibrate_rho` (check 4
    candidate F2); "split": `calibrate_rho_split` (candidate F3)."""
    if calibrate in (True, "se"):
        rho, se2 = rate_sensitivity(cells, y, rate_window, return_se=True)
        E_u = cells.groupby("unit").E.first().reindex(np.arange(len(rho))).to_numpy()
        rho = calibrate_rho(rho, se2, E_u)
    elif calibrate == "split":
        rho = rate_sensitivity(cells, y, rate_window)
        odd = [t for t in rate_window if (t // 4) % 2 == 1]
        even = [t for t in rate_window if (t // 4) % 2 == 0]
        E_u = cells.groupby("unit").E.first().reindex(np.arange(len(rho))).to_numpy()
        rho = calibrate_rho_split(rho, rate_sensitivity(cells, y, odd),
                                  rate_sensitivity(cells, y, even), E_u)
    else:
        rho = rate_sensitivity(cells, y, rate_window)
    d = cells[cells.t.isin(est_window)].copy()
    d["y"] = y[cells.t.isin(est_window).to_numpy()]
    d["rho_x"] = rho[d.unit.to_numpy()] * d.jpost
    r = ppml(d, "y", ["x", "rho_x"], fe, cluster)
    r["rho_hat"] = rho
    return r


def two_step_bootstrap(cells: pd.DataFrame, y: np.ndarray, rate_window: list[int],
                       est_window: list[int], fe_builder, B: int,
                       rng: np.random.Generator | None, calibrate: bool | str = False,
                       picks: list[np.ndarray] | None = None) -> dict:
    """Pairs cluster bootstrap of the two-step estimator (ES 'Generated regressors'): industries
    are resampled with replacement and both steps are refitted on each resample, so the step-1
    estimation error travels with its industry. `fe_builder(d)` adds fixed-effect codes for the
    relabelled industries (a duplicated industry is a new unit). Returns the bootstrap draws of
    beta_1 and the normal-approximation and percentile 95% and 90% intervals. `calibrate` uses
    the regression-calibrated step 1 in the full fit and in every resample; `picks` supplies the
    B resampled industry lists (the same draws as another bootstrap) instead of drawing them.
    Also returns the bootstrap bias estimate mean(draws) - beta and the bias-corrected interval
    (check 4 fix candidate F1)."""
    c0 = fe_builder(cells.copy())
    full = two_step_fit(c0, y, rate_window, est_window, fe_cols_of(c0), calibrate=calibrate)
    units = np.sort(cells.unit.unique())
    by_unit = {u: np.flatnonzero(cells.unit.to_numpy() == u) for u in units}
    draws = []
    for bi in range(B):
        pick = picks[bi] if picks is not None else rng.choice(units, len(units), replace=True)
        idx = np.concatenate([by_unit[u] for u in pick])
        newu = np.repeat(np.arange(len(pick)), [len(by_unit[u]) for u in pick])
        d = cells.iloc[idx].reset_index(drop=True)
        d["unit"] = newu
        d = fe_builder(d)
        try:
            r = two_step_fit(d, y[idx], rate_window, est_window, fe_cols_of(d),
                             calibrate=calibrate)
            draws.append(r["beta"])
        except Exception:  # noqa: BLE001 - any failed resample fit is recorded as missing (B_ok)
            draws.append(np.nan)
    draws = np.array(draws)
    ok = draws[np.isfinite(draws)]
    se = float(np.std(ok, ddof=1))
    b = full["beta"]
    return {"beta": b, "se_crv1": full["se"], "se_boot": se, "B_ok": len(ok),
            "lo95": b - Z95 * se, "hi95": b + Z95 * se, "lo90": b - Z90 * se, "hi90": b + Z90 * se,
            "lo95_pct": float(2 * b - np.quantile(ok, 0.975)),
            "hi95_pct": float(2 * b - np.quantile(ok, 0.025)), "draws": draws,
            "boot_bias": float(np.mean(ok) - b),
            "lo95_bc": float(2 * b - np.mean(ok)) - Z95 * se,
            "hi95_bc": float(2 * b - np.mean(ok)) + Z95 * se}


def fe_cols_of(d: pd.DataFrame) -> list[str]:
    return [c for c in d.columns if c.startswith("fe_")]


def national_fe(d: pd.DataFrame) -> pd.DataFrame:
    """Fixed effects of the national-sums H1 equation (robustness 3): industry x age x calendar
    quarter, age x quarter, industry x quarter."""
    T = np.sort(d.t.unique())
    tix = np.searchsorted(T, d.t.to_numpy())
    u, a, q = d.unit.to_numpy(), d.age.to_numpy(), d.q.to_numpy()
    d["fe_iaq"] = (u * 2 + a) * 4 + q
    d["fe_at"] = a * len(T) + tix
    d["fe_it"] = u * len(T) + tix
    return d


# ============================================================================ multiplicity, labels


def holm(p: list[float]) -> np.ndarray:
    """Holm step-down adjusted p-values (section 7: H2, H3)."""
    p = np.asarray(p, float)
    o = np.argsort(p)
    m = len(p)
    adj = np.maximum.accumulate((m - np.arange(m)) * p[o])
    out = np.empty(m)
    out[o] = np.minimum(adj, 1.0)
    return out


def bh(p: list[float]) -> np.ndarray:
    """Benjamini-Hochberg q-values (secondary families at 10%)."""
    p = np.asarray(p, float)
    m = len(p)
    o = np.argsort(p)
    q = p[o] * m / np.arange(1, m + 1)
    q = np.minimum.accumulate(q[::-1])[::-1]
    out = np.empty(m)
    out[o] = np.minimum(q, 1.0)
    return out


def decide(lo90: float, hi90: float, p_adj: float, delta: float, alpha: float = 0.05) -> str:
    """Section 2 labels: detected if the adjusted p (or q) is below alpha (0.05 for H2-H3 with
    Holm; 0.10 for the BH families); 'no difference of practical size' if the 90% interval lies
    inside (-delta, +delta); otherwise inconclusive. Detected takes precedence."""
    if p_adj < alpha:
        return "detected"
    if -delta < lo90 and hi90 < delta:
        return "no difference of practical size"
    return "inconclusive"


# ============================================================================ survey pieces


def sdr_se(theta: float, theta_r: np.ndarray) -> float:
    """ACS successive-difference replicate SE: sqrt(4/R sum_r (theta_r - theta)^2), R = 80."""
    theta_r = np.asarray(theta_r, float)
    return float(np.sqrt(4.0 / len(theta_r) * np.sum((theta_r - theta) ** 2)))


def sdr_factors(n: int, R: int, rng: np.random.Generator) -> np.ndarray:
    """Simulated ACS replicate factors f = 1 + 2^(-3/2) (a + b), a, b Rademacher: values 0.293,
    1 and 1.707, E(f - 1)^2 = 1/4 (n x R)."""
    a = rng.integers(0, 2, (n, R), dtype=np.int8) * 2 - 1
    b = rng.integers(0, 2, (n, R), dtype=np.int8) * 2 - 1
    return 1.0 + (a + b) * 2.0 ** -1.5


def weighted_quantile(y: np.ndarray, w: np.ndarray, tau: float) -> float:
    o = np.argsort(y)
    cw = np.cumsum(w[o]) / w.sum()
    return float(y[o][np.searchsorted(cw, tau)])


def rif_quantile(y: np.ndarray, w: np.ndarray, tau: float = 0.5) -> np.ndarray:
    """Recentred influence function of the weighted unconditional tau-quantile (Firpo, Fortin
    and Lemieux 2009): q + (tau - 1[y <= q]) / f(q), with a Gaussian kernel density at q and
    Silverman's bandwidth. Regressing it on the H3 design gives the median-gap robustness."""
    q = weighted_quantile(y, w, tau)
    ws = w / w.sum()
    mu = ws @ y
    sd = np.sqrt(ws @ (y - mu) ** 2)
    iqr = weighted_quantile(y, w, 0.75) - weighted_quantile(y, w, 0.25)
    n_eff = w.sum() ** 2 / np.sum(w * w)
    h = 0.9 * min(sd, iqr / 1.34) * n_eff ** -0.2
    f = float(ws @ stats.norm.pdf((y - q) / h) / h)
    return q + (tau - (y <= q)) / f


def weighted_quantile_bins(e: np.ndarray, w: np.ndarray, k: int = 5) -> np.ndarray:
    """Employment-weighted exposure quantile bins 0..k-1 (section 5; binned level effects)."""
    o = np.argsort(e, kind="stable")
    cw = np.cumsum(w[o]) / w.sum()
    b = np.minimum((cw * k - 1e-12).astype(int), k - 1)
    out = np.empty(len(e), int)
    out[o] = np.maximum(b, 0)
    return out


# ============================================================================ shift-share


def industry_exposure(shares: np.ndarray, e_occ: np.ndarray) -> np.ndarray:
    """E_i = sum_o s_io e_o (section 3.2), shares = industry x occupation staffing shares."""
    return shares @ e_occ


def shock_effective_n(shares: np.ndarray, unit_w: np.ndarray) -> float:
    """Shock-level effective sample size 1 / sum_o s_o^2, s_o = sum_i w_i s_io / sum_i w_i
    (Borusyak-Hull-Jaravel; ES 'Shift-share exposure')."""
    s = unit_w @ shares / unit_w.sum()
    s = s / s.sum()
    return float(1.0 / np.sum(s * s))


def akm_se(y: np.ndarray, x: np.ndarray, controls: np.ndarray | None, shares: np.ndarray,
           w: np.ndarray | None = None) -> dict:
    """Adao-Kolesar-Morales (2019) standard error for the coefficient on a shift-share regressor
    x = shares @ shocks in a linear regression of y on x and controls (weights w): with x_tilde
    and the residual e from the full regression, Xhat = (S'S)^{-1} S' x_tilde,
    V = sum_o Xhat_o^2 (sum_i s_io w_i e_i)^2 / (sum_i w_i x_tilde_i^2)^2. Needs the share matrix
    S (units x shocks) to have full column rank: more units than shocks, which the H1 industry x
    occupation layout does not have (design note, question). Also returns the AKM0 version
    (residuals under the null)."""
    n = len(y)
    w = np.ones(n) if w is None else w
    C = np.ones((n, 1)) if controls is None else np.column_stack([np.ones(n), controls])
    sw = np.sqrt(w)
    def resid(v, M):
        return v - M @ np.linalg.lstsq(M * sw[:, None], v * sw, rcond=None)[0]
    xt = resid(x, C)
    X = np.column_stack([x, C])
    coef = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)[0]
    e = y - X @ coef
    if np.linalg.matrix_rank(shares) < shares.shape[1]:
        raise ValueError("share matrix has rank below the number of shocks: AKM not identified")
    Xhat = np.linalg.lstsq(shares, xt, rcond=None)[0]
    den = np.sum(w * xt * xt)
    R = shares.T @ (w * e)
    V = np.sum(Xhat ** 2 * R ** 2) / den ** 2
    e0 = resid(y, C)
    R0 = shares.T @ (w * e0)
    V0 = np.sum(Xhat ** 2 * R0 ** 2) / den ** 2
    return {"beta": float(coef[0]), "se_akm": float(np.sqrt(V)), "se_akm0_null": float(np.sqrt(V0))}


# ============================================================================ magnitudes, M1


def missing_jobs(beta: float, e: np.ndarray, N_junior_2019: np.ndarray) -> float:
    """Section 11: sum over units with e > 0 of (1 - exp(beta e)) N_J,2019 (positive = missing,
    negative = additional). The same formula gives missing hires per year with industry exposure
    and 2019 junior hires."""
    pos = e > 0
    return float(np.sum((1.0 - np.exp(beta * e[pos])) * N_junior_2019[pos]))


def wage_bill(beta: float, e: np.ndarray, N_junior_2019: np.ndarray,
              mean_earn_2019: np.ndarray) -> float:
    """Missing jobs times the 2019 mean annual earnings of juniors in those occupations."""
    pos = e > 0
    return float(np.sum((1.0 - np.exp(beta * e[pos])) * N_junior_2019[pos] * mean_earn_2019[pos]))


def magnitude_interval(fn, lo: float, hi: float) -> tuple[float, float]:
    """Interval for a magnitude monotone in beta: the magnitudes at the coefficient's interval
    endpoints, ordered."""
    a, b = fn(lo), fn(hi)
    return (min(a, b), max(a, b))


def lifetime_pv(loss0: float, annual_earnings: float, years: int = 10, rate: float = 0.03) -> float:
    """Section 11 illustration: present value of lost earnings when the initial loss `loss0`
    (0.05 or 0.09) fades linearly to zero by year 10: loss in year t = loss0 (years - t)/(years - 1)
    for t = 1..years (year 1 = loss0, year 10 = 0), discounted to year 1 at `rate`. The exact fade
    convention is this module's reading; listed in the design note."""
    t = np.arange(1, years + 1)
    loss = loss0 * (years - t) / (years - 1)
    return float(np.sum(loss * annual_earnings / (1 + rate) ** (t - 1)))


def pipeline_m1(beta: float, e: np.ndarray, N_junior_y: np.ndarray, N_3134_2019: np.ndarray,
                N_2225_2010: np.ndarray, group: np.ndarray | None = None) -> dict:
    """M1: Delta S_{o,y+9} = pi_o Delta J_{o,y}, pi_o = N_{o,31-34,2019} / N_{o,22-25,2010},
    Delta J_{o,y} = (exp(beta e_o) - 1) N_{o,J,y} for occupations with e_o > 0 (the section 11
    counterfactual; negative = fewer next-stage workers). Totals by major group if given."""
    pi = np.divide(N_3134_2019, N_2225_2010, out=np.full(len(e), np.nan),
                   where=N_2225_2010 > 0)
    dJ = np.where(e > 0, (np.exp(beta * e) - 1.0) * N_junior_y, 0.0)
    dS = np.where(e > 0, np.nan_to_num(pi) * dJ, 0.0)
    out = {"pi": pi, "dJ": dJ, "dS": dS, "total": float(dS.sum())}
    if group is not None:
        out["by_group"] = pd.Series(dS).groupby(group).sum()
    return out


def m1_band(beta_lo: float, beta_hi: float, e: np.ndarray, N_junior_y: np.ndarray,
            N_3134_2019: np.ndarray, N_2225_2010: np.ndarray, N_3134_rep: np.ndarray,
            N_2225_rep: np.ndarray, z: float, group: np.ndarray | None = None) -> pd.DataFrame:
    """Band for M1 (section 11): beta's interval crossed with pi's sampling uncertainty. For each
    endpoint b of beta's interval, the total Delta S (by group) has an SDR standard error from the
    80 replicate pi's (N_*_rep: occupations x 80); the band is
    [min_b (Delta S(b) - z se(b)), max_b (Delta S(b) + z se(b))]. Junior counts N_J,y are held at
    their estimate (their sampling error is inside beta's interval)."""
    grp = np.zeros(len(e), int) if group is None else np.asarray(group)
    rows = []
    for b in (beta_lo, beta_hi):
        main = pipeline_m1(b, e, N_junior_y, N_3134_2019, N_2225_2010, grp)["by_group"]
        reps = np.column_stack([
            pipeline_m1(b, e, N_junior_y, N_3134_rep[:, r], N_2225_rep[:, r], grp)["by_group"]
            for r in range(N_3134_rep.shape[1])])
        se = np.sqrt(4.0 / reps.shape[1] * np.sum((reps - main.to_numpy()[:, None]) ** 2, axis=1))
        rows.append(pd.DataFrame({"group": main.index, "beta": b, "dS": main.to_numpy(), "se": se}))
    d = pd.concat(rows)
    d["lo"], d["hi"] = d.dS - z * d.se, d.dS + z * d.se
    return d.groupby("group").agg(lo=("lo", "min"), hi=("hi", "max")).reset_index()


# ============================================================================ robustness helpers


def occupation_rate_sensitivity(mix: np.ndarray, rho_ind: np.ndarray) -> np.ndarray:
    """Section 6.5, the occupation analogue for H2: rho_o = sum_i m_oi rho_i with m_oi the 2019
    industry mix of occupation o (rows sum to 1)."""
    return mix @ rho_ind


def leave_one_out(df: pd.DataFrame, group_col: str, fit) -> pd.DataFrame:
    """Robustness 16: `fit(subframe)` -> dict with 'beta' and 'se' on the sample without each
    group (sector) in turn."""
    rows = []
    for g in sorted(df[group_col].unique()):
        r = fit(df[df[group_col] != g])
        rows.append({"left_out": g, "beta": r["beta"], "se": r["se"]})
    return pd.DataFrame(rows)


def bin_columns(df: pd.DataFrame, bins: np.ndarray, unit_col: str, jpost: str = "jpost",
                ref: int = 0, prefix: str = "bin") -> list[str]:
    """Binned level effects (section 5; ES 'Continuous intensity'): bin_k x Post x J for every
    exposure bin but the reference; bins indexed by unit (bins[unit])."""
    b = bins[df[unit_col].to_numpy()]
    cols = []
    for k in range(int(bins.max()) + 1):
        if k == ref:
            continue
        c = f"{prefix}{k}"
        df[c] = (b == k) * df[jpost].to_numpy()
        cols.append(c)
    return cols


def rm_intervals(es: pd.DataFrame, mbar=(0.5, 1.0, 2.0), out_csv=None,
                 n_gap: int | None = None, mode: str = "inflate", grid: str = "default"
                 ) -> pd.DataFrame:
    """Rambachan-Roth relative-magnitudes 95% intervals for the average post-period effect
    (section 8), by R HonestDiD (R/p4_honestdid.R), for every row of `es` (columns rep, n_pre,
    b0.., V0.., as p4_dryrun writes them). `n_gap` unobserved periods (the excluded years) sit
    between the reference and the first observed post period, so the bound scales with elapsed
    time (author decision 2026-10-29); default: the frame's n_gap column, else 0. `mode` is how
    the gap enters (R/p4_honestdid.R): "inflate" (the first dry run: inserted periods with 1e4x
    variance), "zero" (variant (a) of the author decision 2026-11-01: inserted periods without
    the variance inflation, free nuisance) or "step" (variant (b): no inserted periods, the first
    post step bounded by M-bar x (n_gap + 1)). `grid` "default" is HonestDiD's +-20 sd of the
    target; "wide" adds the span of the relative-magnitudes identified set (R script)."""
    import subprocess
    import tempfile
    from pathlib import Path
    root = Path(__file__).resolve().parents[3]
    with tempfile.TemporaryDirectory() as tmp:
        inp = Path(tmp) / "es.parquet"
        out = Path(out_csv) if out_csv else Path(tmp) / "rm.csv"
        es.to_parquet(inp)
        subprocess.run(["Rscript", str(root / "R" / "p4_honestdid.R"), str(inp), str(out),
                        str(int(es.n_pre.iloc[0])), ",".join(str(m) for m in mbar),
                        str(int(n_gap if n_gap is not None else
                                es.n_gap.iloc[0] if "n_gap" in es else 0)), mode, grid],
                       cwd=root, check=True, capture_output=True)
        return pd.read_csv(out)


# ============================================================================ AKM for H1 by groups


def group_shares(shares: np.ndarray, group: np.ndarray, n_groups: int | None = None) -> np.ndarray:
    """Industry x major-group staffing shares: s_ig = sum over occupations o in g of s_io."""
    G = n_groups or int(group.max()) + 1
    out = np.zeros((shares.shape[0], G))
    for g in range(G):
        out[:, g] = shares[:, group == g].sum(axis=1)
    return out


def h1_industry_change(cells: pd.DataFrame, y: np.ndarray, pre: list[int], post: list[int]
                       ) -> pd.DataFrame:
    """The linear form of H1 used for the shift-share diagnostic: per industry, the pre-to-post
    change in the log junior-senior gap of national hires,
    [ln H_J,post - ln H_S,post] - [ln H_J,pre - ln H_S,pre] (window sums over states and
    quarters; suppressed cells skipped), with the industry's exposure E."""
    d = cells.assign(y=y)
    d = d[d.y.notna() & d.t.isin(pre + post)]
    d["win"] = np.where(d.t.isin(post), "post", "pre")
    s = d.groupby(["unit", "win", "age"]).y.sum().unstack(["win", "age"])
    chg = (np.log(s[("post", 1)]) - np.log(s[("post", 0)])
           - np.log(s[("pre", 1)]) + np.log(s[("pre", 0)]))
    E = d.groupby("unit").E.first()
    return pd.DataFrame({"unit": chg.index, "dgap": chg.to_numpy(), "E": E.loc[chg.index].to_numpy()})


def akm_major_groups(y: np.ndarray, x: np.ndarray, shares: np.ndarray, group: np.ndarray,
                     controls: np.ndarray | None = None, w: np.ndarray | None = None,
                     unit_w: np.ndarray | None = None) -> dict:
    """AKM standard error for H1 with the 22 major occupation groups as the shocks (author
    decision 2026-10-29, before the freeze: the 476 occupation shocks exceed the about 300
    industries, so the occupation-level AKM is not identified). The industry regressor x is
    projected on the industry x group shares (AKM's Xhat), so within-group variation in
    occupation exposure is treated as part of the residual design. Reported with the effective
    number of shocks 1/HHI of the group weights."""
    SG = group_shares(shares, group)
    SG = SG[:, SG.sum(axis=0) > 0]
    r = akm_se(y, x, controls, SG, w)
    r["eff_n_shocks"] = shock_effective_n(SG, np.ones(len(y)) if unit_w is None else unit_w)
    r["n_shocks"] = SG.shape[1]
    return r
