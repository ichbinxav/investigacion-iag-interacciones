import numpy as np
def load(b):return np.concatenate([np.loadtxt(f'test{b}_{i}.csv',delimiter=',') for i in range(0,24,4)])
a=load(2);base=a[a[:,3]==-1]
idx=np.random.default_rng(42).integers(24,size=(20000,24))
for name,v in [('base',base),('four',load(4)),('exact',a[a[:,3]==0]),('penalty',a[a[:,3]==.001]),('L5',np.where((base[:,0]==5)[:,None],a[a[:,3]==0],base)),('gate',np.where((base[:,4]>1)[:,None],a[a[:,3]==.001],base))]:
 def group(x):return x.reshape(6,3,4,8).mean((1,3)).ravel()[idx].mean(1)
 print(name,len(v),np.round(v[:,4:].mean(0),6),np.median(v[:,5]),np.sum(v[:,5]<base[:,5]),np.sum(v[:,5]>base[:,5]),[np.percentile(100*(group(v[:,j])/group(base[:,j])-1),[2.5,97.5]) for j in [5,6]])
