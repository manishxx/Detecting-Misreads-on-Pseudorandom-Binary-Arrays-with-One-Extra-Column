"""Check 12: the exact test and miss-rate formula for EXTRA ROWS.

Paper claims checked
  * Extra-rows proposition: reading r' x c windows, bit (a, o) can be missed iff some
    c consecutive columns are all-zero except the one at offset o, and that column has r'
    consecutive bits whose only 1 is in place a; the miss rate is q/(r'c) * (1 - 1/N).
    Compared with brute force on every register ("mismatches 0").
  * Section 4.5: on 63 x 65, one extra row (7 x 2) misses 28.56% or 57.13%; 10 x 2 still
    misses up to 10%.

Quick: floors with n = rc <= 10.   Full: as in the paper (incl. 63 x 65, 7 x 585).
"""
from _common import main
from onemorecolumn import foldable, miss_rate, prba, primitive_polys, random_primitive_polys


def predicted(A, rr, c):
    R, C = A.shape; N = R * C
    Z = [not A[:, j].any() for j in range(C)]
    bits = set()
    for j in range(C):
        cols = [(j + t) % C for t in range(c)]
        nz = [t for t, x in enumerate(cols) if not Z[x]]
        if len(nz) != 1: continue
        o = nz[0]; col = A[:, cols[o]]
        for i in range(R):
            seg = [int(col[(i + a) % R]) for a in range(rr)]
            if sum(seg) == 1: bits.add((seg.index(1), o))
    return len(bits) / (rr * c) * (1 - 1 / N)


def run(quick=False):
    ok = True
    for (r, c, extra, sample) in [(6, 2, (1, 2, 3, 4), None), (3, 2, (1, 2, 3), None), (3, 3, (1, 2, 3), None), (4, 2, (1, 2, 3, 5), None), (2, 3, (), None), (5, 2, (1, 2, 4), None), (3, 4, (1, 2), 20)]:
        if quick and r * c > 10: continue
        if not foldable(r, c)[0]: continue
        n = r * c; R = 2 ** r - 1
        polys = primitive_polys(n) if sample is None else random_primitive_polys(n, sample, seed=5)
        for e in extra:
            rr = r + e
            if rr >= R: continue
            bad = 0; vals = []
            for m in polys:
                A = prba(r, c, m); p = predicted(A, rr, c); g = miss_rate(A, rr, c)
                vals.append(round(100 * g, 2))
                if abs(p - g) > 1e-12: bad += 1
            ok &= bad == 0
            print(f'{R}x{(2**n-1)//R} read {rr}x{c}: {len(polys)} registers, mismatches {bad}, miss% min {min(vals)} max {max(vals)}, registers at 0%: {vals.count(0.0)}')
    print('ALL OK' if ok else 'FAILURES')
    assert ok


if __name__ == "__main__":
    main(run, __doc__)
