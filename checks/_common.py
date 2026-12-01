"""Shared setup for the check scripts.

Every check is a plain script:  python checks/checkNN_name.py          (quick mode)
                                python checks/checkNN_name.py --full   (paper-scale run)

Quick mode uses smaller sizes or fewer registers so that the whole suite runs in a couple
of minutes; its output is compared with expected/quick/. Full mode reproduces every number
in the paper; its output is compared with expected/full/.
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
if str(ROOT) not in sys.path:  # lets the scripts run without installing the package
    sys.path.insert(0, str(ROOT))


def main(run, doc):
    """Parse --full / --quick and call run(quick=...)."""
    parser = argparse.ArgumentParser(description=(doc or "").strip().splitlines()[0])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--full", action="store_true", help="paper-scale run (reproduces the paper's numbers)")
    mode.add_argument("--quick", action="store_true", help="small, fast run (default)")
    args = parser.parse_args()
    run(quick=not args.full)
