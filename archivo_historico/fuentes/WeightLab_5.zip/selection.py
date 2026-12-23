import numpy as np
def results(indices):
 a=np.concatenate([np.loadtxt('kv'+str(i)+'.csv',delimiter=',') for i in indices])
 base=a[a[:,3]==-1]
 sink=np.concatenate([np.loadtxt('sink'+str(i or 0)+'.csv',delimiter=',') for i in indices])
 for name,v in [('base',base),('first8',sink),('exact',a[a[:,3]==0]),('penalty',a[a[:,3]==.001]),('L5',np.where((base[:,0]==5)[:,None],a[a[:,3]==0],base)),('gate',np.where((base[:,4]>1)[:,None],a[a[:,3]==.001],base))]:
    print(name,len(v),np.round(v[:,4:].mean(0),6),np.median(v[:,5]),np.sum(v[:,5]<base[:,5]),np.sum(v[:,5]>base[:,5]))
results(['']);results([4,8,12])
