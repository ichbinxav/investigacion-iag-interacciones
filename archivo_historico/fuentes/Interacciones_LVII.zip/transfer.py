import numpy as np,pandas as pd,time
from sklearn import datasets as ds
def repair(A,B,C,R):
 d=C@R-A@(B@R)
 j=np.flatnonzero((d!=0).any(axis=1));Z=C.copy()
 if len(j):Z[j]=A[j]@B
 return Z,len(j)
rows=[]
for name in ['digits','wine','iris','breast_cancer','diabetes']:
 data=getattr(ds,'load_'+name)();X=data.data
 A=np.rint(127*(X-X.min(0))/np.maximum(np.ptp(X,axis=0),1e-12)).astype(float)
 n=len(A)
 if name=='digits':B=A.T # all pair similarities
 if name=='breast_cancer':B=np.stack([A[data.target==i].sum(0) for i in [0,1]],1) # class totals
 if name=='iris':B=np.eye(3)[data.target];A=A.T # features by class
 if name=='wine':A=(A>=64).astype(float).T;B=A.T # feature cooccurrence
 if name=='diabetes':B=np.c_[A,data.target];A=A.T # normal equations
 n=len(A);d=B.shape[1];truth=A@B
 assert abs(truth).max()*d*65535<2**53
 for seed in range(10):
  for faults in [0,1,15,-15]:
   r=np.random.default_rng(550+seed);C=truth.copy();i=r.choice(n,min(n,abs(faults)),False);j=r.integers(d,size=len(i));C[i,j]+=100
   if faults<0:C[i,(j+1)%d]-=100
   for method in r.permutation(['full','moments','random','sum']):
    ts=[]
    for rep in range(3):
     t=time.perf_counter_ns()
     if method=='full':Z=A@B;count=n
     else:
        if method=='moments':R=np.stack([np.ones(d),np.arange(d)],1)
        elif method=='random':R=r.integers(0,65536,(d,1)).astype(float)
        else:R=np.ones((d,1))
        Z,count=repair(A,B,C,R)
     ts.append((time.perf_counter_ns()-t)/1e6)
     rows.append([name,n,seed,faults,method,rep,ts[-1],count,int(not np.array_equal(Z,truth))])
a=pd.DataFrame(rows,columns='data n seed faults method rep ms repaired wrong'.split());a.to_csv('transfer.csv',index=False)
print(a.groupby(['data','method']).ms.median().unstack());print(a.groupby('method').wrong.sum())
