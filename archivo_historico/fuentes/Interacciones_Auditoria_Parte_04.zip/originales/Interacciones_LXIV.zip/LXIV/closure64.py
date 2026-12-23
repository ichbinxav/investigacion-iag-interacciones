"""Parametric closure selector: exact for nonnegative pair probabilities and additive costs."""
import numpy as np
from frontier64 import tables
def chain(w,a,b,c):
 n=len(c);masks,bits,_=tables(n);w=np.maximum(w,0);w=w/w.sum()
 mass=(bits[:,a]&bits[:,b])@w;cost=bits@c
 # upper envelope indexed by increasing cost; for duplicate cost retain max mass.
 order=np.lexsort((-mass,cost));keep=order[np.r_[True,np.diff(cost[order])>0]]
 h=[]
 for s in keep:
  if h and mass[s]<=mass[h[-1]]+1e-14:continue
  while len(h)>1:
   j,k=h[-2:]
   if (mass[k]-mass[j])*(cost[s]-cost[k]) > (mass[s]-mass[k])*(cost[k]-cost[j])+1e-14:break
   h.pop()
  h.append(s)
 assert h[0]==0 and h[-1]==len(masks)-1
 critical=np.zeros(n)
 for u,v in zip(h,h[1:]):
  assert u&v==u,(u,v)
  critical[bits[v]&~bits[u]]=(mass[v]-mass[u])/(cost[v]-cost[u])
 return critical,h,mass,cost
if __name__=='__main__':
 rng=np.random.default_rng(641)
 for n in range(2,11):
  a,b=np.triu_indices(n,1)
  for _ in range(30):
   w=rng.uniform(.0001,1,len(a));c=rng.integers(1,100,n)
   v,h,m,k=chain(w,a,b,c)
   for lam in np.geomspace(.00001,1,25):
    sel=sum(1<<j for j in np.flatnonzero(v>=lam))
    assert abs((m-lam*k).max()-(m[sel]-lam*k[sel]))<1e-10
 print('270 chains, 6750 objective checks passed')
