"""Regression check for the paper deviation 2 (the 22-25 employment-rate denominator, 2026-11-11).

The audit output must reproduce the frozen rate exactly for every year, the corrected rate must be
lower (a wider denominator), and the frozen rate must feed no estimate: it is used only in the
magnitudes block of findings.yaml.
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

PAPER = Path(__file__).resolve().parents[2] / "missing_juniors" / "analysis"


def test_audit_reproduces_frozen_rate_and_corrects_it() -> None:
    frozen = yaml.safe_load(open(PAPER / "findings.yaml"))["magnitudes"]["employment_rate_22_25"]
    audit = json.loads((PAPER / "audit_employment_rate.json").read_text())
    assert set(frozen) == set(audit)
    for y, v in frozen.items():
        assert abs(audit[y]["frozen_reproduced"] - v) < 1e-12
        assert audit[y]["corrected_all_nongq"] < v
        assert 0.6 < audit[y]["corrected_all_nongq"] < 0.8


def test_employment_rate_enters_no_estimate() -> None:
    src = (PAPER.parents[1] / "src" / "juniors" / "analysis" / "analysis.py").read_text()
    uses = [ln for ln in src.splitlines() if "employment_rate_22_25" in ln]
    assert len(uses) == 1 and "out[" in uses[0]   # written once, in magnitudes(), never read back
