import numpy as np,pandas as pd,time
from sklearn import datasets as ds
def repair(A,C,R):
 d=C@R-A@(A.T@R)
 j=np.flatnonzero((d!=0).any(axis=1));Z=C.copy()
 if len(j):Z[j]=A[j]@A.T
 return Z,len(j)
rows=[]
for name in ['digits','wine','iris','breast_cancer','diabetes']:
 X=getattr(ds,'load_'+name)().data
 A=np.rint(127*(X-X.min(0))/np.maximum(np.ptp(X,axis=0),1e-12)).astype(float)
 n=len(A);truth=A@A.T
 for seed in range(10):
  for faults in [0,1,15,-15]:
   r=np.random.default_rng(550+seed);C=truth.copy();i=r.choice(n,abs(faults),False);j=r.integers(n,size=len(i));C[i,j]+=100
   if faults<0:C[i,(j+1)%n]-=100
   for method in r.permutation(['full','moments','random','sum']):
    ts=[]
    for rep in range(3):
     t=time.perf_counter_ns()
     if method=='full':Z=A@A.T;count=n
     else:
        if method=='moments':R=np.stack([np.ones(n),np.arange(n)],1)
        elif method=='random':R=r.integers(0,65536,(n,1)).astype(float)
        else:R=np.ones((n,1))
        Z,count=repair(A,C,R)
     ts.append((time.perf_counter_ns()-t)/1e6)
     rows.append([name,n,seed,faults,method,rep,ts[-1],count,int(not np.array_equal(Z,truth))])
a=pd.DataFrame(rows,columns='data n seed faults method rep ms repaired wrong'.split());a.to_csv('hpc.csv',index=False)
print(a.groupby(['data','method']).ms.median().unstack());print(a.groupby('method').wrong.sum())
