from lib import *
import random, sys, time
from collections import Counter
from t2 import is_linear
def search(R,C,r,c,seed,limit=2_000_000):
    rnd=random.Random(seed); g=[[None]*C for _ in range(R)]
    order=[(i,j) for i in range(R) for j in range(C)]
    # windows completed when cell (i,j) placed: those whose all cells are filled; check at each step
    def wins_touching(i,j):
        return [((i-a)%R,(j-b)%C) for a in range(r) for b in range(c)]
    used={}; steps=[0]
    def ok(i,j):
        added=[]
        for (x,y) in wins_touching(i,j):
            cells=[g[(x+a)%R][(y+b)%C] for a in range(r) for b in range(c)]
            if None in cells: continue
            t=tuple(cells)
            if not any(t) or t in used: 
                for k in added: del used[k]
                return None
            used[t]=1; added.append(t)
        return added
    def rec(k):
        steps[0]+=1
        if steps[0]>limit: raise TimeoutError
        if k==len(order): return True
        i,j=order[k]; vals=[0,1]; rnd.shuffle(vals)
        for v in vals:
            g[i][j]=v; ad=ok(i,j)
            if ad is not None:
                if rec(k+1): return True
                for t in ad: del used[t]
            g[i][j]=None
        return False
    try:
        return [row[:] for row in g] if rec(0) else None
    except TimeoutError: return None
if __name__=="__main__":
    found=[];t0=time.time();seed=0
    while len(found)<12 and time.time()-t0<240:
        g=search(7,9,3,2,seed); seed+=1
        if g: found.append(g)
    print("found",len(found),"in",seed,"tries")
    cnt=Counter()
    for g in found:
        lin=is_linear(g)
        cnt[(lin, round(100*undetected(g,3,3)[0],2), round(100*undetected(g,4,2)[0],2))]+=1
    for k,v in cnt.items(): print("(linear, %missed +col 3x3, %missed +row 4x2)",k,v)
