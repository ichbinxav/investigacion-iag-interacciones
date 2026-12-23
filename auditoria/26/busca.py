"""Auditoria 26. Busca, SOLO en desarrollo, tandas y una ventaja distinta por tanda. Limite: no discrepar mas que (4,7,12,20) con ventaja 4.
Uso: busca.py votos.npz busca"""
import os,sys,itertools,time,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from parada import *
TR=[traza_vent(orden(s)[DEV]) for s in range(100,110)]
def ev(pt,u,tr):
    q=[]
    for v,g in tr:
        ok=v[np.array(pt)-1]>=np.array(u)[:,None];k=np.array(pt)[ok.argmax(0)];h=g[k-1,np.arange(len(DEV))]
        q.append((k.mean(),100*(P[DEV,h]!=mx[DEV]).mean(),100*(h!=ver[DEV]).mean()))
    return tuple(np.mean(q,0))
act=((4,7,12,20),(4,4,4,0));b=ev(*act,TR);b2=ev(*act,TR[:2]);print('actual votos %.3f discrepa %.3f error %.3f'%b)
R=[(pt+(20,),u+(0,)) for nt in (4,5) for pt in itertools.combinations((3,4,5,6,7,8,10,12,15),nt-1) if pt[0]<5 for u in itertools.product((2,3,4,5),repeat=nt-1) if 3<=u[0]<=pt[0]]
np.random.default_rng(0).shuffle(R:=np.array(R,object));t0=time.time();F=[]
for i,r in enumerate(R):
    if time.time()-t0>20: break
    F.append((*ev(*r,TR[:2]),*r))
print('reglas posibles',len(R),'cribadas al azar',i+1)
F=sorted(x for x in F if x[1]<=b2[1]+.02)[:600]
G=sorted((*ev(x[3],x[4],TR),x[3],x[4]) for x in F)
for g in [g for g in G if g[1]<=b[1]+1e-9][:10]: print('  votos %.3f discrepa %.3f error %.3f'%g[:3],g[3:])
