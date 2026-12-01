"""Check 15: the worked counterexample quoted in Section 4.4 of the paper.

Paper claim checked
  * "Fold the register with polynomial x^9 + x^8 + x^7 + x^6 + x^3 + x^2 + 1 into a 7 x 73
    floor and read 3 x 4 windows: flipping the bit in row 0, column 1 of the window at (0,0)
    gives exactly the window at (5,20)."  Its miss rate is 1/4 * (1 - 1/511) = 24.95%
    (Miss-rate proposition with b = 1).

Quick = Full.
"""
import numpy as np

from _common import main
from onemorecolumn import is_primitive, miss_rate, poly_str, prba, windows


def run(quick=False):
    m = (1 << 9) | (1 << 8) | (1 << 7) | (1 << 6) | (1 << 3) | (1 << 2) | 1
    print("register:", poly_str(m), "| primitive:", is_primitive(m, 9))
    A = prba(3, 3, m)
    print("floor:", "x".join(map(str, A.shape)))
    W = windows(A, 3, 4)
    flipped = int(W[0, 0]) ^ (1 << (0 * 4 + 1))  # row 0, column 1 of the 3 x 4 window at (0,0)
    hits = np.argwhere(W == flipped).tolist()
    print("flip bit (row 0, col 1) of the 3x4 window at (0,0) -> found at", hits)
    rate = miss_rate(A, 3, 4)
    print(f"miss rate with 3x4 windows: {100 * rate:.2f}% | formula 1/4*(1-1/511) = {100 * 0.25 * (1 - 1/511):.2f}%")
    assert hits == [[5, 20]] and abs(rate - 0.25 * (1 - 1 / 511)) < 1e-12


if __name__ == "__main__":
    main(run, __doc__)
