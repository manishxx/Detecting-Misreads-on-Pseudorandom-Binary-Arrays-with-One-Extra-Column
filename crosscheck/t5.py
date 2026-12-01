from lib import *
import itertools
def prim_taps(n):
    for k in range(1,4):
        for taps in itertools.combinations(range(1,n),k):
            t=[n]+list(taps)
            if period_ok(lfsr(n,t),n): yield t
cases=[(3,3),(2,4),(2,5),(4,3)]
for r,c in cases:
    n=r*c; R=2**r-1; C=(2**n-1)//R
    if gcd(R,C)!=1: print(r,c,"gcd fail"); continue
    out=[]
    for t in itertools.islice(prim_taps(n),3):
        g=fold(lfsr(n,t),R,C); assert unique(g,r,c)
        zc=[j for j in range(C) if all(g[i][j]==0 for i in range(R))]
        out.append((t, len(zc), round(100*undetected(g,r,c+1)[0],2), round(100*undetected(g,r,c+2)[0],2)))
    print(f"r={r} c={c} floor {R}x{C}: (taps, zero cols, %missed +1 col, %missed +2 col)", out)
