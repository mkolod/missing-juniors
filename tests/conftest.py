"""Shared test hooks.

`needs_r` marker: an R cross-check runs only where R and the renv-restored R packages it uses are
present, and is skipped, with the reason, everywhere else (CI, or a clean checkout before
`renv::restore()`). Usage: `pytestmark = pytest.mark.needs_r("fixest", "arrow")`, or
`needs_r(rpy2=True)` for tests that call R through rpy2. Restore the R library once, from the
repository root: `Rscript -e 'renv::restore()'` (renv.lock pins every package; the paper READMEs say
which tests need it). The check reads the project library on disk and never starts R, so it can't
trigger renv's bootstrap download.
"""
from __future__ import annotations

import functools
import importlib.util
import os
import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
RESTORE = "run `Rscript -e 'renv::restore()'` from the repository root"


def pytest_configure(config):
    config.addinivalue_line(
        "markers", "needs_r(*packages, rpy2=False): R cross-check; skipped with the reason when R, "
        "rpy2 (if asked) or the renv-restored packages are absent")


@functools.cache
def _libraries() -> tuple[Path, ...]:
    """Platform directories of the project's renv library (renv/library/<os>/R-<x.y>/<platform>)."""
    return tuple(sorted(p for p in (ROOT / "renv" / "library").glob("*/R-*/*") if p.is_dir()))


@functools.cache
def why_not_r(packages: tuple[str, ...], rpy2: bool = False) -> str | None:
    """The reason an R cross-check can't run here, or None when it can."""
    if os.environ.get("CI") == "true":
        return "R cross-check: not run on CI (needs the build machine's R and renv library)"
    if shutil.which("Rscript") is None:
        return "R cross-check: Rscript not on PATH"
    if rpy2 and importlib.util.find_spec("rpy2") is None:
        return "R cross-check: the Python package rpy2 is not installed"
    libs = _libraries()
    if not libs:
        return f"R cross-check: the renv library is not restored (renv/library is empty); {RESTORE}"
    missing = [p for p in ("renv", *packages) if not any((lib / p / "DESCRIPTION").exists() for lib in libs)]
    if missing:
        return f"R cross-check: R packages not in the renv library: {', '.join(missing)}; {RESTORE}"
    return None


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_setup(item):
    for m in item.iter_markers("needs_r"):
        why = why_not_r(tuple(m.args), bool(m.kwargs.get("rpy2", False)))
        if why:
            pytest.skip(why)
