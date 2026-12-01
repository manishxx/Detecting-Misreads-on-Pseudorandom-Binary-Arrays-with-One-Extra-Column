from lib import *
import sys, random
sys.setrecursionlimit(10000)
def dbseq(k,n):  # FKM
    a=[0]*k*n; seq=[]
    def db(t,p):
        if t>n:
            if n%p==0: seq.extend(a[1:p+1])
        else:
            a[t]=a[t-p]; db(t+1,p)
            for j in range(a[t-p]+1,k): a[t]=j; db(t+1,t)
    db(1,1); return seq
def ffms(r,c):
    col=dbseq(2,r); R=len(col); rot=dbseq(2**r,c-1); C=len(rot)
    cols=[col]; sh=0
    for j in range(1,C):
        sh=(sh+rot[j-1])%R; cols.append([col[(i+sh)%R] for i in range(R)])
    return [[cols[j][i] for j in range(C)] for i in range(R)]
for r,c in [(2,3),(3,3),(2,4)]:
    g=ffms(r,c); R,C=len(g),len(g[0])
    print(f"FFMS ({R},{C};{r},{c}) torus ok:",unique(g,r,c) and len(set(windows(g,r,c).values()))==2**(r*c),
          " +col",[round(100*x,2) for x in undetected(g,r,c+1)[:1]],
          " +row",[round(100*x,2) for x in undetected(g,r+1,c)[:1]],
          " +2col",[round(100*x,2) for x in undetected(g,r,c+2)[:1]])
