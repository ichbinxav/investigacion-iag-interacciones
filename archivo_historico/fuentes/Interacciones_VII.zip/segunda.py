import os
for v in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[v]='2'
import numpy as np, time, itertools, json, zipfile, urllib.request, hashlib
from pathlib import Path
def optimize(w):
 n=len(w); a=abs(w);g=np.zeros((n+1,n+1),dtype=np.int64)
 for j in range(1,n+1):
  g[:j,j]=np.minimum.accumulate(a[:j][::-1])[::-1]*((j-np.arange(j))%2)
 prev=np.zeros(n+1,dtype='i8');prev[1:]=-10**15
 paths=[];vals=[a.sum()]
 for k in range(1,n+1):
  b=prev[:,None]+g;b[np.tril_indices(n+1)]=-10**15
  p=b.argmax(0);prev=b[p,np.arange(n+1)];paths.append(p);vals.append(a.sum()-prev.max())
  if k==1:ends=[]
  ends.append(prev.argmax())
 def path(k):
  if not k:return [0]
  j=ends[k-1];s=[int(j)]
  for i in range(k-1,-1,-1):j=paths[i][j];s.append(int(j))
  return s[::-1]
 return np.array(vals),path
def mid(w,s,X):
 out=np.zeros(len(X),dtype='i8')
 for i,j in zip(s,s[1:]):
  if (j-i)%2:
   v=w[i:j];out+=int(abs(v).min()*np.prod(np.sign(v)))*(X[:,i]*X[:,j]).astype('i8')
 return out
def learn(w,c):
 # Black box accepts flips among n free signs. Infer all coefficients including linear terms.
 n=len(w);cnt=0
 def ask(*flips):
  nonlocal cnt
  cnt+=1;x=np.ones(n+1,dtype='i8');x[list(flips)]=-1
  return c+(x[:-1]*x[1:])@w
 z=ask();u=np.array([ask(i) for i in range(1,n+1)])
 A=np.zeros((n+1,n+1),dtype='i8')
 for i,j in itertools.combinations(range(1,n+1),2):
  A[i,j]=A[j,i]=(z-u[i-1]-u[j-1]+ask(i,j))//4
 A[0,1:]=A[1:,0]=(z-u)//2-A[1:,1:].sum(0)
 assert np.array_equal(np.diag(A,1),w) and np.count_nonzero(np.triu(A,2))==0
 assert z-A.sum()//2==c
 return cnt
def verify():
 rng=np.random.default_rng(433)
 for i in range(160):
  n=2+i%7;w=rng.integers(-9,10,n);V,path=optimize(w)
  X=np.array([[1]+list(z) for z in itertools.product([-1,1],repeat=n)])
  y=(X[:,:-1]*X[:,1:])@w;best=np.full(n+1,100000)
  for m in range(2**n):
   z=np.arange(len(X))&m
   lo=np.full(len(X),10000);hi=-lo
   np.minimum.at(lo,z,y);np.maximum.at(hi,z,y)
   best[m.bit_count()]=min(best[m.bit_count()],(hi-lo).max()//2)
  assert np.array_equal(best,V)
  for k in range(n+1):assert max(abs(mid(w,path(k),X)-y))==V[k]
 print('160 brute checks OK')
def get():
 p=Path('potencia.npy')
 if not p.exists():
  z=Path('../power7.zip')
  if not z.exists():urllib.request.urlretrieve('https://archive.ics.uci.edu/static/public/235/individual+household+electric+power+consumption.zip',z)
  assert hashlib.sha256(z.read_bytes()).hexdigest()=='9f84b46ade8a2d8e1286ec4b2b6c2987a45a755c59f263be3b3b3d10dfbda3ff'
  with zipfile.ZipFile(z).open('household_power_consumption.txt') as f:
   next(f);x=np.array([int(round(float(t)*1000)) if t!=b'?' else -1 for t in (l.split(b';')[2] for l in f)],dtype='i4')
  np.save(p,x)
 return np.load(p)
def run():
 x=get();n=96;m=len(x)*4//5;block=1440;rng=np.random.default_rng(972)
 starts=np.sort(rng.choice(m//block,size=(m//block)//20,replace=False))*block
 tr=(starts[:,None]+np.arange(n,block-60)).ravel()
 te=np.arange(m+n,len(x)-60)
 bad=np.r_[0,np.cumsum(x<0)]
 clean=lambda ix:ix[bad[ix+61]==bad[ix-n]]
 tr=clean(tr);te=clean(te)
 def X(t):
  B=np.where(x[t[:,None]-np.arange(1,n+1)]>1000,1,-1).astype('i1')
  return np.column_stack((np.ones(len(t),dtype='i1'),B))
 T=X(tr);Q=X(te);B=(T[:,1:]*T[:,:-1]).astype(float);Z=(Q[:,1:]*Q[:,:-1]).astype(float)
 print(len(x),m,len(starts)*block,len(tr),len(te))
 info=dict(rows=len(x),split=m,starts=starts.tolist(),train=len(tr),test=len(te),models=[])
 for h in (1,15,60):
  y=(x[tr+h]-x[tr])/1000;real=(x[te+h]-x[te])/1000
  bins=x//50
  base=np.array([np.median(y[bins[tr]==i]) if (bins[tr]==i).sum()>=10 else 0 for i in range(bins.max()+1)])
  y=y-base[bins[tr]]
  b=B-B.mean(0);coef=np.linalg.solve(b.T@b+100*np.eye(n),b.T@(y-y.mean()))
  c=int(round((y.mean()-B.mean(0)@coef)*1e6));w=np.rint(coef*1e6).astype('i8')
  calls=learn(w,c);V,path=optimize(w);full=(Z@w+c)/1e6+base[bins[te]]
  print(h,calls,(w[1:]>0).sum(),(w[1:]<0).sum(),abs(real).mean(),abs(real-full).mean())
  d=dict(medians=base.tolist(),simple=abs(real-base[bins[te]]).mean(),h=h,queries=calls,intercept=c,weights=w.tolist(),errors=V.tolist(),baseline=abs(real).mean(),full=abs(real-full).mean(),cases=[])
  for tol in (0,10000,25000,50000,100000,200000,500000):
   k=int(np.where(V<=tol)[0][0]);s=path(k);red=(mid(w,s,Q)+c)/1e6+base[bins[te]]
   assert abs(red-full).max()<=V[k]/1e6+1e-10
   print(tol,k,V[k],V[k-1] if k else '-',round(abs(red-full).max(),6),round(abs(real-red).mean(),6))
   d['cases'].append(dict(tol=tol,k=k,lags=s[1:],maxdiff=abs(red-full).max(),mae=abs(real-red).mean()))
  info['models'].append(d)
 Path('segunda.json').write_text(json.dumps(info,indent=2))
if __name__=='__main__':run()
