"""Check 05: column-rotation de Bruijn tori (Ma / Cock construction, as in the FFMS notes).

Paper claims checked
  * Section 5: built from the lexicographically smallest de Bruijn sequences, the
    (4,16;2,3), (8,64;3,3) and (4,64;2,4) tori miss 7.81%, 2.96% and 15.94% with one extra
    column.
  * The 8 x 64 torus printed in Figure 1 of the FFMS notes (data/ffms_fig1_rows.txt) is a
    (8,64;3,3) torus and equals the lexicographic one up to shifts.
  * Section 5: with random sequences (seed 2026) none of the (8,64;3,3), (4,64;2,4),
    (4,256;2,5), (8,512;3,4) tori catch every misread (ranges 3.06-9.34%, 8.75-22.81%).
  * Edge-columns lemma ("edge columns are safe") on every torus tested.

Quick: 1/10 of the random tori, (2,5) and (3,4) sizes skipped.   Full: as in the paper.
"""
import random

import numpy as np

from _common import DATA, main
from onemorecolumn import (ffms_torus, has_window_property, is_debruijn, lex_debruijn,
                           miss_rate, miss_stats, random_debruijn)


def report(A, r, c):
    assert has_window_property(A, r, c, include_zero=True)
    mc, tc, pb = miss_stats(A, r, c + 1)
    mr = miss_rate(A, r + 1, c)
    edge = pb[:, 0].sum() == 0 and pb[:, -1].sum() == 0
    return 100 * mc / tc, 100 * mr, edge


def run(quick=False):
    print("== (a) FFMS with lexicographically least de Bruijn sequences")
    for r, c in [(2, 3), (3, 3), (2, 4)]:
        col = lex_debruijn(2, r); rot = lex_debruijn(2**r, c - 1)
        assert is_debruijn(col, 2, r) and is_debruijn(rot, 2**r, c - 1)
        A = ffms_torus(col, rot, r)
        pc, pr, edge = report(A, r, c)
        print(f"  ({A.shape[0]},{A.shape[1]};{r},{c}): missed +1 col {pc:.2f}%  +1 row {pr:.2f}%  edge lemma holds: {edge}")

    print("\n== (b) the 8 x 64 torus printed in outlineFFMS.pdf, Figure 1")
    rows = [l.strip() for l in open(DATA / "ffms_fig1_rows.txt") if l.strip()]
    if len(rows) == 8:
        A = np.array([[int(ch) for ch in l] for l in rows], dtype=np.uint8)
        print("  is a (8,64;3,3) de Bruijn torus:", has_window_property(A, 3, 3, include_zero=True))
        pc, pr, edge = report(A, 3, 3)
        print(f"  missed +1 col {pc:.2f}%  +1 row {pr:.2f}%  edge lemma holds: {edge}")
        lexA = ffms_torus(lex_debruijn(2, 3), lex_debruijn(8, 2), 3)
        same = any(np.array_equal(np.roll(np.roll(lexA, i, 0), j, 1), A) for i in range(8) for j in range(64))
        print("  equals the lexicographic FFMS torus up to translation:", same)

    print("\n== (c) random FFMS tori (random binary column sequence, random 2^r-ary rotation sequence)")
    rnd = random.Random(2026)
    sizes = [(2, 3, 3000), (3, 3, 1000), (2, 4, 1000), (2, 5, 200), (3, 4, 100)]
    if quick:
        sizes = [(r, c, t // 10) for r, c, t in sizes[:3]]
    for r, c, trials in sizes:
        rates = []; rowr = []
        for _ in range(trials):
            col = random_debruijn(2, r, rnd); rot = random_debruijn(2**r, c - 1, rnd)
            A = ffms_torus(col, rot, r)
            pc, pr, edge = report(A, r, c)
            assert edge
            rates.append(pc); rowr.append(pr)
        print(f"  ({2**r},{2**(r*(c-1))};{r},{c}) {trials} random tori: +1 col miss % min {min(rates):.2f} "
              f"median {sorted(rates)[len(rates)//2]:.2f} max {max(rates):.2f}; tori with 0%: {sum(x == 0 for x in rates)}; "
              f"+1 row miss % min {min(rowr):.2f} max {max(rowr):.2f}", flush=True)


if __name__ == "__main__":
    main(run, __doc__)
