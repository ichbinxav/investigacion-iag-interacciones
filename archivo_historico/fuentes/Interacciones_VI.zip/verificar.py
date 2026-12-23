import numpy as np
for path in ('','residual/'):
 F=np.load(path+'modelo.npz')['F']
 dp=np.array([0])
 for f in F:
  c=[int(np.ptp(f)),min(np.ptp(f,axis=0).max(),np.ptp(f,axis=1).max()),0]
  r=np.full(len(dp)+2,10**14)
  for j in range(3): r[j:j+len(dp)]=np.minimum(r[j:j+len(dp)],dp+c[j])
  dp=r
 for t in (0,.25,.5,1,2,4,8):
  u,l=np.loadtxt(path+'seleccion_'+str(t)+'.csv',delimiter=',',dtype=int).T
  k=np.flatnonzero(dp<=2e6*t)[0]
  w=sum(0 if i==2 else np.ptp(f) if not i else np.ptp(f,axis=int(j)).max() for f,i,j in zip(F,u,l))
  assert u.sum()==k and w<=2e6*t
  print(path,t,k,dp[k]/2e6,dp[k-1]/2e6 if k else '-',w/2e6,len(set((2*i+(1-j))%8 for i,(v,j) in enumerate(zip(u,l)) if v==1)|set((2*i+j)%8 for i,v in enumerate(u) if v==2 for j in range(2))))
