import os
for v in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[v]='1'
from pathlib import Path
import numpy as np,zipfile,hashlib,gzip,csv,urllib.request,io
from scipy.stats import hypergeom
from sklearn.ensemble import ExtraTreesClassifier
def download(name,url,sha):
 p=Path('../'+name)
 if not p.exists():urllib.request.urlretrieve(url,p)
 assert hashlib.sha256(p.read_bytes()).hexdigest()==sha
 return p
def forest():
 p=download('forest9.zip','https://archive.ics.uci.edu/static/public/31/covertype.zip','89a975c2457cd48e824238ae43c5a3cb762e42c4b4078d9b44a4514055105f6d')
 with zipfile.ZipFile(p) as z,gzip.open(z.open('covtype.data.gz')) as f:
  a=np.loadtxt(f,delimiter=',',dtype=np.int16)
 X=a[:,:-1];y=(a[:,-1]==4)
 rng=np.random.default_rng(411)
 train=rng.choice(len(y),len(y)//100,replace=False)
 stages=[(len(train),int(y[train].sum()))]
 for i in range(4):
  mask=np.ones(len(y),bool);mask[train]=False;rest=np.flatnonzero(mask)
  model=ExtraTreesClassifier(n_estimators=40,n_jobs=2,min_samples_leaf=2,max_features=.4,random_state=i+411)
  model.fit(X[train],y[train]);score=model.predict_proba(X[rest])[:,1]
  train=np.r_[train,rest[np.argsort(-score,kind='stable')[:len(y)//100]]]
  stages.append((len(train),int(y[train].sum())))
 print('forest',len(y),int(y.sum()),stages,flush=True)
 with open('bosque.csv','w') as f:
  w=csv.writer(f);w.writerow('method seen found upper_remaining recall_lower real_remaining'.split())
  for label,start in [('aleatorio',np.array([],dtype=int)),('activo',train)]:
   rest=np.setdiff1d(np.arange(len(y)),start);order=rng.permutation(rest)
   checkpoints=[.001,.005,.01,.025,.05,.1,.2,.3,.4,.5,.6,.7,.8,.9,.95,.99,.999,.9999,1]
   m=len(rest);h=int(y[start].sum());best=m
   for frac in checkpoints:
    s=int(m*frac);v=int(y[order[:s]].sum())
    best=min(best,upper(m,s,v,.01/(2*(len(checkpoints)-1))) if s<m else m)
    u=min(m-v,max(0,best-v));found=h+v
    w.writerow([label,len(start)+s,found,u,found/max(1,found+u),int(y.sum())-found])
def upper(N,m,z,delta):
 lo=z;hi=N-m+z
 while lo<hi:
  k=(lo+hi+1)//2
  if hypergeom.cdf(z,N,k,m)>delta:lo=k
  else:hi=k-1
 return lo
def causal():
 p=download('hill9.gz','https://github.com/maks-sh/scikit-uplift-data/releases/download/hillstrom-v1/hillstorm_no_indices.csv.gz','bab6578f60db5d792f1c2372c502f029152a5249cf5ea84390f3b7f885d7234f')
 with gzip.open(p,'rt') as f:data=list(csv.DictReader(f))
 N=len(data)
 for key in ['visit','conversion']:
  rr=[]
  for group in ('No E-Mail','Mens E-Mail','Womens E-Mail'):
   a=[int(r[key]) for r in data if r['segment']==group]
   s=sum(a);n=len(a);al=.05/12
   rr.append((s/n,(N-upper(N,n,n-s,al))/N,upper(N,n,s,al)/N))
   print(key,group,n,s,rr[-1],flush=True)
  c=rr[0]
  for v in rr[1:]:
   print('effect',v[0]-c[0],v[1]-c[2],v[2]-c[1],'benefit bounds',max(0,v[1]-c[2]),min(v[2],1-c[1]),flush=True)
def dynamic():
 x=np.load('potencia.npy')
 for t in (7000,8000,9000,10000):
  v=[(a[a>=0]>=t).mean() for a in np.array_split(x,12)]
  print('time',t,'rate per million',np.round(np.array(v)*1e6,1),'record exceeded',sum(v[i]>max(v[:i]) for i in range(1,len(v))),flush=True)
if __name__=='__main__':causal();dynamic();forest()

