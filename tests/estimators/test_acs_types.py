"""Paper 4 post-freeze deviation of 2026-11-09: ACS outcome columns stored as text (the 2014
extract) are converted to numbers, blank -> missing, matching the years stored as numbers."""
import numpy as np
import pandas as pd
import pyarrow as pa
import pytest

from ailabor.analysis import p4_load as L


def _as_pandas(t: pa.Table) -> pd.DataFrame:
    return t.to_pandas()


def test_text_matches_numeric_year():
    wagp = [0, 52000, 1200, 0]
    wkhp = [None, 40, 12, None]
    num = _as_pandas(pa.table({"WAGP": pa.array(wagp, pa.int64()),
                               "WKHP": pa.array(wkhp, pa.int64()), "AGEP": [30, 40, 50, 60]}))
    txt = _as_pandas(pa.table({"WAGP": pa.array([str(v) for v in wagp], pa.string()),
                               "WKHP": pa.array([" " if v is None else str(v) for v in wkhp],
                                                pa.string()), "AGEP": [30, 40, 50, 60]}))
    a, b = L.numeric_outcomes(num.copy()), L.numeric_outcomes(txt)
    pd.testing.assert_frame_equal(a, b, check_dtype=False)
    assert pd.api.types.is_numeric_dtype(b.WAGP) and pd.api.types.is_numeric_dtype(b.WKHP)
    assert b.WKHP.isna().sum() == 2
    # the arithmetic that blew up on text now gives numbers
    assert np.allclose(b.WAGP * 1.01, np.array(wagp) * 1.01)


def test_numeric_untouched():
    d = pd.DataFrame({"WAGP": [1, 2], "ESR": [1.0, np.nan], "OCCP": ["0010", "0020"]})
    out = L.numeric_outcomes(d.copy())
    pd.testing.assert_frame_equal(out, d)        # non-outcome text (OCCP) is left alone


def test_unexpected_text_raises():
    d = pd.DataFrame({"WAGP": ["100", "N/A"]})
    with pytest.raises(ValueError):
        L.numeric_outcomes(d)
