from lib import *
# poster example
f=fold(lfsr(4,[4,1]),3,5)
print("3x5 2x2 uniq",unique(f,2,2), "undet 2x2",undetected(f,2,2),"2x3",undetected(f,2,3),"3x2",undetected(f,3,2))
# find primitive degree-12 taps
prims=[]
for taps in itertools.combinations(range(1,12),3):
    t=[12]+list(taps)
    s=lfsr(12,t)
    if period_ok(s,12): prims.append(t)
    if len(prims)>=6: break
print(prims)
for t in prims[:4]:
    g=fold(lfsr(12,t),63,65)
    assert unique(g,6,2)
    res={w:undetected(g,*w)[0] for w in [(6,2),(7,2),(8,2),(6,3),(7,3)]}
    zc=sum(all(g[i][j]==0 for i in range(63)) for j in range(65)); zr=sum(all(x==0 for x in row) for row in g)
    print(t,{k:round(v*100,3) for k,v in res.items()},"zero cols",zc,"zero rows",zr, "dmin 6x3",min_dist(g,6,3))
