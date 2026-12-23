import numpy as np,pandas as pd,time,resource
from sklearn.datasets import load_digits
from sklearn.neural_network import MLPClassifier
X,y=load_digits(return_X_y=True)
model=MLPClassifier(hidden_layer_sizes=(256,128),random_state=8,max_iter=100).fit(X[:1400]/16,y[:1400])
print('accuracy',model.score(X[1400:]/16,y[1400:]))
quant=lambda a:np.rint(a*(127/abs(a).max()))
W=model.coefs_;H=np.maximum(0,(X[1400:]/16)@W[0]+model.intercepts_[0])
rng=np.random.default_rng(108)
def rand(a,b):return rng.integers(-127,128,(a,b)).astype(float)
rows=[]
for name,A,B in [('mlp1',X[1400:],quant(W[0])),('mlp2',quant(H),quant(W[1])),('square',rand(1024,1024),rand(1024,1024)),('wide',rand(512,256),rand(256,4096)),('thin',rand(4096,256),rand(256,32))]:
 truth=A@B;n,d=truth.shape
 for seed in range(10):
  for mode in ('clean','one','pairs','burst','hidden'):
   C=truth.copy();i=rng.choice(n,16,False);j=rng.integers(0,d-2,16)
   if mode=='one':C[i[0],j[0]]+=1
   if mode=='pairs':C[i,j]+=3;C[i,j+1]-=3
   if mode=='burst':C[:32,:16]+=5
   if mode=='hidden':C[i,j]+=1;C[i,j+1]-=2;C[i,j+2]+=1
   for method in rng.permutation(['full','proj','moments','own','detect','sign16']):
    Z=C.copy()
    t=time.perf_counter_ns()
    if method=='full':Z=A@B
    else:
     if method=='moments':R=np.stack([np.ones(d),np.arange(d)],1)
     elif method=='sign16':R=rng.integers(0,2,(d,16)).astype(float)
     else:R=rng.integers(0,65536,(d,1)).astype(float)
     bad=np.flatnonzero(np.any(Z@R!=A@(B@R),axis=1))
     if method=='detect':
        if len(bad):Z=A@B
     else:
        if method!='own':Z=Z.copy()
        if len(bad):Z[bad]=A[bad]@B
    ms=(time.perf_counter_ns()-t)/1e6
    rows.append([name,mode,seed,method,ms,int(not np.array_equal(Z,truth)),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss])
a=pd.DataFrame(rows,columns='task mode seed method ms wrong process_peak_KiB'.split());a.to_csv('compute.csv',index=False)
print(a.groupby(['task','method']).ms.median().unstack());print(a.groupby('method').wrong.sum())
