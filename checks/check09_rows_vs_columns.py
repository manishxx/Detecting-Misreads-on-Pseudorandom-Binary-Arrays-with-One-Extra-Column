"""Check 09: one extra column versus extra rows (Table 1 and Figure 2).

Paper claims checked
  * Table 1, folded rows (min / median / max miss %, registers at 0%), over ALL registers:
      63 x 65  (6x2): +1 col 0/0/0 (144 at 0%);  +1 row 28.56/28.56/57.13 (0 at 0%)
      7 x 73   (3x3): +1 col 0/0/24.95 (36);     +1 row 24.95 everywhere (0)
      3 x 85   (2x4): +1 col 0/19.92/19.92 (4);  +1 row 0 (16)
      3 x 341  (2x5): +1 col 0/16.65/49.95 (16); +1 row 0 (60)
  * Figure 2: at 18 bits, 6 x 3 catches everything while 9 x 2 misses up to 22.22%;
    8 x 2 and 9 x 2 catch everything on 48 and 96 of the 144 registers.
  * Distance corollary: 6 x 4 windows on 63 x 65 have minimum distance 3 to 5.

Quick: the 63 x 65 floor is skipped (the three smaller floors still use all registers).
Full:  everything above.
"""
import statistics as st

from _common import main
from onemorecolumn import min_weight, miss_rate, prba, primitive_polys

CASES = {  # name: (r, c, list of (label, rows, cols))
 '63x65': (6, 2, [('6x3 (+1 col, 18 bits)', 6, 3), ('7x2 (+1 row, 14 bits)', 7, 2), ('8x2 (+2 rows, 16 bits)', 8, 2), ('9x2 (+3 rows, 18 bits)', 9, 2)]),
 '7x73':  (3, 3, [('3x4 (+1 col, 12 bits)', 3, 4), ('4x3 (+1 row, 12 bits)', 4, 3)]),
 '3x85':  (2, 4, [('2x5 (+1 col, 10 bits)', 2, 5), ('3x4 (+1 row, 12 bits)', 3, 4)]),
 '3x341': (2, 5, [('2x6 (+1 col, 12 bits)', 2, 6), ('3x5 (+1 row, 15 bits)', 3, 5)]),
}


def run(quick=False):
    for name, (r, c, reads) in CASES.items():
        if quick and name == '63x65':
            continue
        polys = primitive_polys(r * c)
        print(f'== {name} floor, r x c = {r}x{c}, {len(polys)} shift registers (all primitive polynomials of degree {r*c})')
        for label, a, b in reads:
            rates = [100 * miss_rate(prba(r, c, m), a, b) for m in polys]
            z = sum(1 for x in rates if x == 0)
            print(f'  {label}: min {min(rates):.2f}%  median {st.median(rates):.2f}%  max {max(rates):.2f}%  registers at 0%: {z}/{len(polys)}')
    if not quick:
        polys = primitive_polys(12)
        d = [min_weight(prba(6, 2, m), 6, 4) for m in polys]
        print('63x65, 6x4 windows: min distance over all 144 registers: min', min(d), 'max', max(d))


if __name__ == "__main__":
    main(run, __doc__)
