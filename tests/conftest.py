import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def pytest_addoption(parser):
    parser.addoption("--full", action="store_true", default=False,
                     help="also run the paper-scale checks (about 12 minutes)")

##
def pytest_configure(config):
    config.addinivalue_line("markers", "full: paper-scale test, run only with --full")
    config.addinivalue_line("markers", "needs_gcc: needs a C compiler and glibc")


def pytest_collection_modifyitems(config, items):
    if config.getoption("--full"):
        return
    skip = pytest.mark.skip(reason="paper-scale; run with: pytest --full")
    for item in items:
        if "full" in item.keywords:
            item.add_marker(skip)
