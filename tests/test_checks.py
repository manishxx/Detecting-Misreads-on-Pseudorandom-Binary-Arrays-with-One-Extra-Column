"""Run every check script and compare its output with expected/<mode>/<check>.txt.

    pytest                 # quick mode, about a minute
    pytest --full          # also the paper-scale run (about 12 minutes)
"""
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CHECKS = sorted((ROOT / "checks").glob("check[0-9][0-9]_*.py"))


def run_check(path, mode):
    env = dict(os.environ, PYTHONHASHSEED="0")
    proc = subprocess.run([sys.executable, str(path), f"--{mode}"], capture_output=True, text=True, env=env, cwd=ROOT)
    assert proc.returncode == 0, proc.stderr
    return [l.rstrip() for l in proc.stdout.strip().splitlines()]


def expected(path, mode):
    return [l.rstrip() for l in (ROOT / "expected" / mode / f"{path.stem}.txt").read_text().strip().splitlines()]


@pytest.mark.parametrize("path", CHECKS, ids=[p.stem for p in CHECKS])
def test_quick(path):
    assert run_check(path, "quick") == expected(path, "quick")


@pytest.mark.full
@pytest.mark.parametrize("path", CHECKS, ids=[p.stem for p in CHECKS])
def test_full(path):
    assert run_check(path, "full") == expected(path, "full")
