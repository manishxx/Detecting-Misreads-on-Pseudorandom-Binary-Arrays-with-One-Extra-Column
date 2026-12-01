"""Check 08: zero columns for wider windows, and a column-rotation torus that passes.

Paper claims checked
  * Zero-columns lemma for c >= 3: the floor has (2^(n-r) - 1)/(2^r - 1) all-zero
    columns for every register (e.g. 9 on 7 x 73, 21 on 3 x 85, 85 on 3 x 341).
  * Section 5: some (4,16;2,3) column-rotation tori DO catch every misread with one extra
    column (a concrete one is printed), so "one extra column fails on tori" is not universal.

Quick = Full.
"""
import random

from _common import main
from onemorecolumn import (ffms_torus, has_window_property, miss_rate, miss_stats, prba,
                           primitive_polys, random_debruijn, zero_columns)


def run(quick=False):
    print("== (a) zero columns = (2^(n-r)-1)/(2^r-1)")
    for r, c in [(2,2),(3,2),(6,2),(3,3),(2,4),(2,5),(3,4)]:
        n = r*c; want = (2**(n-r)-1)//(2**r-1)
        got = {len(zero_columns(prba(r, c, m))) for m in primitive_polys(n)}
        print(f"  r={r} c={c}: predicted {want}, observed {sorted(got)} over all {len(primitive_polys(n))} polynomials")
        assert got == {want}
    print("\n== (b) an FFMS (4,16;2,3) torus with 0% missed misreads at 2x4")
    rnd = random.Random(2026)
    while True:
        col = random_debruijn(2, 2, rnd); rot = random_debruijn(4, 2, rnd)
        A = ffms_torus(col, rot, 2)
        if has_window_property(A, 2, 3, True) and miss_stats(A, 2, 4)[0] == 0:
            break
    print("  column sequence:", col, " rotation sequence:", rot)
    for row in A: print("  " + "".join(map(str, row)))
    print("  missed misreads with 2x4 windows:", miss_stats(A, 2, 4)[0], "| with 3x3 (+1 row):", f"{100*miss_rate(A,3,3):.2f}%")


if __name__ == "__main__":
    main(run, __doc__)
