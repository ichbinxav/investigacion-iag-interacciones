import numpy as np
x=np.loadtxt('or.csv',delimiter=',')
s=np.loadtxt('sweep.csv',delimiter=',')
assert np.array_equal(s[:,[4,12,28,5,13,29]],x[:,:6])
j=s.sum(axis=0).argmin()
print('Google config, queries, XLV, reduction', j,s[:,j].sum(),x[:,-1].sum(),1-x[:,-1].sum()/s[:,j].sum())
v=np.add.reduceat(np.c_[s[:,j],x[:,-1]],np.arange(0,len(s),8),axis=0)
g=v[:,0]-v[:,1];rng=np.random.default_rng(45)
z=rng.choice([-1,1],(50000,len(g)))@g
r=v[rng.integers(len(v),size=(50000,len(v)))].sum(1)
print(np.quantile(1-r[:,1]/r[:,0],[.025,.975]),(1+(abs(z)>=abs(g.sum())).sum())/50001)
print('direct comparison with fixed inference', x[:,8].sum())
