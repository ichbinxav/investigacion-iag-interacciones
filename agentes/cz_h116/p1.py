import sys,json,random
sys.path.insert(0,sys.argv[1]); sys.path.insert(0,sys.argv[2])
from propio import *
from reduced import read
from isolated import loadbatch
R=random.Random(5)
for seed in map(int,sys.argv[3:]):
    c=dict(n=0,ok=0,ref=0,quita=0,altera=0,cota_mas1=0,H=0)
    for (f,i,ref),(a,b,r,h) in zip(loadbatch(seed),read(seed),strict=True):
        p=r['model']; c['n']+=1
        c['ok']+=cota(p,7,r['ids'],h); c['ref']+=equivalentes(p,ref) is True
        rep,tree=arbol_bfs(p); c['H']+=metodoH(p,7,rep,tree,h)
        w=max(h,key=len); g=dict(h); del g[w]; c['quita']+=not cota(p,7,r['ids'],g)
        g=dict(h); w=R.choice(list(h)); y=list(g[w]); j=R.randrange(len(y)); y[j]=(y[j]+1)%len(w); g[w]=tuple(y); c['altera']+=not cota(p,7,r['ids'],g)
        c['cota_mas1']+=not cota(p,8,r['ids'],h)
    print(seed,c,flush=True)
