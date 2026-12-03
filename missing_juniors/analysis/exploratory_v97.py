"""Paper 4 v9.7: the units arithmetic of the execution-vs-judgment discussion (docs/decisions.md 2026-12-02,
logged before computing). Post-results, not preregistered; no frozen number changes; frozen code called unchanged.

  python -m ailabor.utils.pin_raw_view --run-meta papers/p4_missing_juniors/analysis/findings_meta.json \\
      --allow stlfed_rps_genai/2026-12-01 --dest <worktree>/data/raw
  cd <worktree> && PYTHONPATH=src taskset -c 0 python papers/p4_missing_juniors/analysis/exploratory_v97.py

(data/raw is the frozen run's pinned view, as for the other post-results scripts, with the RPS pull, made after the
cut-off, let through by name; the RPS file is read through the repo's data paths, io.paths()["raw"], and checked
against its sha256 in data/provenance.jsonl. The 2 December run used ~/ai-labor-wt-p4v2, whose view holds the same
folders without the RPS one, and read the RPS file from ~/ai-labor-program/data/raw by absolute path.)

a = s x j / h: s = SOC 15 junior shortfall (M1 counterfactual of the frozen code at the frozen H2 beta) as a share of SOC 15
employment at ages 22-25; j = ages 22-25 as a share of SOC 15 employment at 22-64; h = RPS hours saved over all
computer and mathematical workers (GenAI Adoption Tracker, GenAI_TimeSavings_Occ).
Output: exploratory_v97/absorption.json next to this file.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ[_k] = "1"

import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exploratory_v6 as X6  # noqa: E402

from ailabor.analysis import p4_estimators as est  # noqa: E402
from ailabor.utils import io  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "exploratory_v97"
RPS = io.paths()["raw"] / "stlfed_rps_genai" / "2026-12-01" / "genai_tracker_All_Results.xlsx"
RPS_SHA = "25d98339c8cecfc8612e36e8e469629324246505673651f814746bde82590877"
CANARIES = {"canaries_13_firm_adjusted_jul2025": 0.13, "canaries_19_descriptive_jun2026": 0.19}


def rps_cm(sheet: str) -> dict:
    d = pd.read_excel(RPS, sheet_name=sheet, header=None)
    col = [k for k in range(d.shape[1]) if "omputer" in str(d.iloc[0, k])][0]
    rows = d.iloc[3:, [0, col, col + 1]].dropna()
    return {str(r[0]): (float(r[1]), float(r[2])) for r in rows.itertuples(index=False)}


def main() -> None:
    import hashlib
    assert hashlib.sha256(RPS.read_bytes()).hexdigest() == RPS_SHA, "RPS file changed"
    beta = yaml.safe_load(open(HERE / "findings.yaml"))["h2"]["record"]["beta"]
    c, ex, p = X6.setup([2019, 2023, 2024], ftfy=True)
    e = ex.e.to_numpy()
    in15 = (ex.major.astype(str).to_numpy() == "15")
    b = c["bands"]["acs"]
    jun = p.AGEP.between(*b["junior"])
    occ15 = in15[p.occ.to_numpy()]
    res = {"beta_record": beta, "n_occ_soc15": int(in15.sum()),
           "n_occ_soc15_above_mean": int((in15 & (e > 0)).sum())}
    for y in (2019, 2023, 2024):
        py = p[(p.year == y) & occ15]
        jy = py.AGEP.between(*b["junior"])
        res[f"j_head_{y}"] = float(py.PWGTP[jy].sum() / py.PWGTP.sum())
        hw = py.PWGTP * py.WKHP.fillna(0)
        res[f"j_hours_{y}"] = float(hw[jy].sum() / hw.sum())
        res[f"N_junior_{y}"] = float(py.PWGTP[jy].sum())
        res[f"N_2264_{y}"] = float(py.PWGTP.sum())
        if y >= 2023:
            NJ = p[(p.year == y) & jun].groupby("occ").PWGTP.sum().reindex(range(len(e))).fillna(0).to_numpy()
            m = est.pipeline_m1(beta, e, NJ, NJ, NJ)  # pi irrelevant here; dJ only
            dJ15 = float(m["dJ"][in15].sum())
            res[f"shortfall_{y}"] = dJ15
            res[f"s_{y}"] = -dJ15 / float(NJ[in15].sum())
    ts = rps_cm("GenAI_TimeSavings_Occ")
    ad = rps_cm("GenAI_Occ")
    h, h_se = ts["08/26"][0] / 100, ts["08/26"][1] / 100
    h_early = ts["11/24"][0] / 100
    res.update({"h_aug2026": h, "h_aug2026_se": h_se, "h_nov2024": h_early, "use_aug2026": ad["08/26"][0] / 100,
                "per_user_saving_aug2026": h / (ad["08/26"][0] / 100)})
    j = res["j_head_2019"]
    a = {"primary_s2023_jhead2019_h2608": res["s_2023"] * j / h,
         "s2024": res["s_2024"] * j / h,
         "j_hours_2019": res["s_2023"] * res["j_hours_2019"] / h,
         "j_head_2023": res["s_2023"] * res["j_head_2023"] / h,
         "h_nov2024": res["s_2023"] * j / h_early,
         "h_plus_2se": res["s_2023"] * j / (h + 2 * h_se),
         "h_minus_2se": res["s_2023"] * j / (h - 2 * h_se)}
    for k, s in CANARIES.items():
        a[k] = s * j / h
    # the frozen 95% interval of beta carried through s (the interval ends of the record)
    rec = yaml.safe_load(open(HERE / "findings.yaml"))["h2"]["record"]
    for end in ("lo95", "hi95"):
        if end in rec:
            NJ = p[(p.year == 2023) & jun].groupby("occ").PWGTP.sum().reindex(range(len(e))).fillna(0).to_numpy()
            dJ = est.pipeline_m1(rec[end], e, NJ, NJ, NJ)["dJ"]
            a[f"beta_{end}"] = -float(dJ[in15].sum()) / float(NJ[in15].sum()) * j / h
    # the 22-major-group test of record (exploratory_v92/k1_major_stable.json, record_B99999), interval ends
    mg = json.load(open(HERE / "exploratory_v92" / "k1_major_stable.json"))["record_B99999"]
    NJ = p[(p.year == 2023) & jun].groupby("occ").PWGTP.sum().reindex(range(len(e))).fillna(0).to_numpy()
    for end in ("lo95", "hi95"):
        dJ = est.pipeline_m1(mg[end], e, NJ, NJ, NJ)["dJ"]
        a[f"beta_major_{end}"] = -float(dJ[in15].sum()) / float(NJ[in15].sum()) * j / h
    res["a"] = a
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump(res, open(OUT / "absorption.json", "w"), indent=1, default=float)
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
