"""Check 02: the main theorem and the lemmas behind it.

Paper claims checked
  * Main theorem: on every folded PRBA with r x 2 windows, reading r x 3
    windows catches every single-bit misread (0 missed, by brute force).
  * Window-code lemma: some misread is missed  <=>  some single-1 pattern is a window.
  * Zero-columns lemma: the floor has (2^(n-r) - 1)/(2^r - 1) all-zero columns (one
    when c = 2); every non-zero column is an order-r m-sequence, all rotations of one another.

Quick: r = 1..5, all registers.
Full:  r = 1..7 all registers (incl. all 144 on 63 x 65 and all 756 on 127 x 129),
       plus random samples for r = 8, 9, 10.
"""
import numpy as np

from _common import main
from onemorecolumn import (has_window_property, is_mseq, miss_stats, prba, primitive_polys,
                           random_primitive_polys, weight_one_bits, zero_columns)


def column_structure_ok(A, r):
    """every non-zero column is an order-r m-sequence and all non-zero columns are rotations of one another."""
    R = A.shape[0]
    cols = [A[:, j] for j in range(A.shape[1]) if A[:, j].any()]
    ref = cols[0]
    rots = {tuple(np.roll(ref, t)) for t in range(R)}
    return all(is_mseq(cv, r) for cv in cols[:5]) and all(tuple(cv) in rots for cv in cols)


def check_size(r, polys, label):
    c = 2
    worst = 0; bad_struct = 0; bad_zero = 0; bad_lemma = 0
    for m in polys:
        A = prba(r, c, m)
        assert has_window_property(A, r, c, include_zero=False)
        missed, total, _ = miss_stats(A, r, c + 1)
        worst = max(worst, missed)
        n = r * c
        if len(zero_columns(A)) != (2**(n - r) - 1) // (2**r - 1): bad_zero += 1
        if not column_structure_ok(A, r): bad_struct += 1
        if (missed > 0) != (len(weight_one_bits(A, r, c + 1)) > 0): bad_lemma += 1
    R, C = A.shape
    print(f"r={r}: {R}x{C} floor, {label} {len(polys)} polynomials | max missed misreads with {r}x3 windows: {worst}"
          f" | zero-column count wrong: {bad_zero} | column-structure failures: {bad_struct} | Lemma 2 failures: {bad_lemma}", flush=True)
    assert worst == 0 and bad_struct == 0 and bad_zero == 0 and bad_lemma == 0


def run(quick=False):
    for r in range(1, 6 if quick else 8):
        check_size(r, primitive_polys(2 * r), "ALL")
    if not quick:
        check_size(8, random_primitive_polys(16, 200, seed=8), "random")
        check_size(9, random_primitive_polys(18, 30, seed=9), "random")
        check_size(10, random_primitive_polys(20, 6, seed=10), "random")


if __name__ == "__main__":
    main(run, __doc__)
