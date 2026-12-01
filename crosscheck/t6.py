from lib import *
for t in [[12,1,2,8],[12,1,2,10]]:
    g=fold(lfsr(12,t),63,65)
    row=[]
    for (r,c) in [(6,2),(6,3),(6,4),(6,5),(6,6),(7,3),(8,3),(7,4),(9,3),(10,3)]:
        w=windows(g,r,c); dmin=min(sum(v) for v in w.values())  # linear: dmin = min nonzero weight
        row.append(f"{r}x{c}:d={dmin}")
    print(t,row)
