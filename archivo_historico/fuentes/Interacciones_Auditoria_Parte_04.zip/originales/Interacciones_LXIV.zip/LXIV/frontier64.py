"""Minimum expected pair-completion cost for a *fixed* ordering under a supplied pair distribution."""
import numpy as np
from functools import lru_cache
@lru_cache(None)
def tables(n):
 masks=np.arange(1<<n);bits=(masks[:,None]>>np.arange(n))&1
 levels=[np.flatnonzero(bits.sum(1)==k) for k in range(n+1)]
 return masks,bits.astype(bool),levels
def optimal(w,a,b,c):
 n=len(c);masks,bits,levels=tables(n)
 v=np.maximum(w,0);v=v/v.sum()
 mass=(bits[:,a]&bits[:,b])@v;mass=np.clip(mass,0,1)
 dp=np.zeros(len(masks));parent=np.zeros(len(masks),int)
 for group in levels[1:]:
  prev=group[:,None] & ~(1<<np.arange(n))
  val=dp[prev]+(1-mass[prev])*c
  val[~bits[group]]=np.inf
  j=val.argmin(1);dp[group]=val[np.arange(len(group)),j];parent[group]=j
 order=[];s=len(masks)-1
 while s:
  j=parent[s];order.append(int(j));s^=1<<j
 return order[::-1],mass,dp[-1]
def objective(order,mass,c):
 s=0;z=0.
 for j in order:z+=c[j]*(1-mass[s]);s|=1<<j
 return z
def greedy(w,a,b,c,mass):
 n=len(c);s=0;order=[]
 # Start with a pair, then add a single document at a time.
 k=np.argmax(w/(c[a]+c[b]));order=[int(a[k]),int(b[k])];s=(1<<order[0])|(1<<order[1])
 while len(order)<n:
  j=max([j for j in range(n) if not s>>j&1],key=lambda j:(mass[s|1<<j]-mass[s])/c[j])
  order.append(j);s|=1<<j
 return order
def scores(order,mass):
 s=0;r=np.zeros(len(order))
 for j in order:r[j]=mass[s];s|=1<<j
 return r
if __name__=='__main__':
 import itertools
 rng=np.random.default_rng(64)
 for n in range(2,8):
  a,b=np.triu_indices(n,1)
  for _ in range(10):
   w=rng.random(len(a));c=rng.integers(1,100,n)
   o,m,z=optimal(w,a,b,c)
   best=min(objective(p,m,c) for p in itertools.permutations(range(n)))
   assert abs(best-z)<1e-8 and abs(objective(o,m,c)-z)<1e-8
 print('60 brute force optimum checks passed')
