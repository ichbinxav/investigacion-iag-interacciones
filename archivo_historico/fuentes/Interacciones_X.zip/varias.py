from robusto import run,fit,F,NEG
import numpy as np,itertools,csv
from functools import lru_cache
def leaf(y,n,k,B,H):
 # y=None denotes all zeros
 z=n-k
 m=min(z,H)
 if z==0:return (0,)
 if k==0:base=0;lr=rl=n-1
 else:
  a=y if 2*k<=n else y[::-1]
  base=int(np.flatnonzero(a!=a[-1])[-1])+1
  zeros=np.flatnonzero(y==0)
  lr=min(n-1,int(zeros[-1])+1);rl=min(n-1,n-int(zeros[0]))
 return (base,)+tuple(0 if h==z else (lr if 2*(k+h)<=n else rl) for h in range(1,m+1))
def join(a,b,n,k,H):
 m=min(n-k,H);out=[]
 for h in range(m+1):
  if k+h in (0,n):out.append(0);continue
  out.append(F+max(a[t]+b[h-t] for t in range(max(0,h-len(b)+1),min(h,len(a)-1)+1)))
 return tuple(out)
@lru_cache(None)
def zeros(n,B,H):
 if n<=B:return leaf(None,n,0,B,H)
 return join(zeros(n//2,B,H),zeros(n-n//2,B,H),n,0,H)
def risk(y,B,H):
 n=len(y);k=int(y.sum())
 if not k:return zeros(n,B,H)
 if k==n:return (0,)
 if n<=B:return leaf(y,n,k,B,H)
 return join(risk(y[:n//2],B,H),risk(y[n//2:],B,H),n,k,H)
def controls():
 ct=0;changes=0
 for n in range(1,10):
  for bits in itertools.product((0,1),repeat=n):
   y=np.array(bits,dtype='i1')
   for B in (1,3,6,12):
    pr=risk(y,B,n);z=np.flatnonzero(y==0)
    brute=[NEG]*(len(z)+1)
    for mask in itertools.product((0,1),repeat=len(z)):
     m=y.copy();m[z]=mask;s=sum(mask);brute[s]=max(brute[s],run(m,B)[-1]-F);changes+=1
    assert tuple(brute)==pr
    ct+=1
 print('All admissible additions',changes,'across',ct,'tree and label combinations',flush=True)
def experiment():
 data=np.load('ordenes.npz')
 with open('varias.csv','w') as f:
  w=csv.writer(f);w.writerow('data H B cost worst worst_B1 fixed128_worst'.split())
  for key in data.files:
   if key[0]=='v' and not key.startswith('vuelos'):continue
   v=data['v'+key];orig,test=data[key]
   opts={}
   for B in [16,32,64,128,256,512,1024,2048,8192,32768,10**7]:
    opts[B]=np.maximum.accumulate(risk(v,B,16))+F
   costs={}
   def fun(B):
    if B not in costs:costs[B]=np.maximum.accumulate(risk(test,B,16))+F
    return costs[B]
   for H in (0,1,2,4,8,16):
    B=min(opts,key=lambda b:(opts[b][H],opts[b][0],b))
    if H==1:B1=B
    row=[key,H,B,int(fun(B)[0]),int(fun(B)[H]),int(fun(B1)[H]) if H else '',int(fun(128)[H])]
    w.writerow(row);print(row,flush=True)
if __name__=='__main__':controls();experiment()

