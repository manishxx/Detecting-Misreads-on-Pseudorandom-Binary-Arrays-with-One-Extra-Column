"""Check 14: the whole (4,16;2,3) column-rotation family, and (8,8;3,2) tori.

Paper claims checked
  * Section 5 / Table 1, row 4 x 16: Ma's construction with first column 0011 and every
    cyclic 4-ary de Bruijn sequence of order 2 as rotation amounts gives 20,736 tori up to
    shifts; only 96 (0.46%) catch every misread with one extra column; min / median / max
    miss rate 0 / 12.5 / 25%.
  * Section 5: tori with two-column windows fail too: 40 distinct (8,8;3,2) tori found by
    randomised backtracking (seed 2026) miss 1.39% to 15.28% (median 5.38%) with 3 x 3.

The search stops after a fixed number of tori (no timer), so the result does not depend
on the speed of the computer.
Quick: the first 3 (8,8;3,2) tori.   Full: 40 tori (~6-9 min).
"""
import random

import numpy as np

from _common import main
from onemorecolumn import canonical_shift, ffms_torus, has_window_property, is_debruijn, miss_rate

R = C = 8
r, c = 3, 2


def cyclic_debruijn_4ary_order2():
    """Every cyclic de Bruijn sequence over {0..3} of order 2, normalised to start with 0,0."""
    seqs = []

    def dfs(s, seen):
        if len(s) == 16:
            if (s[-1], s[0]) not in seen:
                seqs.append(list(s))
            return
        for x in range(4):
            w = (s[-1], x)
            if w not in seen:
                seen.add(w); s.append(x); dfs(s, seen); s.pop(); seen.remove(w)
    dfs([0, 0], {(0, 0)})
    return seqs


def cells(i, j):
    return [((i + a) % R, (j + b) % C) for a in range(r) for b in range(c)]


ORDER = [(i, j) for i in range(R) for j in range(C)]
IDX = {p: k for k, p in enumerate(ORDER)}
# window (i,j) becomes complete at the step of its last cell
COMPLETE = {k: [] for k in range(R * C)}
for _i in range(R):
    for _j in range(C):
        COMPLETE[max(IDX[p] for p in cells(_i, _j))].append((_i, _j))


CELLS = {(i, j): cells(i, j) for i in range(R) for j in range(C)}
CHECKS_AT = [[CELLS[w] for w in COMPLETE[k]] for k in range(R * C)]


def search(rnd, limit):
    """Randomised backtracking: fill cells in row order; reject a repeated 3 x 2 window.

    Plain Python lists for speed; the random choices are the same as in the original
    numpy version, so the same seed finds the same tori.
    """
    A = [[-1] * C for _ in range(R)]; used = set(); steps = [0]

    def rec(k):
        steps[0] += 1
        if steps[0] > limit: return False
        if k == R * C: return True
        i, j = ORDER[k]
        for v in rnd.sample([0, 1], 2):
            A[i][j] = v; new = []; ok = True
            for wcells in CHECKS_AT[k]:
                code = 0
                for (x, y) in wcells: code = 2 * code + A[x][y]
                if code in used or code in new: ok = False; break
                new.append(code)
            if ok:
                used.update(new)
                if rec(k + 1): return True
                used.difference_update(new)
        A[i][j] = -1
        return False
    return np.array(A) if rec(0) else None


def run(quick=False):
    # (a) the whole (4,16;2,3) family
    seqs = cyclic_debruijn_4ary_order2()
    assert all(is_debruijn(q, 4, 2) for q in seqs)
    rates = []
    for q in seqs:
        A = ffms_torus([0, 0, 1, 1], q, 2)
        assert has_window_property(A, 2, 3, True)
        rates.append(miss_rate(A, 2, 4))
    rates = np.array(rates)
    print('(a) cyclic sequences', len(seqs), '; tori passing 2x4:', int((rates == 0).sum()),
          '; min/median/max %', round(100*rates.min(), 2), round(100*float(np.median(rates)), 2), round(100*rates.max(), 2))

    # (b) (8,8;3,2) tori
    want = 3 if quick else 40
    rnd = random.Random(2026); found = {}
    while len(found) < want:
        A = search(rnd, 200000)
        if A is not None:
            A = A.astype(np.uint8)
            assert has_window_property(A, 3, 2, True)
            found.setdefault(canonical_shift(A), A)
    rt = [miss_rate(A, 3, 3) for A in found.values()]
    print('(b) distinct (8,8;3,2) tori up to shifts:', len(found), '; 3x3 miss % min/median/max',
          round(100*min(rt), 2), round(100*float(np.median(rt)), 2), round(100*max(rt), 2), '; passing', sum(x == 0 for x in rt))


if __name__ == "__main__":
    main(run, __doc__)
