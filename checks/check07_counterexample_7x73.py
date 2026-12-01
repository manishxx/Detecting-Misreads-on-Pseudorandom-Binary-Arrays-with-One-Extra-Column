"""Check 07: a stand-alone counterexample for c = 3 (no numpy, does not use the package).

Paper claims checked
  * Section 4.4: one extra column does NOT always work for 3-column windows. On the 7 x 73
    floor, 12 of the 48 registers miss 1530 of 6132 misreads = 24.95% with 3 x 4 windows,
    and each failing register comes with a concrete missed misread.

This script is deliberately independent pure Python (its own register, fold and window
code), so it re-checks the counterexample without trusting the onemorecolumn package.
Quick = Full.
"""
import sys

n, r, c = 9, 3, 3
R, C, N = 7, 73, 511


def seq_from_taps(mask):  # s[k+9] = XOR of s[k+i] for bits i of mask (i < 9)
    s = [0] * 8 + [1]
    while len(s) < N:
        k = len(s) - 9
        s.append(sum(s[k + i] for i in range(9) if (mask >> i) & 1) % 2)
    return s


def is_m(s):
    return len({tuple(s[(i + t) % N] for t in range(n)) for i in range(N)}) == N


def grid(s):
    g = [[None] * C for _ in range(R)]
    for p in range(N): g[p % R][p % C] = s[p]
    return g


def win(g, i, j, h, w):
    return tuple(g[(i + a) % R][(j + b) % C] for a in range(h) for b in range(w))


def run(quick=False):
    fails = []
    for mask in range(1, 1 << 9, 2):
        s = seq_from_taps(mask)
        if not is_m(s): continue
        g = grid(s)
        assert len({win(g, i, j, 3, 3) for i in range(R) for j in range(C)} - {(0,) * 9}) == N
        W = {win(g, i, j, 3, 4): (i, j) for i in range(R) for j in range(C)}
        missed = 0; example = None
        for w, pos in W.items():
            for k in range(12):
                f = list(w); f[k] ^= 1; f = tuple(f)
                if f in W:
                    missed += 1
                    if example is None: example = (pos, k, W[f])
        poly = "x^9 + " + " + ".join(f"x^{i}" if i > 1 else ("x" if i == 1 else "1") for i in range(8, -1, -1) if (mask >> i) & 1)
        print(f"{poly:40s} missed {missed}/{N*12} = {100*missed/(N*12):.2f}%" + (f"  e.g. true position {example[0]}, flip bit (row {example[1]//4}, col {example[1]%4}) -> looks like position {example[2]}" if example else ""))
        if missed: fails.append(mask)
    print("polynomials that fail:", len(fails))


if __name__ == "__main__":
    if "--help" in sys.argv or "-h" in sys.argv:
        print(__doc__)
    else:
        run()
