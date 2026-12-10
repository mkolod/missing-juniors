"""The paper pre-freeze guards (load, layout, analysis, run): no outcome column is read
before the tag, real inputs are refused without it, the runner refuses an unfrozen, changed or
unlogged state, and the bridge and cell builders behave as documented. The refusals run in a
throwaway clone with the tags deleted, so the tests still pass after the freeze."""
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from juniors.analysis import analysis as A
from juniors.analysis import load as L
from juniors.analysis import run as R
from juniors.utils import io

SRC = io.ROOT          # the working tree under test (the clones copy the frozen files from it)


def _need_pulls(*sources: str) -> None:
    """Skip, with the reason, when a raw pull these structure tests read is absent (data/raw is gitignored)."""
    missing = []
    for s in sources:
        try:
            L.raw(s)
        except FileNotFoundError:
            missing.append(s)
    if missing:
        pytest.skip(f"raw pulls not present: {', '.join(missing)} (data/raw is gitignored; pull with juniors.ingest.missing_juniors)")


def _need_p3_crosswalks() -> None:
    names = ("census2010_to_occ2010.parquet", "census2018_to_occ2010.parquet")
    missing = [n for n in names if not (L.DERIVED / n).exists()]
    if missing:
        pytest.skip(f"Displaced-worker study occupation crosswalks not present in data/interim/derived: {', '.join(missing)} "
                    "(built by the displaced-worker study's pipeline; gitignored)")


def _clone_without_tags(tmp_path, monkeypatch) -> Path:
    repo = tmp_path / "r"
    subprocess.run(["git", "clone", "-q", str(io.ROOT), str(repo)], check=True)
    tags = subprocess.run(["git", "-C", str(repo), "tag", "--list", "prereg-*"],
                          capture_output=True, text=True, check=True).stdout.split()
    for t in tags:
        subprocess.run(["git", "-C", str(repo), "tag", "-d", t], check=True, capture_output=True)
    for m in (io, R.io, L.io):
        monkeypatch.setattr(m, "ROOT", Path(repo))
    return repo


def _copy_frozen(repo: Path) -> None:
    for p in R.FROZEN_PATHS + ["docs/decisions.md"]:
        dst = repo / p
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes((SRC / p).read_bytes() if (SRC / p).exists() else b"")


def test_real_outcomes_refused_before_freeze(tmp_path, monkeypatch):
    repo = _clone_without_tags(tmp_path, monkeypatch)
    _copy_frozen(repo)
    c = L.cfg()
    for fn in (lambda: L.qwi_frame(c, real=True), lambda: L.j2j_frame(c, real=True),
               lambda: L.acs_persons(c, 2019, real=True), lambda: L.cps_monthly(c, real=True),
               lambda: A.build_inputs(c, "real")):
        with pytest.raises(PermissionError):
            fn()
    with pytest.raises(ValueError):
        A.build_inputs(c, "outcomes")


def test_structure_reads_never_request_value_columns(monkeypatch, tmp_path):
    _need_pulls("qwi", "j2j")
    asked = []

    def fake(path, cols, c):
        asked.append(list(cols))
        n = 4
        d = {k: ["01"] * n for k in ("geography", "industry", "ind_level", "ownercode", "agegrp")}
        d.update({"sex": [0] * n, "year": [2019] * n, "quarter": [1] * n})
        d["ind_level"] = [c["qwi"]["ind_level"]] * n
        d["ownercode"] = [c["qwi"]["ownercode"]] * n
        for k in cols:
            d.setdefault(k, [1] * n)
        return pd.DataFrame(d)[cols]
    monkeypatch.setattr(L, "_read_lehd", fake)
    c = L.cfg()
    c["states"] = ["ak"]
    L.qwi_frame(c, cache=False)
    L.j2j_frame(c)
    for cols in asked:
        assert not set(cols) & set(L.QWI_VALUES + L.J2J_VALUES), cols
        assert any(k.startswith("s") and k[1:] in L.QWI_VALUES + L.J2J_VALUES for k in cols)


def test_acs_structure_drops_outcomes_and_synthetic_redraws(monkeypatch, tmp_path):
    _need_p3_crosswalks()
    p = tmp_path / "persons_2019.parquet"
    n = 50
    rng = np.random.default_rng(0)
    df = pd.DataFrame({k: rng.integers(1, 3, n) for k in L.ACS_COLS if k not in
                       ("SERIALNO", "OCCP", "INDP", "NAICSP", "RELP", "WKW")})
    df["SERIALNO"] = [str(i) for i in range(n)]
    df["OCCP"], df["INDP"], df["NAICSP"] = "1010", "7380", "5415"
    df["AGEP"] = 23
    df["RELSHIPP"] = 20
    df["WAGP"] = 12345
    df.to_parquet(p)
    monkeypatch.setattr(L, "acs_extract", lambda c, y, force=False: p)
    c = L.cfg()
    d = L.acs_persons(c, 2019)
    assert not set(d.columns) & set(L.ACS_OUTCOMES)
    s = L.acs_persons(c, 2019, synthetic=True)
    assert set(L.ACS_OUTCOMES) - {"WKW"} <= set(s.columns)
    assert not (s.WAGP == 12345).any()
    assert (d.occ2010 == 1010).all()


def test_runner_refuses_before_freeze(tmp_path, monkeypatch):
    repo = _clone_without_tags(tmp_path, monkeypatch)
    _copy_frozen(repo)
    with pytest.raises(SystemExit, match="not frozen"):
        R.check_frozen(L.cfg())


def test_frozen_paths_cover_every_module_and_exist():
    mods = {str(p.relative_to(io.ROOT)) for p in (io.ROOT / "src" / "juniors").rglob("*.py")
            if p.name != "__init__.py" and p.parent.name != "utils"
            and p.name not in ("crosswalks.py", "exposure.py", "panels.py")}
    assert mods <= set(R.FROZEN_PATHS)
    for p in R.FROZEN_PATHS:
        assert (io.ROOT / p).exists(), p
    assert L.CONFIG in R.FROZEN_PATHS and R.PREREG in R.FROZEN_PATHS


def test_runner_refuses_on_log_diff_and_config_hash(tmp_path, monkeypatch):
    repo = _clone_without_tags(tmp_path, monkeypatch)
    _copy_frozen(repo)
    doc = R.sha256_bytes((SRC / R.PREREG).read_bytes())
    dm = repo / "docs" / "decisions.md"
    dm.write_text(dm.read_text().replace(doc, "<sha256 removed in this test>"))
    g = ["git", "-C", str(repo), "-c", "user.email=t@t", "-c", "user.name=t"]
    subprocess.run(g + ["add", "-A"], check=True)
    subprocess.run(g + ["commit", "-q", "--allow-empty", "-m", "t"], check=True)
    subprocess.run(g + ["tag", "-a", L.TAG, "-m", "t"], check=True)
    with pytest.raises(SystemExit, match="not logged"):
        R.check_frozen(L.cfg())
    dm.write_text(dm.read_text() + f"\n{doc}\n")
    ok = {**L.cfg(), "pending": {}}           # the pre-tag open items are tested separately
    R.check_frozen(ok)
    f = repo / "src/juniors/analysis/estimators.py"
    f.write_text(f.read_text() + "\n# edit\n")
    with pytest.raises(SystemExit, match="differs"):
        R.check_frozen(ok)
    subprocess.run(["git", "-C", str(repo), "checkout", "--",
                    "src/juniors/analysis/estimators.py"], check=True)
    R.check_frozen(ok)
    c = {**L.cfg(), "pending": {"x": "open"}}
    with pytest.raises(SystemExit, match="open items"):
        R.check_frozen(c)
    cfgp = repo / R.CONFIG
    cfgp.write_text(cfgp.read_text() + "\n# edit\n")
    with pytest.raises(SystemExit, match="differs"):
        R.check_frozen(ok)


def test_input_check_refuses_changed_raw_file(tmp_path, monkeypatch):
    repo = tmp_path / "r"
    (repo / "data" / "raw" / "src1" / "2026-11-05").mkdir(parents=True)
    f = repo / "data" / "raw" / "src1" / "2026-11-05" / "a.csv"
    f.write_text("x\n1\n")
    (repo / "config").mkdir()
    (repo / "config" / "paths.yaml").write_text("raw: data/raw\n")
    prov = repo / "data" / "provenance.jsonl"
    for m in (io, R.io):
        monkeypatch.setattr(m, "ROOT", repo)
    prov.write_text('{"source": "src1", "file": "data/raw/src1/2026-11-05/a.csv", '
                    f'"sha256": "{io.sha256_file(f)}"}}\n')
    c = {"raw_sources": ["src1"], "derived_inputs": {}}
    R.check_inputs(c)
    f.write_text("x\n2\n")
    with pytest.raises(SystemExit, match="differs from its provenance"):
        R.check_inputs(c)
    f.write_text("x\n1\n")
    (repo / "d.parquet").write_bytes(b"abc")
    with pytest.raises(SystemExit, match="pinned sha256"):
        R.check_inputs({"raw_sources": [], "derived_inputs": {"d.parquet": "0" * 64}})
    with pytest.raises(SystemExit, match="pinned sha256"):
        R.check_inputs({"raw_sources": [], "derived_inputs": {"d.parquet": None}})


def test_config_complete():
    c = L.cfg()
    assert all(x.startswith("pending.") for x in A.config_complete(c))   # derived inputs pinned
    assert A.config_complete({**c, "pending": {}}) == []
    c2 = {**c, "pending": {"a": 1}, "derived_inputs": {"x": None}}
    assert set(A.config_complete(c2)) == {"pending.a", "derived_inputs.x"}


def test_naics_bridge_components_and_oews_members():
    _need_pulls("naics")
    u = L.naics_units()
    assert u["22:5132"] == "5132" and u["17:5112"] == "5132"     # software publishers
    assert u["22:5415"] == "5415"
    assert u["17:5173"] == u["22:5171"] == u["22:5178"]          # telecom merge
    m = L.oews_members(pd.Series({"3250A1": "Chemical (3251, 3252, 3253, and 3259 only)",
                                  "541500": "Computer systems design", "327000": "Nonmetallic"}))
    assert m["3250A1"] == ["3251", "3252", "3253", "3259"]
    assert m["541500"] == ["5415"]
    assert m["327000"] and all(x.startswith("327") for x in m["327000"])


def test_panel_cells_band_and_unit_missingness():
    _need_pulls("naics")
    c = L.cfg()
    rows = []
    for ind in ("5171", "5178", "5415"):
        for ag in ("A03", "A05", "A06"):
            for t in (L.qparse("2019Q1"), L.qparse("2023Q1")):
                rows.append({"geography": "06", "industry": ind, "sex": 0, "agegrp": ag,
                             "year": t // 4, "quarter": t % 4 + 1, "HirN": 10.0, "sHirN": 1,
                             "state": "ca"})
    f = pd.DataFrame(rows)
    f.loc[(f.industry == "5178") & (f.agegrp == "A06") & (f.year == 2023), "sHirN"] = 5
    E = pd.Series({"5171_5178": 0.5, "5415": 1.0})
    cl = L.panel_cells(c, f, "HirN", lambda i: L.unit_of(i, "22"), E, c["bands"]["qwi"],
                       "junior", "senior", [L.qparse("2019Q1"), L.qparse("2023Q1")])
    tele = cl[cl.unit == cl.attrs["units"].index("5171_5178")]
    sen = tele[tele.age == 0].set_index("t").y
    assert sen.loc[L.qparse("2019Q1")] == 40.0               # 2 industries x 2 age groups
    assert np.isnan(sen.loc[L.qparse("2023Q1")])             # one component flagged
    jun = tele[tele.age == 1].set_index("t").y
    assert jun.loc[L.qparse("2023Q1")] == 20.0
    sw = cl[cl.unit == cl.attrs["units"].index("5415")]
    assert (sw.x == sw.E * sw.post * sw.age).all()


def test_synthetic_counts_keep_flag_pattern():
    d = pd.DataFrame({"state": ["a"] * 4, "industry": ["1"] * 4, "HirN": [np.nan] * 4,
                      "sHirN": [1, 5, -1, 1]})
    s = L.synthetic_counts(d, ["HirN"])
    assert s.HirN.notna().all() and (s.sHirN == d.sHirN).all()
