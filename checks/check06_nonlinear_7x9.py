"""Check 06: non-linear 7 x 9 PRBAs (3 x 2 windows) - one extra column is not enough.

Paper claims checked
  * Section 6 / Table 1, row 7 x 9: the 40 arrays found by c/search_7x9.c (seed 7, glibc
    rand()) are distinct up to shifts, all non-linear, and with one extra column they miss
    1.06% / 3.70% / 8.11% (min / median / max); with one extra row 8.73 / 16.27 / 24.60%.
    None catches every misread, even though c = 2 (so the main theorem needs the shift register).
  * Edge-columns lemma ("edge columns are safe") on all 40.

The arrays are read from data/found_7x9.txt (how to regenerate them: c/README.md).
Quick = Full.
"""
from collections import Counter

import numpy as np

from _common import DATA, main
from onemorecolumn import canonical_shift, has_window_property, is_linear, miss_rate, miss_stats


def load_arrays(path=DATA / "found_7x9.txt"):
    blocks = open(path).read().strip().split("\n\n")
    return [np.array([[int(ch) for ch in l] for l in b.split()], dtype=np.uint8) for b in blocks]


def run(quick=False):
    arrs = load_arrays()
    canon = {canonical_shift(A) for A in arrs}
    print("arrays found:", len(arrs), "| distinct up to translation:", len(canon))
    cnt = Counter(); cols = []; rows = []
    for A in arrs:
        assert has_window_property(A, 3, 2, include_zero=False)
        lin = is_linear(A)
        pc = 100 * miss_rate(A, 3, 3); pr = 100 * miss_rate(A, 4, 2)
        _, _, pb = miss_stats(A, 3, 3)
        assert pb[:, 0].sum() == 0 and pb[:, -1].sum() == 0  # Lemma 1
        cnt[lin] += 1
        if not lin: cols.append(pc); rows.append(pr)
    print("linear / non-linear:", dict(cnt))
    print(f"non-linear: +1 col miss % min {min(cols):.2f} max {max(cols):.2f}; arrays with 0%: {sum(x == 0 for x in cols)}")
    print(f"non-linear: +1 row miss % min {min(rows):.2f} max {max(rows):.2f}")
    print(f"non-linear: median (mean of two middle values for an even count) +1 col {np.median(cols):.2f}, +1 row {np.median(rows):.2f}")
    print("Lemma 1 (edge columns never miss) held for all")


if __name__ == "__main__":
    main(run, __doc__)
