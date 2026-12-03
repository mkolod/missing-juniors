"""Paper 4 reproducibility manifest (v6): every main and supplement table and figure, its script,
its input records with full sha256, its status (frozen / corrected / post-freeze) and the command
that regenerates it. Writes manifest_v6.json beside this file and tables/supp_manifest.tex.

Usage (from this directory): python make_manifest.py
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
P4 = HERE.parent

REC = {
    "findings": "analysis/findings.yaml",
    "meta": "analysis/findings_meta.json",
    "audit": "analysis/audit_employment_rate.json",
    "decomp": "analysis/decomposition_v5/decomposition_v5.json",
    "e1": "analysis/exploratory_v6/e1.json",
    "e2acs": "analysis/exploratory_v6/e2_acs.json",
    "e2qwi": "analysis/exploratory_v6/e2_qwi.json",
    "e3acs": "analysis/exploratory_v6/e3_acs.json",
    "e3qwi": "analysis/exploratory_v6/e3_qwi.json",
    "e4inc": "analysis/exploratory_v6/e4_increment.json",
    "e4bal": "analysis/exploratory_v6/e4_balanced.json",
    "c1v8": "analysis/exploratory_v6/c1_dominance.json",
    "draws": "analysis/exploratory_v6/e5_draws.csv",
    "c2v8": "analysis/exploratory_v6/c2_cps.json",
    "c3v8": "analysis/exploratory_v6/c3_timing_record.json",
    "c4v8": "analysis/exploratory_v6/c4_restrictions.csv",
    "v9c1": "analysis/exploratory_v9/c1_majority.json",
    "v9c2": "analysis/exploratory_v9/c2_sims_summary.json",
    "v9c3": "analysis/exploratory_v9/c3_linkage.json",
    "v9c4a": "analysis/exploratory_v9/c4_crosswalk.json",
    "v9c4c": "analysis/exploratory_v9/c4_coverage.json",
    "v9c5": "analysis/exploratory_v9/c5_decomp_inference.json",
    "v9c6": "analysis/exploratory_v9/c6_bands.json",
    "v9c7": "analysis/exploratory_v9/c7_selection_gradient.json",
    "v9c8": "analysis/exploratory_v9/c8_quarterly_es.json",
    "v9c9": "analysis/exploratory_v9/c9_major_clusters.json",
    "v92k1": "analysis/exploratory_v92/k1_major_stable.json",
    "v92k3": "analysis/exploratory_v92/k3_composition.json",
    "v92k3x": "analysis/exploratory_v92/k3_crosswalk_vintages.csv",
    "v92k4": "analysis/exploratory_v92/k4_decomp_weights.json",
    "v92k4d": "analysis/exploratory_v92/k4_draws.csv",
    "v92k5": "analysis/exploratory_v92/k5_quintile_separation.json",
    "v92sims": "analysis/exploratory_v92/v92_sims_summary.json",
    # v9.4 checks (docs/decisions.md 2026-11-18 and 2026-11-20); listed from v9.5 on (v9.4 critique)
    "v94m1": "analysis/exploratory_v94/m1_influence.json",
    "v94m2": "analysis/exploratory_v94/m2_timing_major.json",
    "v94m3": "analysis/exploratory_v94/m3_concordance.json",
    "v94m3t": "analysis/exploratory_v94/m3_census_titles.csv",
    "v94m3r": "analysis/exploratory_v94/m3_reading.csv",
    "v94m4": "analysis/exploratory_v94/m4_weights2019.json",
    "v94m5": "analysis/exploratory_v94/m5_levels_sdr.json",
    "v94m6": "analysis/exploratory_v94/m6_acs_cps.json",
    # v9.5 checks (docs/decisions.md 2026-11-23)
    "v95v1": "analysis/exploratory_v95/v1_inversion_grid.json",
    "v95v2": "analysis/exploratory_v95/v2_influence_sims.json",
    "v95v2r": "analysis/exploratory_v95/v2_influence_sims.csv",
    "v95v3": "analysis/exploratory_v95/v3_std_weights.json",
    # v9.6 check (docs/decisions.md 2026-11-26)
    "v96v1": "analysis/exploratory_v96/v1_drop_audited.json",
    "v97abs": "analysis/exploratory_v97/absorption.json",
}
# raw inputs of post-freeze reruns that read sources the frozen run did not (hash from data/provenance.jsonl)
RAW = {"v94m4": ["p4_oews_2019_ind", "oews_2021_national", "eloundou_gpts"]}
CMD = {
    "frozen": "python -m ailabor.analysis.p4_run (tag prereg-p4-v1 + deviation 1; pinned raw view)",
    "tables": "cd papers/p4_missing_juniors/paper && python make_tables.py",
    "figs": "Rscript papers/p4_missing_juniors/analysis/figures/make_figures.R (after make_inputs.py)",
    "audit": "PYTHONPATH=src python papers/p4_missing_juniors/analysis/audit_employment_rate.py OUT.json",
    "decomp": "PYTHONPATH=src python papers/p4_missing_juniors/analysis/decomposition_v5.py OUTDIR",
    "decompfig": "Rscript papers/p4_missing_juniors/analysis/figures/make_decomposition_figure.R",
    "expl": "PYTHONPATH=src python papers/p4_missing_juniors/analysis/exploratory_v6.py {e1,e2acs,e2qwi,e3acs,e3qwi,e4inc,e4bal,e4acscov}",
    "timing": "Rscript papers/p4_missing_juniors/analysis/figures/make_timing_figure.R",
    "popsci": "python make_tables.py; Rscript papers/p4_missing_juniors/analysis/figures/make_popsci_figures.R",
    "v8checks": "PYTHONPATH=src python papers/p4_missing_juniors/analysis/exploratory_v6.py {c1,c2,c3,c4}",
    "v9checks": "PYTHONPATH=src python papers/p4_missing_juniors/analysis/exploratory_v9.py {c1,c3,c4a,c4c,c5,c6,c7,c8}",
    "v9sims": "PYTHONPATH=src python papers/p4_missing_juniors/analysis/sims_v9.py run CELL; ... summarize",
    "v9timing": "Rscript papers/p4_missing_juniors/analysis/figures/make_timing_v9.R",
    "v92checks": "PYTHONPATH=src python papers/p4_missing_juniors/analysis/exploratory_v92.py {k1,k3,k4} (k5: quintile separation, inline in the decisions log)",
    "v92sims": "PYTHONPATH=src python papers/p4_missing_juniors/analysis/sims_v92.py run CELL [--chunk i --of n] [--reps R]; ... summarize",
    "v94checks": "PYTHONPATH=src python papers/p4_missing_juniors/analysis/exploratory_v94.py {m1,m2,m3,m4,m5,m6}",
    "v95checks": "PYTHONPATH=src python papers/p4_missing_juniors/analysis/exploratory_v95.py {v1,v2,v3}",
    "v96checks": "PYTHONPATH=src python papers/p4_missing_juniors/analysis/exploratory_v96.py",
    "v97arith": "PYTHONPATH=src python papers/p4_missing_juniors/analysis/exploratory_v97.py",
    "v92figs": "Rscript papers/p4_missing_juniors/analysis/figures/make_v92_figures.R (after make_tables.py)",
}
ITEMS = [
    ("Main table: analysis status", "paper.tex", "hand-written", ["findings"], "documentation", "tables"),
    ("Main table: estimands", "paper.tex", "hand-written", ["findings"], "documentation", "tables"),
    ("Main table: frozen estimates (compact; full in the supplement)", "tables/hypotheses.tex; tables/supp_hypotheses_full.tex", "make_tables.py", ["findings", "v9c9", "v92k1"], "frozen + post-freeze row", "tables"),
    ("Main figure: headline under four uncertainty calculations", "../figures/p4_inference.pdf", "make_v92_figures.R", ["findings", "v9c9", "v92k1"], "frozen + post-freeze", "v92figs"),
    ("Main text and supp.: major-group check with 99,999 draws; leave one group out", "tables/macros.tex", "exploratory_v92.py k1", ["v92k1"], "post-freeze, exploratory", "v92checks"),
    ("Main text and supp.: composition of the 2024 widening; crosswalk completeness", "tables/supp_v92_comp.tex; tables/macros.tex", "exploratory_v92.py k3", ["v92k3", "v92k3x"], "post-freeze, exploratory", "v92checks"),
    ("Main table and supp.: split under junior weights and the major-group bootstrap", "tables/supp_v92_decomp.tex; tables/macros.tex", "exploratory_v92.py k4", ["v92k4", "v92k4d"], "post-freeze, exploratory", "v92checks"),
    ("Supp. figure: joint bootstrap draws of the split", "../figures/p4_decomp_joint.pdf", "make_v92_figures.R", ["v92k4d", "draws"], "post-freeze", "v92figs"),
    ("Supp. validation of the major-group procedures; occupation test at -Delta", "tables/supp_v92_sims.tex; tables/supp_v92_occminus.tex", "sims_v92.py", ["v92sims"], "post-freeze, exploratory", "v92sims"),
    ("Main text: quintile separation of exposure", "tables/macros.tex", "inline (decisions log V92 text items)", ["v92k5"], "arithmetic on exposure", "v92checks"),
    ("Main table: decomposition across weights", "tables/macros.tex", "decomposition_v5.py, exploratory_v6.py e1", ["decomp", "e1"], "post-freeze, exploratory", "expl"),
    ("Main table: robustness", "tables/robustness.tex", "make_tables.py", ["findings"], "frozen", "tables"),
    ("Pay-sample selection, window averages (table file; cut from the main text in v9.6)", "tables/main_ftfy.tex", "exploratory_v6.py e2acs", ["e2acs"], "post-freeze, exploratory", "expl"),
    ("Main table: hiring baseline panel", "tables/macros.tex", "make_tables.py; exploratory_v6.py e3qwi, e4inc, e4bal", ["findings", "e3qwi", "e4inc", "e4bal"], "frozen + post-freeze", "expl"),
    ("Supp. table: hiring vs published", "supplement.tex", "hand-written from macros", ["findings"], "frozen", "tables"),
    ("Main table: prior work", "paper.tex", "hand-written from macros", ["findings", "decomp"], "frozen + post-freeze", "tables"),
    ("Main figure: growth by quintile", "../figures/p4_levels_quintiles.pdf", "make_figures.R", ["findings"], "frozen", "figs"),
    ("Main figure: employment timing, all years, occupation and major-group CR1", "../figures/p4_timing_emp.pdf", "make_v92_figures.R", ["v92k3"], "post-freeze", "v92figs"),
    ("Main figure: hiring by quarter, inclusive beside frozen", "../figures/p4_timing_hire.pdf", "make_timing_v9.R", ["v9c8", "findings"], "post-freeze + frozen", "v9timing"),
    ("Main figure: decomposition (occupation and major-group bootstraps)", "../figures/p4_decomposition.pdf", "make_v92_figures.R", ["decomp", "v92k4"], "post-freeze", "v92figs"),
    ("Post-2022 increments (text, hiring panel)", "tables/macros.tex", "exploratory_v6.py e4inc", ["e4inc"], "post-freeze, exploratory", "expl"),
    ("Employment rate 22-25 (text, deviation 2)", "tables/macros.tex", "audit_employment_rate.py", ["audit", "findings"], "corrected", "audit"),
    ("Supp. sample flow, QWI drop reasons, ACS coverage", "tables/supp_qwi_flow.tex; tables/supp_acs_cov.tex", "exploratory_v6.py e2qwi, e4acscov", ["findings", "e2qwi", "e2acs"], "frozen counts + post-freeze classification", "expl"),
    ("Supp. selection rates (FTFY)", "tables/supp_ftfy.tex", "exploratory_v6.py e2acs", ["e2acs"], "post-freeze, exploratory", "expl"),
    ("Supp. decomposition and reconciliation", "tables/supp_decomp_levels*.tex", "decomposition_v5.py, exploratory_v6.py e1", ["decomp", "e1"], "post-freeze", "expl"),
    ("Supp. exposure measures", "tables/measures.tex", "make_tables.py", ["findings"], "frozen", "tables"),
    ("Supp. hiring robustness and event study", "tables/supp_h1_*.tex", "make_tables.py", ["findings"], "frozen", "tables"),
    ("Supp. software group", "tables/supp_s1.tex; ../figures/p4_s1_placebo.pdf", "make_tables.py; make_figures.R", ["findings"], "frozen", "tables"),
    ("Supp. groups, sexes, regions, firms", "tables/supp_s5.tex; tables/supp_s4.tex", "make_tables.py", ["findings"], "frozen", "tables"),
    ("Supp. benchmark-equivalent quantities (archival)", "tables/macros.tex", "make_tables.py", ["findings"], "frozen", "tables"),
    ("Supp. next-stage calculation (archival)", "tables/supp_m1.tex", "make_tables.py", ["findings"], "frozen", "tables"),
    ("Supp. robustness figures", "../figures/p4_estimates.pdf; ../figures/p4_robustness_h2.pdf", "make_figures.R", ["findings"], "frozen", "figs"),
    ("Supp. employment-rate audit table", "supplement.tex", "audit_employment_rate.py", ["audit"], "corrected", "audit"),
    ("Majority contrast and timing contrasts of record (v8 checks)", "tables/macros.tex", "exploratory_v6.py c1, c3", ["c1v8", "draws", "c3v8"], "post-freeze, exploratory", "v8checks"),
    ("Supp. CPS table (incomplete quarter, link weights)", "tables/supp_cps.tex", "exploratory_v6.py c2; exploratory_v9.py c3", ["findings", "c2v8", "v9c3"], "frozen + post-freeze", "v9checks"),
    ("Supp. pay-sample restrictions and gradient", "tables/supp_v9_sel.tex", "exploratory_v6.py c4; exploratory_v9.py c7", ["c4v8", "v9c7"], "post-freeze, exploratory", "v9checks"),
    ("Supp. fresh-seed and stress simulations", "tables/supp_v9_sims.tex", "sims_v9.py", ["v9c2"], "post-freeze, exploratory", "v9sims"),
    ("Supp. decomposition: replicate weights, major groups; majority contrast", "tables/macros.tex", "exploratory_v9.py c1, c5", ["v9c1", "v9c5"], "post-freeze, exploratory", "v9checks"),
    ("Supp. joint age-band contrasts", "tables/supp_v9_bands.tex", "exploratory_v9.py c6", ["v9c6"], "post-freeze, exploratory", "v9checks"),
    ("Supp. CPS link rates", "tables/supp_v9_link.tex", "exploratory_v9.py c3", ["v9c3"], "post-freeze, exploratory", "v9checks"),
    ("Supp. crosswalk and industry coverage", "tables/supp_v9_xwalk.tex; tables/macros.tex", "exploratory_v9.py c4a, c4c", ["v9c4a", "v9c4c"], "post-freeze, exploratory", "v9checks"),
    ("Supp. frozen event studies, employment and pay", "../figures/p4_es_h2_h3.pdf", "make_figures.R", ["findings"], "frozen", "figs"),
    ("Main text and supp.: influence of major groups", "tables/supp_v94_infl.tex; tables/macros.tex", "exploratory_v94.py m1", ["v94m1", "v92k1"], "post-result, exploratory", "v94checks"),
    ("Main text and supp.: timing contrasts under the major-group test of record; sup-t bands", "tables/supp_v94_timing.tex; tables/macros.tex", "exploratory_v94.py m2; exploratory_v6.py c3", ["v94m2", "c3v8"], "post-result, exploratory", "v94checks"),
    ("Supp. concordance audit of the 20 most influential cells", "tables/supp_v94_concord.tex", "exploratory_v94.py m3; reading accepted by the author 2026-11-22", ["v94m3", "v94m3t", "v94m3r", "v92k3x"], "post-result, exploratory", "v94checks"),
    ("Main text and supp.: exposure score with May 2019 OEWS weights", "tables/macros.tex", "exploratory_v94.py m4 (rerun 2026-11-20)", ["v94m4"], "post-result, exploratory", "v94checks"),
    ("Main figure and supp.: survey-sampling intervals of the level indices", "tables/supp_v94_sdr.tex; ../figures/p4_decomposition.pdf", "exploratory_v94.py m5", ["v94m5"], "post-result, exploratory", "v94checks"),
    ("Main text and supp.: ACS and CPS over a common window", "tables/supp_v94_cps.tex; tables/macros.tex", "exploratory_v94.py m6", ["v94m6"], "post-result, exploratory", "v94checks"),
    ("Main text and supp.: wide-grid check of the inverted 22-group interval", "tables/macros.tex", "exploratory_v95.py v1", ["v95v1", "v92k1"], "post-result, exploratory", "v95checks"),
    ("Main text and supp.: observed score concentration in the simulated designs", "tables/supp_v95_infl.tex; tables/macros.tex", "exploratory_v95.py v2", ["v95v2", "v95v2r", "v94m1", "v9c2", "v92sims"], "post-result, exploratory", "v95checks"),
    ("Supp.: range of the composition standardization weights", "tables/macros.tex", "exploratory_v95.py v3", ["v95v3", "v92k3"], "post-result, exploratory", "v95checks"),
    ("Main text and supp.: gradient without the five doubtful audited cells", "tables/macros.tex", "exploratory_v96.py", ["v96v1", "v9c4a"], "post-result, exploratory", "v96checks"),
    ("Main text and supp.: execution vs judgment arithmetic (absorption ratio)", "tables/macros.tex", "exploratory_v97.py", ["v97abs"], "post-result hypothesis, not preregistered", "v97arith"),
    ("Popsci levels index (not used in the v9.6.1 popsci, which shows main Figures 3, 2 and 1)", "../popsci/figures/popsci_levels.pdf", "make_tables.py (popsci_inputs); make_popsci_figures.R", ["decomp"], "post-freeze", "popsci"),
    ("Popsci age contrasts, percent (not used in the v9.6.1 popsci)", "../popsci/figures/popsci_ages.pdf", "make_tables.py (popsci_inputs); make_popsci_figures.R", ["findings"], "frozen (percent = 100(exp(b) - 1))", "popsci"),
    ("Popsci headline numbers", "../popsci/popsci.tex", "hand-written from tables/macros.tex, percent = 100(exp(b) - 1)", ["findings", "decomp", "e4inc", "v94m2", "v94m5", "v94m6"], "frozen + post-freeze", "tables"),
]


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def raw_hashes() -> dict:
    """sha256 of each raw source named in RAW, from data/provenance.jsonl (the latest pull of each)."""
    prov = {}
    for line in (P4.parent.parent / "data" / "provenance.jsonl").read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            prov[r["source"]] = {"file": r["file"], "sha256": r["sha256"]}
    return {k: {src: prov[src] for src in v} for k, v in RAW.items()}


def build_info(manifest: Path) -> None:
    """tables/build_info.tex (untracked, written at every build): the commit the PDFs are built from, whether
    any tracked file of the paper differs from it, the build date and the manifest digest (v9.4 critique)."""
    import datetime
    import subprocess
    root = P4.parent.parent
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no", "--", str(P4)], cwd=root,
                           capture_output=True, text=True).stdout.strip()
    (HERE / "tables" / "build_info.tex").write_text(
        "% Written by make_manifest.py at build time; not tracked.\n"
        f"\\newcommand{{\\BuildCommit}}{{{head}}}\n"
        f"\\newcommand{{\\BuildCommitShort}}{{{head[:8]}}}\n"
        f"\\newcommand{{\\BuildClean}}{{{'clean' if not dirty else 'with uncommitted changes'}}}\n"
        f"\\newcommand{{\\BuildDate}}{{{datetime.date.today().strftime('%-d %B %Y')}}}\n"
        f"\\newcommand{{\\ManifestDigest}}{{{sha(manifest)}}}\n")


def main() -> None:
    hashes = {k: sha(P4 / v) for k, v in REC.items()}
    rawh = raw_hashes()
    items = [{"item": i, "output": o, "script": s, "inputs": {k: {"file": REC[k], "sha256": hashes[k]} for k in ins},
              "status": st, "command": CMD[c],
              **({"raw_inputs": {k: rawh[k] for k in ins if k in rawh}} if any(k in rawh for k in ins) else {})}
             for i, o, s, ins, st, c in ITEMS]
    json.dump({"records": {k: {"file": REC[k], "sha256": hashes[k]} for k in REC}, "items": items,
               "environment": "uv.lock and renv.lock at the repository root; R 4.6; Python 3.12",
               "data_view": "data/raw pinned to the real run (cut-off 2026-11-09T16:17:56Z) by pin_raw_view.py"},
              open(HERE / "manifest_v6.json", "w"), indent=1)
    rows = [f"{i} & {st} & {s.replace('_', chr(92) + '_')} \\\\" for i, o, s, ins, st, c in ITEMS]
    hrows = [f"\\texttt{{{REC[k].replace('_', chr(92) + '_')}}} & \\texttt{{\\scriptsize {hashes[k]}}} \\\\" for k in REC]
    (HERE / "tables" / "supp_manifest.tex").write_text(
        "% Written by make_manifest.py; do not edit.\n" + "\n".join(rows) + "\n")
    (HERE / "tables" / "supp_hashes.tex").write_text(
        "% Written by make_manifest.py; do not edit.\n" + "\n".join(hrows) + "\n")
    build_info(HERE / "manifest_v6.json")
    print(f"wrote manifest_v6.json ({len(items)} items) and tables/build_info.tex")


if __name__ == "__main__":
    main()
