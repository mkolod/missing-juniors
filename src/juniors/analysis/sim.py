"""Paper 4 dry run: simulated layouts and outcomes (preregistration/p4_missing_juniors.md, s. 13).

No Paper 4 data file is read and no real Paper 4 outcome is used. The layout check (section 0.1
step 2) has not been done, so every layout here is SIMULATED where the preregistration asks for the
real one: the QWI state x NAICS 4-digit cells and their suppression pattern, the ACS OCC2010 x year
sample counts, the J2J state x sector cells, the occupation exposure scores, the OEWS staffing
shares and the 2-year Treasury yield path. Section 13's checks are to be re-run on the real layout
after the layout check. Every scale below (sizes, variances, shares) is an assumption that only
sets the noise level; none is estimated from data.

Conventions. Age a = 1 is the junior band (QWI 22-24, ACS 22-25; J2J 25-34 for S2), a = 0 the
senior band (35-54). Quarters are integers t = 4 * year + (quarter - 1). Every planted effect
enters the log mean of the junior cell as beta * exposure * Post.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

# ---- windows (section 1.4, section 8) --------------------------------------------------------


def qtr(year: int, q: int) -> int:
    return 4 * year + q - 1


def quarter_range(y0: int, q0: int, y1: int, q1: int) -> list[int]:
    return list(range(qtr(y0, q0), qtr(y1, q1) + 1))


QWI_PRE = quarter_range(2015, 1, 2019, 4)          # 20 quarters
QWI_POST = quarter_range(2023, 1, 2025, 3)         # 11 quarters (release R2026Q3)
QWI_REF = qtr(2019, 4)                             # event-study reference quarter (section 6.1)
QWI_REFS = quarter_range(2019, 1, 2019, 4)         # identified reference set (design note)
RATE_PRE = quarter_range(2005, 1, 2019, 4)         # step 1 of the rate-sensitivity control
ACS_PRE = [2015, 2016, 2017, 2018, 2019]
ACS_POST = [2023, 2024]                            # 2025 joins if released before the freeze
ACS_REF = 2019

# ---- exposure and staffing assumptions (not data) --------------------------------------------
N_OCC = 476                 # OCC2010 cells with exposure (p3 exposure file row count, s. 0.2)
N_MAJOR = 22                # major occupation groups
MAJOR_SD = 1.2              # sd of major-group mean exposure (occupation sd is 1 after scaling)
OCC_EMP_SD = 1.3            # lognormal sd of occupation employment (OEWS-like weights)
N_IND = 300                 # NAICS 4-digit industries (section 7: about 300 clusters)
N_SECTOR = 20               # J2J sectors (section 7: about 20)
STAFF_ALPHA = 0.08          # Dirichlet concentration of industry staffing over major groups
N_STATES = 51

# ---- QWI hires assumptions -------------------------------------------------------------------
QWI = {"state_sd": 0.9, "ind_sd": 1.3, "cell_sd": 0.6,   # lognormal size components
       "junior_median": 25.0,                            # median junior new hires per cell-quarter
       "senior_ratio": 2.8, "senior_ratio_sd": 0.5,      # senior / junior hires by industry
       "season_sd": 0.08,                                # alpha_{s,i,a,q}
       "sat_sd": 0.05, "sit_sd": 0.08,                   # gamma_{s,a,t}, delta_{s,i,t}
       # shocks the fixed effects do not absorb (they set the noise of beta_1):
       "iay_sd": 0.07,      # industry x age x year, common to all states (clustered by industry)
       "iat_sd": 0.03,      # industry x age x quarter
       "siat_sd": 0.05,     # state x industry x age x quarter
       "suppress_below": 2.0, "suppress_p": 0.7, "suppress_random": 0.01}

# ---- ACS assumptions -------------------------------------------------------------------------
ACS = {"junior_sample_median": 100.0, "occ_size_sd": 1.2,   # sample juniors per occupation-year
       "senior_ratio": 5.0, "senior_ratio_sd": 0.5,
       "sample_frac": 0.01, "weight_sd": 0.4,               # 1% sample; lognormal PWGTP spread
       "oa_sd": 0.3, "ay_sd": 0.03, "oy_sd": 0.05,          # absorbed effects
       "u_oay_sd": 0.085,   # unabsorbed occupation x age x year shocks: pre-post change sd 0.10
       "ftfy_junior": 0.45, "ftfy_senior": 0.70, "ftfy_sd": 0.3,
       "wage_v_sd": 0.03,   # unabsorbed occupation x age x year wage shocks
       "wage_eps_sd": 0.5}  # person log-wage noise
N_EDUC, N_RACE = 3, 4

# ---- J2J (S2) assumptions --------------------------------------------------------------------
J2J = {"state_sd": 0.9, "sector_sd": 0.8, "cell_sd": 0.4, "junior_median": 300.0,
       "senior_ratio": 1.6, "senior_ratio_sd": 0.3, "season_sd": 0.05, "sat_sd": 0.04,
       "sit_sd": 0.06, "iay_sd": 0.05, "iat_sd": 0.03, "siat_sd": 0.05}


def nb1(mu: np.ndarray, phi: float, rng: np.random.Generator) -> np.ndarray:
    """Counts with mean mu and variance phi * mu (gamma-Poisson; phi = 1 is Poisson). Section 13
    names 'overdispersion phi in {1, 3}'; this reads phi as the variance-to-mean ratio."""
    if phi <= 1.0:
        return rng.poisson(mu).astype(float)
    shape = mu / (phi - 1.0)
    return rng.poisson(rng.gamma(shape, phi - 1.0)).astype(float)


# ---------------------------------------------------------------------------- exposure


@dataclass
class Exposure:
    e_occ: np.ndarray            # standardised occupation exposure (mean 0, sd 1, emp-weighted)
    occ_emp: np.ndarray          # occupation employment weights (sum 1)
    major: np.ndarray            # major group of each occupation
    shares: np.ndarray           # industry x occupation staffing shares (rows sum to 1)
    E_ind: np.ndarray            # industry exposure sum_o s_io e_o (not re-standardised)
    ind_emp: np.ndarray          # industry employment weights (sum 1)
    meta: dict = field(default_factory=dict)


def simulate_exposure(seed: int, n_occ: int = N_OCC, n_ind: int = N_IND) -> Exposure:
    """Simulated occupation exposure, OEWS-like weights and staffing shares (section 3.2, 5).
    The real inputs (Eloundou scores at 0471612, OEWS May 2019/2021) replace these after the
    layout check; this keeps their structure (scores clustered by major group; industries staffed
    from a few major groups)."""
    from ailabor.analysis.p4_estimators import industry_exposure
    rng = np.random.default_rng([seed, 401])
    major = rng.integers(0, N_MAJOR, n_occ)
    raw = rng.normal(0, MAJOR_SD, N_MAJOR)[major] + rng.normal(0, 1, n_occ)
    emp = np.exp(rng.normal(0, OCC_EMP_SD, n_occ))
    emp /= emp.sum()
    mu = np.sum(emp * raw)
    sd = np.sqrt(np.sum(emp * (raw - mu) ** 2))
    e = (raw - mu) / sd
    shares = np.zeros((n_ind, n_occ))
    for i in range(n_ind):
        g = rng.dirichlet(np.full(N_MAJOR, STAFF_ALPHA))
        w = g[major] * emp * np.exp(rng.normal(0, 0.5, n_occ))
        shares[i] = w / w.sum()
    E = industry_exposure(shares, e)
    ind_emp = np.exp(rng.normal(0, 1.0, n_ind))
    ind_emp /= ind_emp.sum()
    meta = {"sd_E_ind": float(np.std(E)), "sd_E_ind_weighted": float(
        np.sqrt(np.sum(ind_emp * (E - np.sum(ind_emp * E)) ** 2)))}
    return Exposure(e, emp, major, shares, E, ind_emp, meta)


# ---------------------------------------------------------------------------- QWI (H1, S1, S2)


@dataclass
class PanelLayout:
    """State x unit x age x quarter count panel (QWI hires for H1; J2J for S2)."""
    cells: pd.DataFrame          # one row per cell; columns below
    E_unit: np.ndarray           # exposure of each unit (industry or sector)
    base_log_mu: np.ndarray      # log mean of each cell without planted effects or shocks
    keys: dict                   # integer codes for shocks
    params: dict
    suppressed: np.ndarray       # True where the cell is suppressed (missing)
    meta: dict = field(default_factory=dict)


def panel_layout(seed: int, E_unit: np.ndarray, quarters: list[int], params: dict,
                 n_states: int = N_STATES, suppression: bool = True) -> PanelLayout:
    rng = np.random.default_rng([seed, 402])
    n_u = len(E_unit)
    s_eff = rng.normal(0, params["state_sd"], n_states)
    u_eff = rng.normal(0, params.get("ind_sd", params.get("sector_sd")), n_u)
    su = s_eff[:, None] + u_eff[None, :] + rng.normal(0, params["cell_sd"], (n_states, n_u))
    su += np.log(params["junior_median"]) - np.median(su)
    ratio = np.log(params["senior_ratio"]) + rng.normal(0, params["senior_ratio_sd"], n_u)
    T = np.array(quarters)
    s, u, a, t = (x.ravel() for x in np.meshgrid(np.arange(n_states), np.arange(n_u),
                                                 np.array([1, 0]), T, indexing="ij"))
    base = su[s, u] + np.where(a == 0, ratio[u], 0.0)
    q = t % 4
    season = rng.normal(0, params["season_sd"], (n_states, n_u, 2, 4))
    nt = len(T)
    tix = np.searchsorted(T, t)
    gam = rng.normal(0, params["sat_sd"], (n_states, 2, nt))
    dlt = rng.normal(0, params["sit_sd"], (n_states, n_u, nt))
    base = base + season[s, u, a, q] + gam[s, a, tix] + dlt[s, u, tix]
    year = t // 4
    cells = pd.DataFrame({"state": s, "unit": u, "age": a, "t": t, "q": q, "year": year,
                          "post": (t >= qtr(2023, 1)).astype(np.int8)})
    cells["E"] = E_unit[u]
    cells["x"] = cells.E * cells.post * cells.age
    cells["jpost"] = (cells.post * cells.age).astype(float)
    # Fixed-effect codes (section 6.1): alpha_{s,i,a,q}, gamma_{s,a,t}, delta_{s,i,t}.
    cells["fe_siaq"] = ((s * n_u + u) * 2 + a) * 4 + q
    cells["fe_sat"] = (s * 2 + a) * nt + tix
    cells["fe_sit"] = (s * n_u + u) * nt + tix
    years = np.unique(year)
    keys = {"iay": (u * 2 + a) * len(years) + np.searchsorted(years, year),
            "n_iay": n_u * 2 * len(years), "iat": (u * 2 + a) * nt + tix, "n_iat": n_u * 2 * nt}
    if suppression:
        small = np.exp(base) < params.get("suppress_below", 0.0)
        supp = (small & (rng.random(len(base)) < params.get("suppress_p", 0.0))) | (
            rng.random(len(base)) < params.get("suppress_random", 0.0))
    else:
        supp = np.zeros(len(base), bool)
    meta = {"n_cells": len(cells), "n_suppressed": int(supp.sum()),
            "share_suppressed_junior": float(supp[a == 1].mean()),
            "median_junior_mu": float(np.median(np.exp(base[a == 1]))),
            "n_units": int(n_u), "n_states": int(n_states), "n_quarters": int(nt)}
    return PanelLayout(cells, E_unit, base, keys, dict(params), supp, meta)


def qwi_layout(seed: int, n_states: int = N_STATES, n_ind: int = N_IND,
               quarters: list[int] | None = None, exposure: Exposure | None = None) -> PanelLayout:
    """H1 layout: state x NAICS 4-digit x {22-24, 35-54} x quarter (sections 3.2, 6.1),
    pre 2015Q1-2019Q4 and post 2023Q1-2025Q3 by default. SIMULATED (see module docstring)."""
    ex = exposure or simulate_exposure(seed, n_ind=n_ind)
    lay = panel_layout(seed, ex.E_ind[:n_ind], quarters or QWI_PRE + QWI_POST, QWI, n_states)
    lay.meta["exposure"] = ex.meta
    return lay


def j2j_layout(seed: int, n_states: int = N_STATES, n_sector: int = N_SECTOR,
               quarters: list[int] | None = None) -> PanelLayout:
    """S2 layout: state x sector x {25-34, 35-54} x quarter. Sector exposure from simulated
    staffing over the simulated occupations (sd about 0.3, section 12)."""
    ex = simulate_exposure(seed + 1000, n_ind=n_sector)
    lay = panel_layout(seed, ex.E_ind, quarters or QWI_PRE + QWI_POST, J2J, n_states,
                       suppression=False)
    lay.meta["sd_E_sector"] = float(np.std(ex.E_ind))
    return lay


def panel_outcome(lay: PanelLayout, beta: float, rng: np.random.Generator, phi: float = 1.0,
                  pretrend: float = 0.0, group: np.ndarray | None = None,
                  beta_group: float = 0.0, extra_log_mu: np.ndarray | None = None) -> np.ndarray:
    """Counts for one replication: NB1 with variance phi * mean around the layout's mean with
    beta * E * Post * J planted, unabsorbed shocks, an optional linear pre-trend
    `pretrend` * E * J * (years from the reference quarter), and an optional group effect
    (S1: beta_group on the junior post cells of the units in `group`). Suppressed cells are NaN."""
    p = lay.params
    c = lay.cells
    k = lay.keys
    log_mu = lay.base_log_mu + beta * c.x.to_numpy()
    log_mu = log_mu + rng.normal(0, p["iay_sd"], k["n_iay"])[k["iay"]]
    log_mu = log_mu + rng.normal(0, p["iat_sd"], k["n_iat"])[k["iat"]]
    log_mu = log_mu + rng.normal(0, p["siat_sd"], len(c))
    if pretrend:
        log_mu = log_mu + pretrend * (c.E * c.age * (c.t - QWI_REF) / 4.0).to_numpy()
    if group is not None and beta_group:
        log_mu = log_mu + beta_group * (np.isin(c.unit, group) * c.jpost).to_numpy()
    if extra_log_mu is not None:
        log_mu = log_mu + extra_log_mu
    y = nb1(np.exp(log_mu), phi, rng)
    y[lay.suppressed] = np.nan
    return y


# ---------------------------------------------------------------------------- rate sensitivity


def yield_path(quarters: list[int]) -> np.ndarray:
    """Stylised 2-year Treasury yield, in percentage points (NOT FRED data; nothing downloaded):
    high and falling 2005-2008, near zero 2009-2014, then flat within the H1 pre window (1.5) and
    the post window (4.3), so the generated-regressor check has a clean truth (design note)."""
    out = []
    for t in quarters:
        y = t / 4
        if y < 2007.5:
            v = 4.3 + 0.4 * np.sin(y)
        elif y < 2009:
            v = 4.3 - 2.8 * (y - 2007.5)
        elif y < 2015:
            v = 0.3 + 0.1 * np.cos(4 * y)
        elif y < 2020:
            v = 1.5
        else:
            v = 4.3
        out.append(v)
    return np.array(out)


@dataclass
class RateLayout:
    """National sums, industry x age x quarter, 2005Q1-2019Q4 (step 1) plus 2023Q1-2025Q3."""
    cells: pd.DataFrame
    rho: np.ndarray              # true junior-gap sensitivity per industry (log points per pp)
    base_log_mu: np.ndarray
    keys: dict
    E_unit: np.ndarray
    meta: dict = field(default_factory=dict)


RATE = {"rho_mean": -0.02, "rho_sd": 0.02, "rho_E_corr": -0.4, "ind_sd": 1.3,
        "junior_median": 1200.0, "senior_ratio": 2.8, "senior_ratio_sd": 0.5,
        "season_sd": 0.05, "at_sd": 0.03, "it_sd": 0.05, "iay_sd": 0.05, "iat_sd": 0.03}


def rate_layout(seed: int, n_ind: int = N_IND) -> RateLayout:
    rng = np.random.default_rng([seed, 403])
    ex = simulate_exposure(seed, n_ind=n_ind)
    E = ex.E_ind
    z = (E - E.mean()) / E.std()
    r = RATE
    rho = r["rho_mean"] + r["rho_sd"] * (r["rho_E_corr"] * z
                                         + np.sqrt(1 - r["rho_E_corr"] ** 2) * rng.normal(size=n_ind))
    T = np.array(RATE_PRE + QWI_POST)
    nt = len(T)
    u, a, t = (x.ravel() for x in np.meshgrid(np.arange(n_ind), np.array([1, 0]), T,
                                              indexing="ij"))
    tix = np.searchsorted(T, t)
    size = rng.normal(0, r["ind_sd"], n_ind)
    size += np.log(r["junior_median"]) - np.median(size)
    ratio = np.log(r["senior_ratio"]) + rng.normal(0, r["senior_ratio_sd"], n_ind)
    q = t % 4
    base = (size[u] + np.where(a == 0, ratio[u], 0.0)
            + rng.normal(0, r["season_sd"], (n_ind, 2, 4))[u, a, q]
            + rng.normal(0, r["at_sd"], (2, nt))[a, tix]
            + rng.normal(0, r["it_sd"], (n_ind, nt))[u, tix])
    y2 = yield_path(list(T))
    base = base + rho[u] * y2[tix] * a
    year = t // 4
    cells = pd.DataFrame({"unit": u, "age": a, "t": t, "q": q, "year": year, "y2": y2[tix],
                          "post": (t >= qtr(2023, 1)).astype(np.int8)})
    cells["E"] = E[u]
    cells["x"] = cells.E * cells.post * cells.age
    cells["jpost"] = (cells.post * cells.age).astype(float)
    cells["fe_iaq"] = (u * 2 + a) * 4 + q
    cells["fe_at"] = a * nt + tix
    cells["fe_it"] = u * nt + tix
    years = np.unique(year)
    keys = {"iay": (u * 2 + a) * len(years) + np.searchsorted(years, year),
            "n_iay": n_ind * 2 * len(years), "iat": (u * 2 + a) * nt + tix, "n_iat": n_ind * 2 * nt}
    meta = {"corr_rho_E": float(np.corrcoef(rho, E)[0, 1]), "n_cells": len(cells)}
    return RateLayout(cells, rho, base, keys, E, meta)


def rate_outcome(lay: RateLayout, beta: float, rng: np.random.Generator,
                 phi: float = 1.0) -> np.ndarray:
    c, k = lay.cells, lay.keys
    log_mu = lay.base_log_mu + beta * c.x.to_numpy()
    log_mu = log_mu + rng.normal(0, RATE["iay_sd"], k["n_iay"])[k["iay"]]
    log_mu = log_mu + rng.normal(0, RATE["iat_sd"], k["n_iat"])[k["iat"]]
    return nb1(np.exp(log_mu), phi, rng)


# ---------------------------------------------------------------------------- ACS (H2, H3, S1)


@dataclass
class ACSLayout:
    occ: pd.DataFrame            # one row per occupation: e, size, ratio, ftfy shares, software
    years: list[int]
    cells: pd.DataFrame          # occupation x age x year
    base_log_N: np.ndarray       # log population of each cell (no planted effect, no shock)
    exposure: Exposure
    software: np.ndarray         # the three software occupations (S1)
    s1_pool: np.ndarray          # placebo pool: 2019 junior employment above the software median
    meta: dict = field(default_factory=dict)


def acs_layout(seed: int, years: list[int] | None = None, n_occ: int = N_OCC,
               scale: float = 1.0) -> ACSLayout:
    """H2/H3 layout: simulated OCC2010 x {22-25, 35-54} x year sample counts (median about 100
    sample juniors per occupation-year, section 12). `scale` multiplies sample sizes (tests)."""
    rng = np.random.default_rng([seed, 404])
    ex = simulate_exposure(seed, n_occ=n_occ)
    years = years or ACS_PRE + ACS_POST
    p = ACS
    size = rng.normal(0, p["occ_size_sd"], n_occ)
    size += np.log(p["junior_sample_median"] * scale) - np.median(size)
    ratio = np.log(p["senior_ratio"]) + rng.normal(0, p["senior_ratio_sd"], n_occ)
    ft = np.column_stack([
        1 / (1 + np.exp(-(np.log(p["ftfy_senior"] / (1 - p["ftfy_senior"]))
                          + rng.normal(0, p["ftfy_sd"], n_occ)))),
        1 / (1 + np.exp(-(np.log(p["ftfy_junior"] / (1 - p["ftfy_junior"]))
                          + rng.normal(0, p["ftfy_sd"], n_occ))))])
    educ_p = rng.dirichlet(np.ones(N_EDUC) * 2, n_occ)
    # Software group (S1): three occupations at the 72nd-97th exposure percentiles.
    pct = np.argsort(np.argsort(ex.e_occ)) / (n_occ - 1)
    cand = np.flatnonzero((pct >= 0.72) & (pct <= 0.97))
    software = np.sort(rng.choice(cand, 3, replace=False))
    occ = pd.DataFrame({"e": ex.e_occ, "log_size": size, "ratio": ratio, "ftfy_senior": ft[:, 0],
                        "ftfy_junior": ft[:, 1], "major": ex.major})
    o, a, y = (x.ravel() for x in np.meshgrid(np.arange(n_occ), np.array([1, 0]),
                                              np.array(years), indexing="ij"))
    ny = len(years)
    yix = np.searchsorted(years, y)
    # log population = log(sample size / sampling fraction) + absorbed effects.
    base = (size[o] + np.where(a == 0, ratio[o], 0.0) - np.log(p["sample_frac"])
            + rng.normal(0, p["oa_sd"], (n_occ, 2))[o, a]
            + rng.normal(0, p["ay_sd"], (2, ny))[a, yix]
            + rng.normal(0, p["oy_sd"], (n_occ, ny))[o, yix])
    post = (y >= 2023).astype(np.int8)
    cells = pd.DataFrame({"occ": o, "age": a, "year": y, "post": post})
    cells["e"] = ex.e_occ[o]
    cells["x"] = cells.e * cells.post * cells.age
    cells["jpost"] = (cells.post * cells.age).astype(float)
    cells["fe_oa"] = o * 2 + a
    cells["fe_ay"] = a * ny + yix
    cells["fe_oy"] = o * ny + yix
    j19 = np.exp(size)        # expected 2019 junior sample size up to common factors
    med_sw = np.median(j19[software])
    pool = np.setdiff1d(np.flatnonzero(j19 > med_sw), software)
    meta = {"n_occ": n_occ, "years": years, "median_junior_sample": float(np.median(np.exp(size))),
            "software_pct": pct[software].round(3).tolist(), "s1_pool_size": len(pool),
            "exposure": ex.meta}
    lay = ACSLayout(occ, list(years), cells, base, ex, software, pool, meta)
    lay.occ["educ_p"] = list(educ_p)
    return lay


@dataclass
class ACSDraw:
    """One replication of the ACS: weighted cell counts (H2), their simulated SDR replicates, and
    the H3 person file."""
    N: np.ndarray                # weighted employment count per cell (sum of PWGTP)
    N_rep: np.ndarray | None     # cells x 80 SDR replicate counts
    n: np.ndarray                # sample persons per cell
    persons: pd.DataFrame | None # H3 sample (full-time full-year wage and salary workers)


def acs_outcome(lay: ACSLayout, beta2: float, beta3: float, rng: np.random.Generator,
                pretrend2: float = 0.0, pretrend3: float = 0.0, beta_s1: float = 0.0,
                replicates: int = 80, persons: bool = True) -> ACSDraw:
    """Population N* = exp(base + beta2 e Post J + u_oay [+ pre-trend] [+ S1 effect]); sample
    persons n ~ Poisson(f N*), PWGTP lognormal around 1/f. SDR replicate counts per cell:
    R_r = N + 2^(-3/2) sum_i w_i (a_ir + b_ir) with Rademacher a, b (the ACS successive-difference
    factors 1 +- 2^(-3/2) per row pair), drawn per cell as N(0, sum w^2 / 4), whose SDR variance
    4/80 sum_r (R_r - N)^2 has mean sum w^2 (the with-replacement variance of the total)."""
    p = ACS
    c = lay.cells
    o, a, y = c.occ.to_numpy(), c.age.to_numpy(), c.year.to_numpy()
    log_n = lay.base_log_N + beta2 * c.x.to_numpy() + rng.normal(0, p["u_oay_sd"], len(c))
    rel = (y - ACS_REF).astype(float)
    if pretrend2:
        log_n = log_n + pretrend2 * c.e.to_numpy() * a * rel
    if beta_s1:
        log_n = log_n + beta_s1 * np.isin(o, lay.software) * c.jpost.to_numpy()
    n = rng.poisson(p["sample_frac"] * np.exp(log_n))
    tot = int(n.sum())
    cell_of = np.repeat(np.arange(len(c)), n)
    sw = p["weight_sd"]
    w = np.exp(rng.normal(-sw ** 2 / 2, sw, tot)) / p["sample_frac"]
    N = np.bincount(cell_of, weights=w, minlength=len(c))
    w2 = np.bincount(cell_of, weights=w * w, minlength=len(c))
    N_rep = None
    if replicates:
        N_rep = N[:, None] + rng.normal(size=(len(c), replicates)) * (np.sqrt(w2) / 2)[:, None]
    pers = None
    if persons:
        ftfy = np.where(a == 1, lay.occ.ftfy_junior.to_numpy()[o], lay.occ.ftfy_senior.to_numpy()[o])
        keep = rng.random(tot) < ftfy[cell_of]
        ci = cell_of[keep]
        m = int(keep.sum())
        oo, aa, yy = o[ci], a[ci], y[ci]
        ep = np.stack(lay.occ.educ_p.to_numpy())[oo]
        k = (rng.random(m)[:, None] > np.cumsum(ep, axis=1)).sum(axis=1)
        k = np.minimum(k, N_EDUC - 1)
        sex = rng.integers(0, 2, m)
        race = rng.choice(N_RACE, m, p=[0.6, 0.13, 0.19, 0.08])
        state = rng.choice(N_STATES, m, p=_state_p())
        mu = _wage_mean(lay, rng, oo, aa, yy, k, sex, race, state)
        x = (lay.occ.e.to_numpy()[oo] * (yy >= 2023) * aa)
        lw = (mu + beta3 * x + pretrend3 * lay.occ.e.to_numpy()[oo] * aa * (yy - ACS_REF)
              + rng.normal(0, p["wage_v_sd"], len(c))[ci]
              + rng.normal(0, p["wage_eps_sd"], m))
        pers = pd.DataFrame({"occ": oo, "age": aa, "year": yy, "educ": k, "sex": sex,
                             "race": race, "state": state, "w": w[keep], "lnw": lw,
                             "cell": ci})
        pers["mu"] = mu
        pers["post"] = (yy >= 2023).astype(np.int8)
        pers["e"] = lay.occ.e.to_numpy()[oo]
        pers["x"] = x
        pers = pers.sort_values("occ", kind="stable").reset_index(drop=True)
    return ACSDraw(N, N_rep, n, pers)


_STATE_P = None


def _state_p() -> np.ndarray:
    global _STATE_P
    if _STATE_P is None:
        s = np.exp(np.random.default_rng(51).normal(0, 0.95, N_STATES))
        _STATE_P = s / s.sum()
    return _STATE_P


_WAGE_FX: dict = {}


def _wage_mean(lay: ACSLayout, rng, o, a, y, k, sex, race, state) -> np.ndarray:
    """Absorbed wage effects: mu_{o,a}, gamma_{a,y,k}, delta_{o,y} and X theta. Fixed per layout
    (drawn once from the layout's own stream), so replications differ only in shocks."""
    key = id(lay)
    if key not in _WAGE_FX:
        r = np.random.default_rng([len(lay.occ), 405])
        ny = len(lay.years)
        _WAGE_FX[key] = {
            "oa": 10.3 + r.normal(0, 0.35, (len(lay.occ), 2)) + np.array([0.35, 0.0]),
            "ayk": r.normal(0, 0.05, (2, ny, N_EDUC)) + np.array([0.0, 0.25, 0.45]),
            "oy": r.normal(0, 0.03, (len(lay.occ), ny)),
            "sex": np.array([0.0, -0.15]), "race": np.array([0.0, -0.1, -0.08, 0.03]),
            "state": r.normal(0, 0.08, N_STATES)}
    f = _WAGE_FX[key]
    yix = np.searchsorted(lay.years, y)
    return (f["oa"][o, a] + f["ayk"][a, yix, k] + f["oy"][o, yix] + f["sex"][sex]
            + f["race"][race] + f["state"][state])


def h3_outcome(pers: pd.DataFrame, n_cells: int, beta3: float, rng: np.random.Generator,
               pretrend3: float = 0.0) -> np.ndarray:
    """Log wages for a fixed H3 person file (the real sample counts per cell are fixed in the
    dry run, section 13 check 2): absorbed effects + beta3 e Post J + an optional linear pre-trend
    + occupation x age x year shocks + person noise."""
    p = ACS
    ci = pers.cell.to_numpy()
    return (pers.mu.to_numpy() + beta3 * pers.x.to_numpy()
            + pretrend3 * (pers.e * pers.age * (pers.year - ACS_REF)).to_numpy()
            + rng.normal(0, p["wage_v_sd"], n_cells)[ci]
            + rng.normal(0, p["wage_eps_sd"], len(pers)))
