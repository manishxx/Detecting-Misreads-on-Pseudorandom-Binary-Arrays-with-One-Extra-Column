"""Check 01: the running example and the Window theorem.

Paper claims checked
  * Section 3, register counts: there are phi(2^n - 1)/n primitive polynomials of degree n
    (e.g. 144 registers for n = 12).
  * Example 1 and Figure 1: register x^4 + x^3 + 1 gives 000111101011001; folding it gives
    the 3 x 5 floor of Figure 1; the window 00/01 sits at row 1, column 2.
  * Example 2: three of the four flips of 00/01 land on (0,3), (2,2), (0,4); the 2 x 3
    window 001/011 catches all six one-bit misreads.
  * Window theorem: every non-zero r x c window appears exactly once, for every
    primitive polynomial and every foldable size (gcd(R, C) = 1).

Quick: degrees n <= 12.   Full: degrees n <= 16 (all primitive polynomials, ~15 min).
"""
import numpy as np

from _common import main
from onemorecolumn import (fold, foldable, has_window_property, is_mseq, phi, prba,
                           primitive_polys, windows)
from math import gcd


def run(quick=False):
    max_n = 12 if quick else 16

    print("== primitive polynomial counts (must equal phi(2^n-1)/n)")
    for n in range(2, max_n + 1):
        k = len(primitive_polys(n))
        assert k == phi(2**n - 1) // n
        print(f"n={n}: {k} primitive polynomials")

    print("\n== Example 1: sequence 000111101011001")
    s = np.array([int(ch) for ch in "000111101011001"], dtype=np.uint8)
    assert is_mseq(s, 4)
    # recurrence check: s[k+4] = s[k] + s[k+3]  (register R1..R4, new bit = R1 xor R4)
    ok = all(s[(k+4) % 15] == s[k] ^ s[(k+3) % 15] for k in range(15))
    print("is an m-sequence of order 4:", True, "| obeys s[k+4]=s[k]^s[k+3] (x^4+x^3+1):", ok)
    A = fold(s, 3, 5)
    print(A)
    fig = np.array([[0,1,0,1,0],[1,0,0,0,1],[1,1,0,1,1]], dtype=np.uint8)
    print("matches Figure 1 grid:", np.array_equal(A, fig))
    print("every non-zero 2x2 window exactly once:", has_window_property(A, 2, 2, include_zero=False))
    W = windows(A, 2, 2)
    target = 0b1000  # 00/01: only bit (1,1) set -> bit index 1*2+1 = 3
    pos = [tuple(map(int, x)) for x in zip(*np.where(W == target))]
    print("window 00/01 found at", pos)
    print("\n== Example 2: flipping each bit of the glimpse 00/01 at (1,2)")
    for k in range(4):
        f = target ^ (1 << k)
        p = [tuple(map(int, x)) for x in zip(*np.where(W == f))]
        print(f" flip bit (row {k//2}, col {k%2}) -> pattern {f:04b} found at {p if p else 'nowhere (caught)'}")
    W3 = windows(A, 2, 3)
    w = int(W3[1, 2])
    print("2x3 window at (1,2):", [[(w >> (a*3+b)) & 1 for b in range(3)] for a in range(2)])
    S3 = set(W3.ravel().tolist())
    print("number of its 6 one-bit misreads that are caught:", sum((w ^ (1 << k)) not in S3 for k in range(6)))

    print(f"\n== Window theorem: every foldable (r,c) with n<={max_n}, every primitive polynomial")
    for n in range(2, max_n + 1):
        for r in range(1, n + 1):
            if n % r:
                continue
            c = n // r
            ok, R, C = foldable(r, c)
            if not ok or R == 1 and c == 1:
                continue
            if C < 1:
                continue
            polys = primitive_polys(n)
            good = sum(has_window_property(prba(r, c, m), r, c, include_zero=False) for m in polys)
            print(f"r={r} c={c} floor {R}x{C}: window property holds for {good}/{len(polys)} polynomials")
            assert good == len(polys)
    print("\n== Non-foldable sizes (gcd(R,C) > 1) for reference")
    for r, c in [(2,3),(4,3),(2,6),(6,3)]:
        print((r, c), "gcd(R,C) =", gcd(*foldable(r, c)[1:]))


if __name__ == "__main__":
    main(run, __doc__)
