"""Paper 4 raw inputs, pulled once at the layout check (preregistration/p4_missing_juniors.md
sections 0.1 step 2 and 3.1). Every file goes to data/raw/<source>/<date>/ with a provenance record
(sha256) in data/provenance.jsonl; config/sources.yaml has one entry per source.

Sources (URLs built from the pinned release in config/sources.yaml):
  p4_qwi          LEHD QWI R2026Q3, state files sa_f_gs_n4_op_u (sex x age, all firms, state,
                  NAICS 4-digit, all ownership), the 50 states and DC; version and md5 files;
                  the national file qwi_us_sa_f_gn_ns_op_u (sector consistency check).
  p4_qwi_firm     LEHD QWI R2026Q3, state files sa_fa_gs_n4_op_u and sa_fs_gs_n4_op_u (firm age,
                  firm size; S4).
  p4_j2j          LEHD J2J R2026Q3, state files j2j_<st>_sa_f_gs_ns_oslp_u (S2).
  p4_lehd_schema  LEHD public-use schema V4.14.0 label files (age groups, flags, industry,
                  firm age and size, ownership, variables).
  p4_acs_pums     ACS 1-year PUMS person files (US), 2010-2019, 2021-2024 (2021-2022 for robustness 7; 2025 not released
                  at the pull), and each year's data dictionary.
  p4_oews_2019_ind  BLS OEWS May 2019 national industry-specific estimates, NAICS 4-digit
                  (oesm19in4.zip), from the Internet Archive's copy because bls.gov refuses
                  scripted downloads (HTTP 403); to be verified once by browser.
  p4_fred         FRED FEDFUNDS (effective federal funds rate, monthly), section 6.5.
  p4_naics        Census NAICS 2017<->2022 concordances (the bridge of section 3.2).

Run: python -m ailabor.ingest.p4 <source> [...]
No source needs a key or an account.
"""
from __future__ import annotations

import argparse
import time

import requests

from ailabor.utils import io

STATES = ["ak", "al", "ar", "az", "ca", "co", "ct", "dc", "de", "fl", "ga", "hi", "ia", "id",
          "il", "in", "ks", "ky", "la", "ma", "md", "me", "mi", "mn", "mo", "ms", "mt", "nc",
          "nd", "ne", "nh", "nj", "nm", "nv", "ny", "oh", "ok", "or", "pa", "ri", "sc", "sd",
          "tn", "tx", "ut", "va", "vt", "wa", "wi", "wv", "wy"]   # 50 states + DC (PR not used)
ACS_YEARS = [2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2021, 2022, 2023, 2024]
ACS_BASE = "https://www2.census.gov/programs-surveys/acs"
DICT_1YR = {2010: "tech_docs/pums/data_dict/PUMSDataDict10.pdf",
            2011: "tech_docs/pums/data_dict/PUMSDataDict11.pdf",
            2012: "tech_docs/pums/data_dict/PUMSDataDict12.pdf",
            2013: "tech_docs/pums/data_dict/PUMSDataDict13.txt",
            2014: "tech_docs/pums/data_dict/PUMSDataDict14.txt",
            2015: "tech_docs/pums/data_dict/PUMSDataDict15.txt",
            2016: "tech_docs/pums/data_dict/PUMSDataDict16.txt"}
SCHEMA_FILES = ["label_agegrp.csv", "label_flags.csv", "label_industry.csv", "label_firmage.csv",
                "label_firmsize.csv", "label_ownercode.csv", "label_geo_level.csv",
                "variables_qwi.csv", "variables_j2j.csv", "label_sex.csv", "lags_qwi.csv",
                "label_stusps.csv", "variables_avail.csv"]


def _urls(source: str) -> dict[str, str]:
    s = io.sources()[source]
    if source == "p4_qwi":
        base = s["base"]
        out = {}
        for st in STATES:
            out[f"qwi_{st}_sa_f_gs_n4_op_u.csv.gz"] = f"{base}/{st}/qwi_{st}_sa_f_gs_n4_op_u.csv.gz"
            out[f"version_qwi_{st}.txt"] = f"{base}/{st}/version_qwi.txt"
            out[f"qwi_{st}.md5sum"] = f"{base}/{st}/qwi_{st}.md5sum"
        out["qwi_us_sa_f_gn_ns_op_u.csv.gz"] = f"{base}/us/qwi_us_sa_f_gn_ns_op_u.csv.gz"
        out["version_qwi_us.txt"] = f"{base}/us/version_qwi.txt"
        return out
    if source == "p4_qwi_firm":
        base = s["base"]
        return {f"qwi_{st}_sa_{f}_gs_n4_op_u.csv.gz": f"{base}/{st}/qwi_{st}_sa_{f}_gs_n4_op_u.csv.gz"
                for st in STATES for f in ("fa", "fs")}
    if source == "p4_j2j":
        base = s["base"]
        out = {}
        for st in STATES:
            out[f"j2j_{st}_sa_f_gs_ns_oslp_u.csv.gz"] = f"{base}/{st}/j2j/j2j_{st}_sa_f_gs_ns_oslp_u.csv.gz"
            out[f"version_j2j_{st}.txt"] = f"{base}/{st}/j2j/version_j2j.txt"
        return out
    if source == "p4_lehd_schema":
        return {f: f"{s['base']}/{f}" for f in SCHEMA_FILES}
    if source == "p4_acs_pums":
        out = {}
        for y in ACS_YEARS:
            out[f"csv_pus_{y}.zip"] = f"{ACS_BASE}/data/pums/{y}/1-Year/csv_pus.zip"
            d = DICT_1YR.get(y, f"tech_docs/pums/data_dict/PUMS_Data_Dictionary_{y}.csv")
            out[f"dict_{y}.{d.rsplit('.', 1)[1]}"] = f"{ACS_BASE}/{d}"
        return out
    return dict(s["urls"])


def pull(source: str, shard: tuple[int, int] = (0, 1)) -> list:
    """Fetch every file of a source; `shard` (i, n) takes every n-th file from the i-th, so n
    processes can share one slow server (LEHD serves about 1 MB/s per connection)."""
    files = []
    http = io.http_session()
    items = list(_urls(source).items())[shard[0]::shard[1]]
    for fname, url in items:
        for attempt in range(4):
            try:
                files.append(io.fetch(source, url, fname, session=http))
                break
            except requests.RequestException as e:
                if attempt == 3:
                    raise
                print(f"{source}: retry {fname} after {e!r}", flush=True)
                time.sleep(10 * (attempt + 1))
        print(f"{source}: {fname}", flush=True)
    return files


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("sources", nargs="+")
    ap.add_argument("--shard", default="0/1", help="i/n: this process takes files i, i+n, ...")
    args = ap.parse_args()
    i, n = map(int, args.shard.split("/"))
    for s in args.sources:
        files = pull(s, (i, n))
        print(f"{s}: {len(files)} file(s) in {files[-1].parent}", flush=True)


if __name__ == "__main__":
    main()
