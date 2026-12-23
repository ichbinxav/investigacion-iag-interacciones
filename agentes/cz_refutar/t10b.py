"""10b (posterior, exploratorio): misma politica con pocas tareas, donde identificar del todo puede sobrar."""
import sys,random
W=int(sys.argv[2]);import t10
from t10 import *
r=random.Random(9)
acc={}
for q,nn in ((2,5),(3,4)):
    d=Domain(q,nn,24);pre=crea(d)
    for i in range(W):
        w=World(d,S0+i)
        for T in (1,2,4,8,16):
            ts=w.train[:T];g=Agent(d,'lazy_symbolic',i);h=Agent(d,'refine_entropy',i);o=lambda a,x:w.f[a][x]
            for s,p in ts:g.task(o,s,p);h.task(o,s,p);h.explore(o)
            acc.setdefault(T,[]).append((len(g.log),corre(d,w,pre,'oraculo',ts)[1],corre(d,w,pre,'lindy',ts)[1],len(h.log)))
for T,v in acc.items():
    n=len(v);S='tareas %2d | del todo %.2f'%(T,sum(x[0] for x in v)/n);base=sum(x[0] for x in v)/n
    for k,m in ((1,'oraculo'),(2,'estimacion honrada'),(3,'refinar solo lo pedido')):
        dd=[x[k]-x[0] for x in v];z=sorted(sum(r.choices(dd,k=n))/n for _ in range(3000));S+=' | %s %.2f (%.1f %%) [%+.2f; %+.2f]'%(m,sum(x[k] for x in v)/n,100*sum(dd)/n/base,z[75],z[2924])
    print(S)
