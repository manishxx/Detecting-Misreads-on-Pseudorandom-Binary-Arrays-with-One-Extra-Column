#!/usr/bin/env python3
"""Run every check and compare its output with the saved, expected output.

    python run_all.py                 # quick mode: all checks in a few minutes
    python run_all.py --full          # paper-scale: reproduces every number in the paper
    python run_all.py --full -j 4     # same, 4 checks at a time
    python run_all.py --only 2 7 15   # just checks 02, 07 and 15
    python run_all.py --list          # what each check proves

Each check's output is saved to results/<mode>/<check>.txt and compared line by line with
expected/<mode>/<check>.txt. The script exits with status 0 only if every check ran
without error and matched.
"""
import argparse
import difflib
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CHECKS = ROOT / "checks"


def all_checks():
    return sorted(p for p in CHECKS.glob("check[0-9][0-9]_*.py"))


def summary(path):
    """First line of the check's docstring, without the 'Check NN:' prefix."""
    for line in path.read_text().splitlines():
        line = line.strip().strip('"')
        if line:
            return line.split(":", 1)[-1].strip()
    return ""


def normalise(text):
    return [l.rstrip() for l in text.strip().splitlines()]


def run_one(path, mode, out_dir):
    t0 = time.time()
    env = dict(os.environ, PYTHONHASHSEED="0", PYTHONUNBUFFERED="1")
    proc = subprocess.run([sys.executable, str(path), f"--{mode}"], capture_output=True, text=True, env=env, cwd=ROOT)
    secs = time.time() - t0
    (out_dir / f"{path.stem}.txt").write_text(proc.stdout)
    expected_file = ROOT / "expected" / mode / f"{path.stem}.txt"
    if proc.returncode != 0:
        return path.stem, "ERROR", secs, proc.stderr.strip().splitlines()[-15:]
    if not expected_file.exists():
        return path.stem, "NO EXPECTED FILE", secs, []
    got, want = normalise(proc.stdout), normalise(expected_file.read_text())
    if got == want:
        return path.stem, "PASS", secs, []
    diff = list(difflib.unified_diff(want, got, "expected", "got", lineterm="", n=1))
    return path.stem, "MISMATCH", secs, diff[:30]


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("--full", action="store_true", help="paper-scale run (default: quick)")
    ap.add_argument("--only", nargs="+", type=int, metavar="N", help="run only these check numbers")
    ap.add_argument("-j", "--jobs", type=int, default=1, help="checks to run at the same time (default 1)")
    ap.add_argument("--list", action="store_true", help="list the checks and exit")
    args = ap.parse_args()

    checks = all_checks()
    if args.list:
        for p in checks:
            print(f"{p.stem:42s} {summary(p)}")
        return 0
    if args.only:
        checks = [p for p in checks if int(p.stem[5:7]) in args.only]
        if not checks:
            ap.error("no check matches --only")

    mode = "full" if args.full else "quick"
    out_dir = ROOT / "results" / mode
    out_dir.mkdir(parents=True, exist_ok=True)
    print(f"Running {len(checks)} check(s) in {mode} mode"
          + (" (this reproduces the paper; about 10 minutes on one core)" if args.full else "")
          + f". Outputs go to {out_dir.relative_to(ROOT)}/\n", flush=True)

    t0 = time.time()
    results = []
    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        futures = [pool.submit(run_one, p, mode, out_dir) for p in checks]
        for fut in futures:
            name, status, secs, detail = fut.result()
            results.append((name, status))
            mark = "ok " if status == "PASS" else "!! "
            print(f"{mark}{name:42s} {status:17s} {secs:7.1f} s", flush=True)
            for line in detail:
                print("     " + line)

    failed = [n for n, s in results if s != "PASS"]
    print(f"\n{len(results) - len(failed)}/{len(results)} checks passed in {time.time() - t0:.0f} s.")
    if failed:
        print("Failed:", ", ".join(failed))
        return 1
    print("Every output matches the expected results" + (" in the paper." if args.full else " (quick mode)."))
    return 0


if __name__ == "__main__":
    sys.exit(main())
