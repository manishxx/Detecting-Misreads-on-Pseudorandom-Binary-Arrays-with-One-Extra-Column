"""Rebuild data/found_7x9.txt from c/search_7x9.c (needs gcc and glibc; about a minute)."""
import platform
import shutil
import subprocess

import pytest

from conftest import ROOT


@pytest.mark.full
@pytest.mark.skipif(shutil.which("gcc") is None, reason="needs gcc")
@pytest.mark.skipif(platform.system() != "Linux", reason="the arrays depend on glibc's rand()")
def test_search_reproduces_saved_arrays(tmp_path):
    exe = tmp_path / "search_7x9"
    subprocess.run(["gcc", "-O2", "-o", str(exe), str(ROOT / "c" / "search_7x9.c")], check=True)
    out = subprocess.run([str(exe), "7", "40"], capture_output=True, text=True, check=True).stdout
    saved = (ROOT / "data" / "found_7x9.txt").read_text()
    assert out.split() == saved.split()
