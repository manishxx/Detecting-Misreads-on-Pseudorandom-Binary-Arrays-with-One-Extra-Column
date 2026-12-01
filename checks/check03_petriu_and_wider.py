"""Check 03: the 63 x 65 (Petriu-size) floor, and wider windows (c >= 3).

Paper claims checked
  * Introduction / Results: with 6 x 2 windows the 63 x 65 floor misses 1 - 1/4095 = 99.98%
    of misreads, for every one of the 144 registers; 6 x 3 misses 0%.
  * Figure 2 / Section 4.5: 7 x 2 misses 28.56% or 57.13%; 8 x 2 misses 0 / 12.5 / 37.49%.
  * Distance corollary: 6 x 3 windows have minimum distance exactly 2; 6 x 4 windows
    have 3, 4 or 5.
  * Section 4.4 and Table 1: with c >= 3 one extra column can fail (e.g. 12 of the 48
    registers of the 7 x 73 floor miss 24.95%), and every brute-force count agrees with the
    exact prediction from the zero columns (Exact-test lemma and Miss-rate proposition).

Quick: the first 12 of the 144 registers on 63 x 65; wider sizes with all registers only.
Full:  all 144 registers; wider sizes including random samples of the large ones (~4 min).
"""
from collections import Counter

import numpy as np

from _common import main
from onemorecolumn import (foldable, miss_rate, miss_stats, min_weight, prba, primitive_polys,
                           random_primitive_polys)


def predicted_missed(A, r, c):
    """Exact prediction: one extra column misses at bit-column m (0 < m < c) iff some c+1
    consecutive columns j..j+c are all zero columns except column j+m; then the miss count is
    r * (#bad m) * (N - 1), N = 2^n - 1."""
    C = A.shape[1]; N = A.size
    zero = ~A.any(axis=0)                  # zero[j] is True when column j is all zeros
    bad = []
    for m in range(1, c):
        ok = np.ones(C, dtype=bool)        # ok[j]: columns j..j+c, except j+m, are all zero
        for t in range(c + 1):
            if t != m:
                ok &= np.roll(zero, -t)    # np.roll(zero, -t)[j] = zero[(j + t) % C]
        if ok.any():
            bad.append(m)
    return r * len(bad) * (N - 1), bad


def run(quick=False):
    polys12 = primitive_polys(12)[:12] if quick else primitive_polys(12)
    print(f"== 63 x 65 floors (r=6, c=2), {'the first 12' if quick else 'all 144'} primitive polynomials of degree 12")
    stats = {k: [] for k in ["6x2", "6x3", "7x2", "8x2", "7x3", "dmin6x3", "dmin6x4", "dmin7x3"]}
    for m in polys12:
        A = prba(6, 2, m)
        for (r, c) in [(6, 2), (6, 3), (7, 2), (8, 2), (7, 3)]:
            stats[f"{r}x{c}"].append(100 * miss_rate(A, r, c))
        stats["dmin6x3"].append(min_weight(A, 6, 3))
        stats["dmin6x4"].append(min_weight(A, 6, 4))
        stats["dmin7x3"].append(min_weight(A, 7, 3))
    for k, v in stats.items():
        vals = sorted(set(round(x, 3) for x in v))
        print(f"  {k}: min {min(v):.3f}  max {max(v):.3f}  distinct values {vals}")
    print("  exact 6x2 value 1 - 1/4095 =", round(100 * (1 - 1/4095), 4), "%")
    # Distribution of the 7x2 (one extra row) rate
    print("  7x2 rate distribution:", Counter(round(x, 1) for x in stats["7x2"]))
    print("  8x2 rate distribution:", Counter(round(x, 1) for x in stats["8x2"]))
    assert max(stats["6x3"]) == 0

    print("\n== wider windows: r x c windows read as r x (c+1)")
    cases = [(1, 3, None), (1, 4, None), (1, 5, None), (3, 3, None), (5, 3, None), (7, 3, 6),
             (2, 4, None), (3, 4, None), (4, 4, 150), (2, 5, None), (3, 5, 150), (2, 7, None), (2, 8, 200)]
    if quick:  # only sizes with all registers and n <= 12
        cases = [(r, c, s) for r, c, s in cases if s is None and r * c <= 12]
    for r, c, sample in cases:
        ok, R, C = foldable(r, c); assert ok
        n = r * c
        polys = primitive_polys(n) if sample is None else random_primitive_polys(n, sample, seed=n)
        rates = []; agree = 0
        for m in polys:
            A = prba(r, c, m)
            missed, total, _ = miss_stats(A, r, c + 1)
            pred, bad = predicted_missed(A, r, c)
            agree += (pred == missed)
            rates.append(100 * missed / total)
        lab = "ALL" if sample is None else "random"
        cnt = Counter(round(x, 2) for x in rates)
        print(f"  r={r} c={c} floor {R}x{C}: {lab} {len(polys)} polys | miss % with +1 col: min {min(rates):.2f} max {max(rates):.2f}"
              f" | #polys with 0%: {sum(x == 0 for x in rates)} | prediction agrees on {agree}/{len(polys)} | dist {dict(sorted(cnt.items()))}", flush=True)
        assert agree == len(polys)


if __name__ == "__main__":
    main(run, __doc__)
