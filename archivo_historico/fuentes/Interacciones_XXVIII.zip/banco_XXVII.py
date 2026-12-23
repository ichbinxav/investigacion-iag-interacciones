"""One query reveals an exact bit. Non-overlapping evaluation blocks."""
import numpy as np,pandas as pd
from pathlib import Path
from itertools import chain
def ordenes(x):
 n=len(x);i=np.arange(n)
 return [i[::-1],i,np.lexsort((-i,-x)),np.lexsort((-i,x)),np.lexsort((-i,i%16)),np.lexsort((-i,(i+1)%16))]
def medir(n,leer,orden,k,w=16):
 # Only starts not yet certified are advanced. Threshold k is on windows of length w.
 memo={};s=0
 rank=[0]*n
 for j,u in enumerate(orden):rank[u]=j
 for a in range(n-w+1):
  if a:
   s-=memo.get(a-1,0);s+=memo.get(a+w-1,0)
  if s>=k:continue
  for i in sorted(range(a,a+w),key=rank.__getitem__):
   if i in memo:continue
   memo[i]=int(leer(i));s+=memo[i]
   if s>=k:break
 return memo
def minimo(y,k,w=16):
 # rightmost interval multicover for the retrospective certificate
 keep=set()
 for a in range(len(y)-w+1):
  bit=int(sum(y[a:a+w])>=k)
  need=k if bit else w-k+1
  ix=[j for j in range(a+w-1,a-1,-1) if y[j]==bit]
  avail=[i for i in ix if i not in keep]
  missing=need-(len(ix)-len(avail))
  if missing>0:keep.update(avail[:missing])
 return keep
def verify(y,selected,k):
 n=len(y);obs=np.zeros(n,int);obs[list(selected)]=1
 for w in ([16,32,64] if k==1 else [16]):
  def sums(v):
   a=np.r_[0,np.cumsum(v)];return a[w:]-a[:-w]
  expected=sums(y)>=k;yes=sums(obs*y)>=k;no=sums(obs*(1-y))>=w-k+1
  assert np.all(yes|no) and np.array_equal(expected,yes)
 return int(y.sum()-obs@y)
def run():
 rows=[]
 for f in sorted(Path('datos').glob('*.npz')):
  d=np.load(f);x=d['x'].astype(float);y=d['y'].astype(int)
  n=128;L=len(y)//n
  for b in np.linspace(0,L-1,min(L,120),dtype=int):
   sl=slice(b*n,(b+1)*n);t=y[sl].tolist();orders=ordenes(x[sl])
   for k in (1,2):
    ms=[medir(n,t.__getitem__,o,k) for o in orders];opt=minimo(t,k)
    lost=[verify(y[sl],m,k) for m in ms];verify(y[sl],opt,k)
    assert min(map(len,ms))>=len(opt)
    rows.append([f.stem,b,k,sum(t),len(opt),*map(len,ms),*lost])
  print(f.stem,len(rows),flush=True)
 g=pd.DataFrame(rows,columns='base bloque k positivos minimo'.split()+['c'+str(i) for i in range(6)]+['p'+str(i) for i in range(6)])
 g.to_csv('bloques.csv',index=False)
if __name__=='__main__':run()
