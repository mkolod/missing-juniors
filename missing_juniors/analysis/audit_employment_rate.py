"""Post-freeze audit (2026-11-11) of the 22-25 employment rate stored as
magnitudes.employment_rate_22_25 in findings.yaml (prereg section 11: "the employment rate of
22-25s overall (ACS) is shown beside H2").

The frozen code (p4_analysis.build_acs) builds the rate from `allp`, but only after the line
`d = d[d.occ2010.notna()]`, so its denominator is restricted to people with a mapped occupation
code, i.e. people who worked in the past five years (OCCP is blank otherwise). This script
reproduces the frozen number and computes the rate the preregistration describes, with no other
change: civilians and armed forces aged 22-25 not in group quarters, current employment status
(ESR 1, 2, 4, 5), person weights PWGTP. Variants are reported for transparency.

Reads data/interim/p4/acs/persons_<year>.parquet (the frozen run's extracts) through
ailabor.analysis.p4_load, so the occupation mapping and group-quarters rule are the frozen ones.
Run from the main checkout so the data paths resolve:
  cd ~/ai-labor-program && PYTHONPATH=src python <worktree>/papers/p4_missing_juniors/analysis/audit_employment_rate.py OUT.json
Reads only AGEP, ESR, PWGTP, OCCP and the relationship code; writes one JSON file.
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pyarrow.parquet as pq
import yaml

from ailabor.analysis import p4_load as L

YEARS = [2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2021, 2022, 2023, 2024]


def main(out: str) -> None:
    c = yaml.safe_load(open(L.io.ROOT / "config" / "p4_prereg.yaml"))
    a = c["acs"]
    lo, hi = c["bands"]["acs"]["junior"]
    res = {}
    for y in YEARS:
        p = L.acs_extract(c, y)
        names = pq.read_schema(p).names
        rel = "RELP" if y < 2019 else "RELSHIPP"
        cols = [k for k in ("AGEP", "ESR", "PWGTP", "OCCP", rel) if k in names]
        d = L.numeric_outcomes(pq.read_table(p, columns=cols).to_pandas())
        d = d[d.AGEP.between(lo, hi)]
        gqv = a["group_quarters"]["relp_before_2019" if y < 2019 else "relshipp_from_2019"]
        gq = d[rel].isin(gqv)
        occ = L.map_occ2010(d.OCCP, y).notna()
        emp = d.ESR.isin(a["employed_esr"])
        civ_emp = d.ESR.isin([1, 2])
        armed = d.ESR.isin([4, 5])
        w = d.PWGTP.astype(float)

        def rate(num, den):
            return float((w[num & den]).sum() / w[den].sum())
        nongq = ~gq
        res[str(y)] = {
            "frozen_reproduced": rate(emp, nongq & occ),
            "corrected_all_nongq": rate(emp, nongq),
            "civilian_nongq": rate(civ_emp, nongq & ~armed),
            "incl_group_quarters": rate(emp, d.AGEP.notna()),
            "share_nongq_with_occ_code": float(w[nongq & occ].sum() / w[nongq].sum()),
            "n_persons_nongq": int(nongq.sum()),
        }
        print(y, {k: round(v, 4) for k, v in res[str(y)].items()})
    json.dump(res, open(out, "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
