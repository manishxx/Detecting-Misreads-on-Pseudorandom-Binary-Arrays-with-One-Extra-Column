"""Check 13: the remaining numbers about the 63 x 65 floor.

Paper claims checked (all 144 degree-12 registers)
  1. Section 4.3: folded the other way round (65 x 63), 68 registers give a PRBA with 6 x 2
     windows, and on 24 of them one extra column misses 11.11% to 22.22%; for
     x^12 + x^8 + x^2 + x + 1, flipping bit (0,1) of the 6 x 3 window at (0,0) gives the
     window at (6,23). So the guarantee needs the standard 2^r - 1 rows.
  2. Section 4.5: 11 x 2 windows (Tall-windows proposition) catch everything; 10 x 2
     windows still miss up to 10%, on 48 registers.
  3. Section 4.3: 6 x 4 windows have minimum distance 3 for 44 registers, 4 for 68, 5 for 32.
  4-7. Supporting numbers: two-bit misreads of 6 x 3 windows, the 6 x 4 corrector on two-bit
     misreads, the printed floor without wrap-around, and reading only part of the extra column.
  8. Figure 2: h x 2 windows catch everything on 0, 48, 96, 96, 144 registers for h = 7..11.

Quick: the first 12 registers.   Full: all 144 (~2 min).
"""
import itertools

import numpy as np

from _common import main
from onemorecolumn import fold, has_window_property, min_weight, miss_stats, mseq, primitive_polys, windows

N = 4095


def pct(x):
    return round(100 * x, 2)


def run(quick=False):
    P = primitive_polys(12)
    assert len(P) == 144
    if quick:
        quoted = (1 << 12) | (1 << 8) | (1 << 2) | 2 | 1  # the register quoted in the paper
        P = P[:12] + ([quoted] if quoted not in P[:12] else [])

    # ---- 1. transposed fold 65 x 63, 6x2 windows
    lin, bad, rates = 0, 0, []
    ex = None
    for m in P:
        s = mseq(m, 12)
        A = fold(s, 65, 63)
        if not has_window_property(A, 6, 2, False):
            continue
        lin += 1
        mm, t, _ = miss_stats(A, 6, 3)
        if mm:
            bad += 1; rates.append(mm / t)
        if m == (1 << 12) | (1 << 8) | (1 << 2) | 2 | 1:
            W = windows(A, 6, 3)
            w = int(W[0, 0]) ^ (1 << (0 * 3 + 1))
            pos = np.argwhere(W == w)
            ex = pos.tolist()
    print('1. 65x63: PRBA for', lin, 'registers; 6x3 misses on', bad, '; max', pct(max(rates)), '% min', pct(min(rates)))
    print('   example x^12+x^8+x^2+x+1, flip (0,1) of window (0,0) ->', ex)

    # ---- per-register stats on 63 x 65
    tall10, tall11, dist, two3, mis4, pfl, part = [], [], {}, [], [], [], {k: [] for k in range(1, 6)}
    adj_bad = 0
    for m in P:
        A = fold(mseq(m, 12), 63, 65)
        a, t, _ = miss_stats(A, 11, 2); tall11.append(a / t)
        a, t, _ = miss_stats(A, 10, 2); tall10.append(a / t)
        d = min_weight(A, 6, 4); dist[d] = dist.get(d, 0) + 1
        # two-bit misreads of 6x3 windows: missed iff e_k^e_l is a window (then at N-1 of N positions)
        S3 = set(windows(A, 6, 3).ravel().tolist())
        pairs = list(itertools.combinations(range(18), 2))
        good = [(k, l) for k, l in pairs if (1 << k) | (1 << l) in S3]
        two3.append(len(good) / len(pairs) * (N - 1) / N)
        # adjacent pairs (same row neighbours or same column neighbours); bit index = a*3+b
        for k, l in good:
            ak, bk, al, bl = k // 3, k % 3, l // 3, l % 3
            if (ak == al and abs(bk - bl) == 1) or (bk == bl and abs(ak - al) == 1):
                adj_bad += 1
        # 6x4 corrector on two-bit misreads (brute force over positions)
        if d == 3:
            W4 = windows(A, 6, 4).ravel()
            S4 = set(W4.tolist())
            wrong = 0; tot = 0
            for k, l in itertools.combinations(range(24), 2):
                # bits q such that e_k^e_l^e_q is a window
                ms = [q for q in range(24) if q not in (k, l) and ((1 << k) | (1 << l) | (1 << q)) in S4]
                tot += len(W4)
                if ms:
                    # at position w, flip q gives w^e_k^e_l^e_q, a window unless it equals 0 (w == that pattern)
                    bad_pos = len(W4)
                    if len(ms) == 1:
                        bad_pos -= 1
                    wrong += bad_pos
            mis4.append(wrong / tot)
        # printed floor without wrap-around
        W2 = windows(A, 6, 2)[:58, :64].ravel()
        S2 = set(W2.tolist())
        miss = sum(1 for w in W2.tolist() for k in range(12) if (w ^ (1 << k)) in S2)
        pfl.append(miss / (len(W2) * 12))
        W3p = windows(A, 6, 3)[:58, :63].ravel(); S3p = set(W3p.tolist())
        assert not any((w ^ (1 << k)) in S3p for w in W3p.tolist() for k in range(18))
        # part of an extra column: 6x2 plus the top k cells of the third column
        W3 = windows(A, 6, 3).ravel()
        for k in range(1, 6):
            mask = 0
            for a_ in range(6):
                mask |= 3 << (a_ * 3)
            for a_ in range(k):
                mask |= 1 << (a_ * 3 + 2)
            Wk = W3 & mask
            Sk = np.sort(Wk); bits = [b for b in range(18) if mask >> b & 1]
            hit = 0
            for b in bits:
                F = Wk ^ (1 << b); idx = np.searchsorted(Sk, F); idx[idx >= len(Sk)] = len(Sk) - 1
                hit += int((Sk[idx] == F).sum())
            part[k].append(hit / (len(Wk) * len(bits)))
    print('2. 11x2 max miss', pct(max(tall11)), '; 10x2 misses on', sum(x > 0 for x in tall10), 'registers, max', pct(max(tall10)))
    print('3. 6x4 distance counts', dict(sorted(dist.items())))
    print('4. two-bit 6x3 miss', pct(min(two3)), '-', pct(max(two3)), '; adjacent missed pairs total', adj_bad)
    print('5. 6x4 corrector wrong on two-bit misreads (d=3 regs:', len(mis4), ')', pct(min(mis4)), '-', pct(max(mis4)))
    print('6. printed floor: windows 3712, 6x2 miss', pct(min(pfl)), '-', pct(max(pfl)), 'median', pct(float(np.median(pfl))), '; 6x3 printed misses 0')
    print('7. partial column top k cells, max:', {k: pct(max(v)) for k, v in part.items()}, 'min:', {k: pct(min(v)) for k, v in part.items()})

    # ---- 8. registers on which h x 2 windows catch everything (63 x 65)
    print('8. h x 2 windows catching all, by h:', {h: sum(1 for m in P if miss_stats(fold(mseq(m, 12), 63, 65), h, 2)[0] == 0) for h in (7, 8, 9, 10, 11)})


if __name__ == "__main__":
    main(run, __doc__)
