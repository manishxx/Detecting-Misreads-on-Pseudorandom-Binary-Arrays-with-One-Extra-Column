"""Check 11: the exact miss-rate formula, tall windows and the distance bound.

Paper claims checked
  * Miss-rate proposition: on a folded PRBA read r x (c+1), the miss rate is
    b/(c+1) * (1 - 1/N), where b counts the bad offsets of the Exact-test lemma. Compared
    with brute force on every register tested ("formula mismatches 0").
  * Full-height windows (R x c, the whole column) catch every misread.
  * Distance corollary: for c = 2, every r x c' window has weight >= c' - 1, so two
    windows differ in at least c' - 1 bits (r x 4 windows can correct one misread).
  * Zero-columns lemma: non-zero columns have weight exactly 2^(r-1).

Quick: only sizes with n = rc <= 10, and r <= 4 for the distance bound.   Full: as in the paper.
"""
from _common import main
from onemorecolumn import foldable, miss_rate, min_weight, prba, primitive_polys, random_primitive_polys


def b_offsets(A, c):
    R, C = A.shape
    Z = [not A[:, j].any() for j in range(C)]
    offs = set()
    for j in range(C):
        cols = [(j + t) % C for t in range(c + 1)]
        nz = [t for t, x in enumerate(cols) if not Z[x]]
        if len(nz) == 1 and 0 < nz[0] < c: offs.add(nz[0])
    return len(offs)


def run(quick=False):
    small = (lambda r, c: r * c <= 10) if quick else (lambda r, c: True)
    ok = True
    print('== A. miss-rate formula')
    for (r, c, sample) in [(3, 3, None), (2, 4, None), (2, 5, None), (3, 4, None), (2, 6, 60), (2, 7, 40), (4, 3, 60), (5, 3, 25), (2, 3, None)]:
        if not small(r, c): continue
        n = r * c; N = 2 ** n - 1
        if not foldable(r, c)[0]: print(f'  {r}x{c}: not foldable (gcd), skipped'); continue
        polys = primitive_polys(n) if sample is None else random_primitive_polys(n, sample, seed=7)
        bad = 0; seen = {}
        for m in polys:
            A = prba(r, c, m); b = b_offsets(A, c)
            pred = b / (c + 1) * (1 - 1 / N); got = miss_rate(A, r, c + 1)
            if abs(pred - got) > 1e-12: bad += 1
            seen[b] = seen.get(b, 0) + 1
        ok &= bad == 0
        print(f'  {2**r-1}x{N//(2**r-1)} ({r}x{c}), {len(polys)} registers{" (random)" if sample else " (all)"}: formula mismatches {bad}; registers by b: {dict(sorted(seen.items()))}')
    print('== B. full-height windows catch every misread')
    for (r, c, sample) in [(2, 2, None), (2, 3, None), (2, 4, None), (2, 5, None), (3, 2, None), (3, 3, None), (3, 4, None), (4, 2, None), (4, 3, 40), (5, 2, None)]:
        if not small(r, c): continue
        n = r * c; R = 2 ** r - 1
        if not foldable(r, c)[0]: continue
        if R * c > 62: continue
        polys = primitive_polys(n) if sample is None else random_primitive_polys(n, sample, seed=3)
        worst = max(miss_rate(prba(r, c, m), R, c) for m in polys)
        ok &= worst == 0
        print(f'  {R}x{(2**n-1)//R} read {R}x{c}: {len(polys)} registers, worst miss rate {worst}')
    print('== C. c = 2: min distance of r x cp windows >= cp - 1')
    for r in ([2, 3, 4] if quick else [2, 3, 4, 5, 6]):
        n = 2 * r; C = 2 ** r + 1
        polys = primitive_polys(n) if r <= 6 else random_primitive_polys(n, 20)
        for cp in range(3, min(C, 62 // r) + 1):
            if r * cp > 40: break
            d = [min_weight(prba(r, 2, m), r, cp) for m in polys]
            ok &= min(d) >= cp - 1
            print(f'  r={r} ({2**r-1}x{C}), {r}x{cp}: {len(polys)} registers, min distance range {min(d)}..{max(d)} (bound {cp-1})')
    print('== column weights')
    for r, c in [(3, 3), (2, 5), (6, 2)]:
        for m in primitive_polys(r * c)[:5]:
            A = prba(r, c, m); w = {int(A[:, j].sum()) for j in range(A.shape[1])}
            ok &= w <= {0, 2 ** (r - 1)}
        print(f'  {r}x{c}: column weights in {{0, {2**(r-1)}}}')
    print('ALL OK' if ok else 'SOMETHING FAILED')
    assert ok


if __name__ == "__main__":
    main(run, __doc__)
