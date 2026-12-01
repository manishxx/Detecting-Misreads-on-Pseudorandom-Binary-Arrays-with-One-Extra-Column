"""Check 10: the window code of a de Bruijn torus is never linear.

Paper claims checked
  * Section 5: for a torus, the 2^(rc) wider windows plus the zero pattern are not closed
    under XOR (2^(rc) + 1 is not a power of 2), so the Window-code lemma cannot be used and the tori need
    computation. Checked on all 32 tori of size 4 x 4 (2 x 3 and 3 x 2 windows) and on the
    smallest column-rotation torus (4 x 16, 2 x 4 windows).

Quick = Full.
"""
import numpy as np

from _common import main
from onemorecolumn import ffms_torus, has_window_property, lex_debruijn, windows


def closed(A, r, c):
    W = set(windows(A, r, c).ravel().tolist()) | {0}
    return all((x ^ y) in W for x in W for y in W)


def run(quick=False):
    tori = []
    for v in range(1 << 16):
        A = np.array([(v >> k) & 1 for k in range(16)], dtype=np.uint8).reshape(4, 4)
        if has_window_property(A, 2, 2, True): tori.append(A)
    print('4x4 tori:', len(tori), '| 2x3 windows closed under XOR:', [closed(A, 2, 3) for A in tori].count(True), '| 3x2:', [closed(A, 3, 2) for A in tori].count(True))
    T = ffms_torus(lex_debruijn(2, 2), lex_debruijn(4, 2), 2)
    print('4x16 Ma torus (smallest) is torus:', has_window_property(T, 2, 3, True), '| 2x4 windows closed under XOR:', closed(T, 2, 4))


if __name__ == "__main__":
    main(run, __doc__)
