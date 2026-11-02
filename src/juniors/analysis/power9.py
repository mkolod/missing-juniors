"""Paper 4: the power report of rule 9 (docs/econometrics_standards.md; author decision
2026-10-29) from the STORED replications of the full dry run (data/interim/p4/dryrun/mc_*.parquet),
without new simulations. Reporting only: no scenario, seed, criterion or label rule changes.
Writes power9.json beside summary.json.

For H1 (phi 1 and 3), H2, H3 (Holm over H2 and H3), S1 (randomisation, group) and S2 (wild score
bootstrap):
- 9.1 power curve at 0, 1/2, 1, 3/2, 2 x Delta: at the planted cells (0, +-Delta, +-2Delta) from
  the replications (cluster test of record; randomisation and wild tests beside it); at every grid
  point also by the shift method from the beta = 0 replications (estimate - truth + s, standard
  error held fixed, normal test), labelled an approximation.
- 9.2 label probabilities (section 2, `p4_estimators.decide`), at Holm's best case (p) and worst
  case (2p) for H2/H3; equivalence power ('no difference of practical size') at 0.
- 9.3 type S and type M at 1/2 Delta and Delta (shift method; planted Delta beside it).
- 9.4 median 90% and 95% interval widths in units of Delta (stored intervals).
- 9.5 stress: H1 with overdispersion phi = 3 against phi = 1.
- 9.6 family power: Holm over H2 and H3 with both at +Delta, pairing replication r of the two
  plus cells (independent simulations; labelled).
- 9.7 does not apply.

    python -m ailabor.analysis.p4_power9
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy import stats

from ailabor.analysis import p4_estimators as est
from ailabor.analysis.p4_dryrun import DELTA, OUT, REPORT

GRID = (0.0, 0.5, 1.0, 1.5, 2.0)
Z90, Z95 = stats.norm.ppf(0.95), stats.norm.ppf(0.975)
KEY = {"null": "+0Delta", "plus": "+1Delta", "minus": "-1Delta", "plus2": "+2Delta",
       "minus2": "-2Delta"}


def _rate(x) -> dict:
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    n = len(x)
    p = float(x.mean()) if n else float("nan")
    return {"rate": p, "mcse": float(np.sqrt(p * (1 - p) / n)) if n else float("nan"), "n": n}


def _shares(lab) -> dict:
    s = pd.Series(list(lab))
    n = len(s)
    return {k: {"rate": float(v), "mcse": float(np.sqrt(v * (1 - v) / n))}
            for k, v in s.value_counts(normalize=True).items()}


def _frame(tag: str, s1: bool = False) -> pd.DataFrame:
    d = pd.read_parquet(OUT / f"mc_{tag}.parquet")
    if s1:
        d = d.drop(columns=[c for c in ("beta", "se", "p", "lo95", "hi95", "lo90", "hi90")
                            if c in d]).rename(columns=lambda c: c[3:] if c.startswith("s1_")
                                               and c[3:] in ("beta", "se", "p", "lo95", "hi95",
                                                             "lo90", "hi90") else c)
    return d


def curve(frames: dict, D: float, p_mults: tuple, extra_tests: tuple = ()) -> dict:
    out = {"planted": {}, "shift_approx": {}}
    for key, d in frames.items():
        tr = float(d.true.iloc[0])
        row = {"reject_cluster": _rate(d.p < 0.05)}
        for t in extra_tests:
            if t in d:
                row[f"reject_{t}"] = _rate(d[t] < 0.05)
        for pm in p_mults:
            row[f"labels_p_x{pm:g}"] = _shares(
                est.decide(a, b, min(1.0, p * pm), D)
                for a, b, p in zip(d.lo90, d.hi90, d.p, strict=True))
        if tr != 0:
            det = (d.p < 0.05).to_numpy()
            e = d.beta.to_numpy(float)[det]
            row["type_s"] = _rate(np.sign(e) != np.sign(tr)) if len(e) else None
            row["type_m_median"] = float(np.median(e / tr)) if len(e) else None
        out["planted"][key] = row
    d0 = frames["+0Delta"]
    e0, se0 = d0.beta.to_numpy(float), d0.se.to_numpy(float)
    for m in GRID:
        for sg in ((1,) if m == 0 else (1, -1)):
            s = sg * m * D
            e = e0 + s
            p = 2 * stats.norm.sf(np.abs(e / se0))
            row = {"reject_05": _rate(p < 0.05)}
            for pm in p_mults:
                row[f"reject_x{pm:g}"] = _rate(p * pm < 0.05)
                row[f"labels_p_x{pm:g}"] = _shares(
                    est.decide(a - Z90 * q, a + Z90 * q, min(1.0, pp * pm), D)
                    for a, q, pp in zip(e, se0, p, strict=True))
            if m in (0.5, 1.0):
                det = p < 0.05
                row["type_s"] = _rate(np.sign(e[det]) != np.sign(s)) if det.any() else None
                row["type_m_median"] = float(np.median(e[det] / s)) if det.any() else None
            out["shift_approx"][f"{sg * m:+g}Delta"] = row
    out["width_delta"] = {"median_w90": float(np.median(d0.hi90 - d0.lo90) / D),
                          "median_w95": float(np.median(d0.hi95 - d0.lo95) / D)}
    return out


def main() -> None:
    res = {}
    for phi, seed in ((1, 4101), (3, 4103)):
        fr = {KEY[s]: _frame(f"h1_{s}_s{seed}_phi{phi}") for s in KEY}
        res[f"H1_phi{phi}"] = curve(fr, DELTA["h1"], (1,), ("p_ri",))
    for part, seed in (("h2", 4201), ("h3", 4301)):
        fr = {KEY[s]: _frame(f"{part}_{s}_s{seed}") for s in KEY}
        res[part.upper()] = curve(fr, DELTA[part], (1, 2), ("p_ri",))
    fr = {KEY[s]: _frame(f"s1_{s}_s4601", s1=True) for s in KEY}
    res["S1"] = curve(fr, DELTA["s1"], (1,), ("s1_p_ri",))
    fr = {KEY[s]: _frame(f"s2_{s}_s4701") for s in KEY}
    res["S2"] = curve(fr, DELTA["s2"], (1,), ("p_wild",))
    res["stress_power_at_plus_Delta"] = {
        k: res[k]["planted"]["+1Delta"]["reject_cluster"] for k in ("H1_phi1", "H1_phi3")}
    a, b = _frame("h2_plus_s4201"), _frame("h3_plus_s4301")
    n = min(len(a), len(b))
    P = np.column_stack([a.p.to_numpy()[:n], b.p.to_numpy()[:n]])
    det = np.vstack([est.holm(p) for p in P]) < 0.05
    res["family"] = {"H2_H3_holm_both_at_Delta": {"at_least_one": _rate(det.any(1)),
                                                  "both": _rate(det.all(1)), "n": n,
                                                  "note": "independent simulations paired by "
                                                          "replication index"}}
    res["note"] = __doc__.split("\n\n")[0]
    REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / "power9.json").write_text(json.dumps(res, indent=1, default=float))
    print("wrote", REPORT / "power9.json")


if __name__ == "__main__":
    main()
