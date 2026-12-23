"""Exact optimization of interval-count policies at allowed cuts."""
import numpy as np
from bisect import bisect_left
from itertools import product
infty=(float('inf'), -1)
class Fen:
 def __init__(self,n): self.a=[infty]*(n+1)
 def put(self,k,v):
  while k<len(self.a):
   self.a[k]=min(self.a[k],v);k+=k&-k
 def get(self,k):
  v=infty
  while k>0:
   v=min(v,self.a[k]);k-=k&-k
  return v
def plan(y,grid,fee):
 # 0-based half-open intervals. Runs supplied by a scan of the labelled validation file.
 n=len(y);g=sorted(set(map(int,grid)));assert g[0]==0 and g[-1]==n
 W=(2*np.r_[0,np.cumsum(y,dtype='i8')][g]-np.array(g)).tolist()
 keys=sorted(set(W));rank=[bisect_left(keys,w)+1 for w in W];h=len(keys)
 a,b=Fen(h),Fen(h)
 runs=np.r_[0,np.flatnonzero(y[1:]!=y[:-1])+1,n]
 L=runs[np.searchsorted(runs,g,side='left')-1].tolist()
 R=runs[np.searchsorted(runs,g[:-1],side='right')].tolist()
 d=[0];prev=[-1];t=0;pure=infty
 for j in range(1,len(g)):
  if j==1 or L[j]!=L[j-1]:pure=infty
  while g[t]<L[j]:
   a.put(h+1-rank[t],(d[t]-g[t],t))
   b.put(rank[t],(d[t]-R[t],t));t+=1
  if g[j-1]>=L[j]:pure=min(pure,(d[j-1],j-1))
  v,u=a.get(h+1-rank[j]);w,z=b.get(rank[j]-1)
  best,i=min(pure,(v+L[j],u),(w+g[j],z))
  d.append(best+fee);prev.append(i)
 j=len(g)-1;cuts=[]
 while j>=0:cuts.append(g[j]);j=prev[j]
 return d[-1],cuts[::-1]
def inspect(n,k,query):
 assert 0<=k<=n
 out=np.empty(n,dtype='i1');lr=(k*2<=n);i=0
 while k>0 and k<n-i:
  j=i if lr else n-1-i
  v=int(query(j));out[j]=v;k-=v;i+=1
 if lr:out[i:]=int(k>0)
 else:out[:n-i]=int(k>0)
 return out,i
def evaluate(y,cuts):
 total=0;pred=np.empty_like(y);rows=[]
 for i,j in zip(cuts,cuts[1:]):
  k=int(y[i:j].sum()) # simulated source of counts
  z,r=inspect(j-i,k,lambda u:y[i+u])
  pred[i:j]=z;total+=r;rows.append((i,j,k,r))
 assert np.array_equal(pred,y)
 return total,rows
def brute(y,g,c):
 d=[0]
 for j,v in enumerate(g[1:],1):
  d.append(c+min(d[i]+evaluate(y[u:v],[0,v-u])[0] for i,u in enumerate(g[:j])))
 return d[-1]
if __name__=='__main__':
 rng=np.random.default_rng(413);count=0
 for n in range(1,11):
  for bits in product([0,1],repeat=n):
   y=np.array(bits)
   for g,c in [(list(range(n+1)),2),([0]+[i for i in range(1,n) if rng.random()<.5]+[n],int(rng.integers(1,7)))]:
    cost,cuts=plan(y,g,c)
    assert cost==brute(y,g,c)==evaluate(y,cuts)[0]+c*(len(cuts)-1)
    count+=1
 print('DP versus quadratic exhaustive transitions and direct verifier',count)

