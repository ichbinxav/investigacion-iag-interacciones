"""Finite vectors, fixed threshold per variable. The graph is learned with no coordinate order supplied."""
import os
for v in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[v]='1'
import numpy as np,pandas as pd
from scipy.io import loadmat
from scipy.spatial.distance import pdist,squareform
from scipy.sparse.csgraph import minimum_spanning_tree,shortest_path
from sklearn.datasets import load_wine,load_digits,load_diabetes
from sklearn.model_selection import KFold
class Graph:
 def __init__(self,Z,C,num,tree=True):
  p=Z.shape[1];self.p=p;self.th=np.quantile(Z,.9,axis=0)
  a=self.a=np.linspace(0,p-1,num,dtype=int)
  T=Z[:,a];H=np.linalg.solve(T.T@T+.01*np.eye(len(a)),T.T)
  self.B=H@Z
  R=(Z-T@self.B)/(1-np.diag(T@H))[:,None];R[:,a]=0
  dist=squareform(pdist(R.T,'chebyshev'))
  dist=np.maximum(dist,1e-6);np.fill_diagonal(dist,0)
  D=minimum_spanning_tree(dist).tocoo()
  if tree:
   i,j=D.row,D.col
  else:i,j=np.triu_indices(p,1)
  scale=np.maximum(1e-6,dist[i,j])
  d=self.d=shortest_path(D,directed=False) if tree else dist
  amp=np.maximum(1e-6,abs(R).max(0));amp[a]=0
  E=C-C[:,a]@self.B;E[:,a]=0
  sc=np.array([max(max(abs(r)/np.maximum(amp,1e-6)),np.max(abs(r[i]-r[j])/scale)) for r in E])
  q=np.sort(sc)[min(len(C),int(np.ceil(.95*(len(C)+1))))-1]
  self.amp=q*np.min(amp[None,:]+d,axis=1)
  self.d=q*d
  self.ed=np.c_[i,j,scale];self.q=q
 def inspect(self,read,domain_min=None):
  p=self.p;a=self.a
  v=np.array([read(int(j)) for j in a]);h=v@self.B;h[a]=v
  lo=-self.amp.copy();hi=self.amp.copy();thr=self.th-h
  mask=np.zeros(p,dtype=bool) if domain_min is None else self.th<=domain_min
  while True:
   ids=np.flatnonzero((lo<thr)&(hi>=thr)&~mask)
   if not len(ids):return (lo>=thr)|mask,0
   j=ids[np.argmin((abs(thr[ids]-.5*(lo[ids]+hi[ids])))/np.maximum(hi[ids]-lo[ids],1e-14))]
   r=read(int(j))-h[j]
   if r<lo[j]-1e-10 or r>hi[j]+1e-10:
    return np.array([read(i) for i in range(p)])>=self.th,1
   lo=np.maximum(lo,r-self.d[j]);hi=np.minimum(hi,r+self.d[j]);lo[j]=hi[j]=r
def datasets():
 d=loadmat('../corn.mat',simplify_cells=True)
 for m in ['m5','mp5','mp6']:yield 'corn_'+m,d[m+'spec']['data']
 yield 'wine',load_wine().data
 X=load_digits().data
 yield 'digits',X[np.random.default_rng(2026).choice(len(X),240,replace=False)]
 # Additional structured numeric sample, with no clinical target or decision.
 yield 'tabular',load_diabetes(scaled=False).data
def folds(X):
 for f,(train,test) in enumerate(KFold(5,shuffle=True,random_state=2026).split(X)):
  train=np.random.default_rng(202600+f).permutation(train)
  ncal=max(24,len(train)//3);ca=train[:ncal];fit=train[ncal:]
  mu=X[fit].mean(0);sd=X[fit].std(0);sd[sd<1e-12]=1
  Z=(X-mu)/sd
  yield f,Z[fit],Z[ca],Z[test],test,mu,sd
def run():
 rows=[];edges=[]
 for name,X in datasets():
  for f,Z,C,T,ids,mu,sd in folds(X):
   for a in sorted(set([min(4,max(2,X.shape[1]//5)),min(8,max(2,X.shape[1]//5))])):
    for tree in [True,False]:
     g=Graph(Z,C,a,tree)
     alg=('arbol_' if tree else 'todos_')+str(a)
     if tree:
      for u,v,w in g.ed:edges.append([name,f,alg,int(u),int(v),w,g.q])
     for i,x in zip(ids,T):
      for domain in ([False,True] if name=='digits' else [False]):
       seen={}
       def read(j):
        if j not in seen:seen[j]=x[j]
        return seen[j]
       w,abort=g.inspect(read,-mu/sd if domain else None);y=x>=g.th
       rows.append([name,f,i,alg+('_min' if domain else ''),len(seen),sum(y&~w),sum(w&~y),abort])
      if name=='digits' and tree and a==4:
       rows.append([name,f,i,'solo_dominio',sum(g.th>-mu/sd),0,0,0])
  print(name,len(rows),flush=True)
 f=pd.DataFrame(rows,columns='dataset fold sample method reads FN FP fallback'.split())
 f.to_csv('general.csv',index=False)
 pd.DataFrame(edges,columns='dataset fold method i j escala q'.split()).to_csv('relaciones.csv',index=False)
 f['domain']=f.dataset.str.split('_').str[0]
 m=f.groupby(['domain','method']).agg(n=('reads','size'),mean=('reads','mean'),median=('reads','median'),max=('reads','max'),FN=('FN','sum'),FP=('FP','sum'),fallback=('fallback','sum')).reset_index()
 print(m.to_string(index=False),flush=True);m.to_csv('general_resumen.csv',index=False)
if __name__=='__main__':run()
