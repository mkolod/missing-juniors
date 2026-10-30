"""Paper 4 ACS samples (preregistration sections 1.4, 3.2, 4): ESR employment, armed-forces
occupations, group quarters by vintage, WKW before 2019 against WKWN from 2019, full-time
full-year wage and salary workers, enrolment, ADJINC and CPI, OCC2010 mapping with split shares,
and cell counts. Synthetic frames with the PUMS column names."""
import numpy as np
import pandas as pd
import pytest

from ailabor.build import p4_samples as ps


def _people(year):
    n = 8
    d = pd.DataFrame({
        "AGEP": [22, 25, 26, 35, 54, 55, 23, 40], "ESR": [1, 2, 1, 4, 1, 1, 3, 1],
        "OCCP": [1010, 1021, 1010, 9800, 1022, 1010, 1010, 1010],
        "WKHP": [40, 40, 40, 40, 30, 40, 40, 40], "WAGP": [50_000, 40_000, 1, 1, 1, 1, 1, 0],
        "ADJINC": [1_010_000] * n, "SCH": [1, 2, 1, 1, 1, 1, 1, 1], "COW": [1, 1, 1, 1, 1, 1, 1, 6],
        "PWGTP": [100.0] * n})
    if year < 2019:
        d["RELP"] = [0, 0, 0, 0, 0, 0, 0, 16]
        d["WKW"] = [1, 1, 1, 1, 1, 1, 1, 2]
    else:
        d["RELSHIPP"] = [20, 20, 20, 20, 20, 20, 20, 37]
        d["WKWN"] = [52, 50, 52, 52, 52, 52, 52, 40]
    return d


@pytest.mark.parametrize("year", [2018, 2023])
def test_h2_sample(year):
    s = ps.acs_h2_sample(_people(year), year)
    # dropped: ESR 3 (unemployed), age 55, armed-forces occupation 9800, group quarters
    assert s.AGEP.tolist() == [22, 25, 26, 54]
    assert s.band.tolist() == ["junior", "junior", "rung", "senior"]


@pytest.mark.parametrize("year", [2018, 2023])
def test_h3_sample_and_wages(year):
    s = ps.acs_h3_sample(_people(year), year, cpi_year=250.0, cpi_2021=270.0)
    # 25-year-old enrolled (SCH 2) dropped; 54-year-old part-time (WKHP 30) dropped
    assert s.AGEP.tolist() == [22, 26]
    assert s.wage21.iloc[0] == pytest.approx(50_000 * 1.01 * 270 / 250)
    assert s.lnw.iloc[0] == pytest.approx(np.log(50_000 * 1.01 * 270 / 250))


def test_weeks_variable_by_vintage():
    d = pd.DataFrame({"WKW": [1, 2], "WKWN": [49, 50]})
    assert ps.acs_full_year(d, 2018).tolist() == [True, False]
    assert ps.acs_full_year(d, 2019).tolist() == [False, True]


def test_occ2010_mapping_splits_weights():
    p = pd.DataFrame({"OCCP": [1010, 1021, 9999], "PWGTP": [100.0, 50.0, 10.0]})
    x = pd.DataFrame({"OCCP": [1010, 1021, 1021], "occ2010": [1010, 1020, 1030],
                      "share": [1.0, 0.75, 0.25]})
    m = ps.map_occ2010(p, x)
    assert m.attrs["unmapped"] == 1
    assert m.groupby("occ2010").PWGTP.sum().to_dict() == {1010: 100.0, 1020: 37.5, 1030: 12.5}


def test_cell_counts():
    p = pd.DataFrame({"occ2010": [1, 1, 2], "band": ["junior"] * 3, "year": 2019,
                      "PWGTP": [10.0, 20.0, 5.0]})
    c = ps.cell_counts(p)
    assert c.N.tolist() == [30.0, 5.0] and c.n.tolist() == [2, 1]


def test_potential_experience():
    assert ps.potential_experience(pd.Series([24]), pd.Series([16])).item() == 2
