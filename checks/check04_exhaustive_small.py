"""Check 04: exhaustive search of every small array.

Paper claims checked
  * Section 6: all 2^15 binary 3 x 5 arrays contain exactly 90 PRBAs with 2 x 2 windows:
    30 come from a shift register (linear) and 60 do not.
  * Table 1, row 3 x 5: every non-linear one misses 4.44% with one extra column and 0% with
    one extra row; the 30 folded ones catch everything.
  * Section 5 / Table 1, row 4 x 4: all 2^16 binary 4 x 4 arrays contain 32 de Bruijn tori
    with 2 x 2 windows (2 up to shifts); both 2 x 3 and 3 x 2 catch every misread.
  * Edge-columns lemma ("edge columns are safe"), also for edge rows, on all of these arrays.

Quick = Full (the search is already exhaustive and fast).
"""
from collections import Counter

import numpy as np

from _common import main
from onemorecolumn import (canonical_shift, fold, has_window_property, is_linear, miss_rate,
                           miss_stats, mseq, primitive_polys)


def all_arrays(R, C):
    for x in range(1 << (R * C)):
        yield np.array([(x >> t) & 1 for t in range(R * C)], dtype=np.uint8).reshape(R, C)


def edge_ok(A, r, c):
    _, _, pb = miss_stats(A, r, c + 1)
    return pb[:, 0].sum() == 0 and pb[:, -1].sum() == 0


def edge_ok_rows(A, r, c):
    _, _, pb = miss_stats(A, r + 1, c)
    return pb[0, :].sum() == 0 and pb[-1, :].sum() == 0


def run(quick=False):
    # folded m-sequences (all shifts, both degree-4 primitive polys)
    folded = set()
    for m in primitive_polys(4):
        s = mseq(m, 4)
        for t in range(15):
            folded.add(fold(np.roll(s, t), 3, 5).tobytes())

    print("== 3x5 arrays with every non-zero 2x2 window exactly once")
    found = [A for A in all_arrays(3, 5) if has_window_property(A, 2, 2, include_zero=False)]
    print("count:", len(found))
    cnt = Counter()
    for A in found:
        lin = is_linear(A, 2, 2)
        isf = A.tobytes() in folded
        mc = miss_stats(A, 2, 3)[0]; mr = miss_stats(A, 3, 2)[0]
        cnt[(lin, isf, mc == 0, mr == 0)] += 1
        assert edge_ok(A, 2, 2) and edge_ok_rows(A, 2, 2)
    for k, v in sorted(cnt.items()):
        print(f"  linear={k[0]} folded-m-seq={k[1]} +1col catches all={k[2]} +1row catches all={k[3]}: {v} arrays")
    nl = [A for A in found if not is_linear(A, 2, 2)]
    print("  non-linear +1 col miss rates (%):", sorted(Counter(round(100*miss_rate(A,2,3),2) for A in nl).items()))
    print("  Lemma 1 (edge columns and edge rows never miss): holds for all", len(found))

    print("\n== 4x4 de Bruijn tori with 2x2 windows (all 16 patterns incl. zero)")
    tori = [A for A in all_arrays(4, 4) if has_window_property(A, 2, 2, include_zero=True)]
    print("count:", len(tori))
    base = Counter(miss_stats(A, 2, 2)[0] for A in tori)
    print("  missed misreads with plain 2x2 windows (should be all 64):", dict(base))
    cc = Counter((miss_stats(A, 2, 3)[0], miss_stats(A, 3, 2)[0]) for A in tori)
    print("  (missed with 2x3, missed with 3x2):", dict(cc))
    print("  Lemma 1 holds for all:", all(edge_ok(A, 2, 2) and edge_ok_rows(A, 2, 2) for A in tori))
    print("  distinct up to translation:", len({canonical_shift(A) for A in tori}))


if __name__ == "__main__":
    main(run, __doc__)
