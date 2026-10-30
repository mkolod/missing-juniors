"""Paper 4 QWI cells (preregistration sections 1.4, 3.2, 9): age bands (juniors A03, seniors
A05 + A06), status flags and suppression, the NAICS vintage bridge, and the never-suppressed
balanced panel (robustness 2). Synthetic frames with the public schema's column names."""
import numpy as np
import pandas as pd

from ailabor.build import p4_samples as ps


def _frame():
    rows = []
    for ind in ["5415", "5112", "5132"]:
        for ag, v, f in [("A03", 10.0, 1), ("A04", 20.0, 1), ("A05", 30.0, 1), ("A06", 40.0, 1),
                         ("A07", 5.0, 1), ("A02", 99.0, 1)]:
            rows.append({"geography": "06", "industry": ind, "year": 2019, "quarter": 1,
                         "agegrp": ag, "HirN": v, "sHirN": f})
    return pd.DataFrame(rows)


def test_bands_and_senior_sum():
    c = ps.qwi_cells(_frame())
    j = c[(c.industry == "5415") & (c.band == "junior")].HirN.item()
    s = c[(c.industry == "5415") & (c.band == "senior")].HirN.item()
    assert (j, s) == (10.0, 70.0)
    assert set(c.band) == {"junior", "senior"}
    r = ps.qwi_cells(_frame(), bands=("rung", "placebo55"))
    assert sorted(r[r.industry == "5415"].HirN) == [5.0, 20.0]


def test_flag_suppresses_whole_band():
    d = _frame()
    d.loc[(d.industry == "5415") & (d.agegrp == "A06"), "sHirN"] = 5
    c = ps.qwi_cells(d)
    assert np.isnan(c[(c.industry == "5415") & (c.band == "senior")].HirN.item())
    assert c[(c.industry == "5415") & (c.band == "junior")].HirN.item() == 10.0
    d.loc[(d.industry == "5112") & (d.agegrp == "A03"), "HirN"] = np.nan
    c = ps.qwi_cells(d)
    assert np.isnan(c[(c.industry == "5112") & (c.band == "junior")].HirN.item())


def test_naics_bridge():
    c = ps.qwi_cells(_frame())
    b = ps.naics_bridge(c, {"5112": "5112_5132", "5132": "5112_5132"})
    assert set(b.industry) == {"5415", "5112_5132"}
    assert b[(b.industry == "5112_5132") & (b.band == "junior")].HirN.item() == 20.0
    c.loc[(c.industry == "5132") & (c.band == "junior"), "HirN"] = np.nan
    b = ps.naics_bridge(c, {"5112": "5112_5132", "5132": "5112_5132"})
    assert np.isnan(b[(b.industry == "5112_5132") & (b.band == "junior")].HirN.item())


def test_never_suppressed():
    c = pd.DataFrame({"geography": ["a"] * 3 + ["b"] * 3, "industry": "x", "band": "junior",
                      "HirN": [1.0, np.nan, 2.0, 1.0, 2.0, 3.0]})
    ok = ps.never_suppressed(c, ["geography", "industry", "band"])
    assert ok.tolist() == [False] * 3 + [True] * 3
