import itertools, random
from math import gcd
def lfsr(n, taps):
    s, out = [1]+[0]*(n-1), []
    for _ in range(2**n-1):
        out.append(s[-1]); s=[sum(s[t-1] for t in taps)%2]+s[:-1]
    return out
def period_ok(seq,n):
    return len(set(tuple(seq[(i+k)%len(seq)] for k in range(n)) for i in range(len(seq))))==len(seq)
def fold(seq,R,C):
    g=[[0]*C for _ in range(R)]
    for p,b in enumerate(seq): g[p%R][p%C]=b
    return g
def windows(g,r,c):
    R,C=len(g),len(g[0])
    return {(i,j):tuple(g[(i+a)%R][(j+b)%C] for a in range(r) for b in range(c)) for i in range(R) for j in range(C)}
def unique(g,r,c):
    w=windows(g,r,c); return len(set(w.values()))==len(w)
def undetected(g,r,c):
    """fraction of single-bit misreads (over all positions & bits) that land on another floor window; also worst position"""
    w=windows(g,r,c); S=set(w.values()); bad=0; tot=0; worstpos=0
    for pos,v in w.items():
        k=0
        for t in range(len(v)):
            u=list(v); u[t]^=1; tot+=1
            if tuple(u) in S: bad+=1; k+=1
        worstpos=max(worstpos,k)
    return bad/tot, bad, tot
def min_dist(g,r,c):
    vals=list(set(windows(g,r,c).values()))
    return min(sum(a!=b for a,b in zip(x,y)) for x,y in itertools.combinations(vals,2))
