"""Numerical port of SHSI.m and a sensor budget policy on AdaHSI's central crop."""
import numpy as np,scipy.io as io
from scipy.linalg import hadamard
Y=io.loadmat('AdaHSI-main/data/patch_9.mat')['ir'][28:92,28:92,:].astype(float)
Y/=Y.max()
rng=np.random.default_rng(45)
x=Y.reshape(4096,-1)[rng.permutation(4096)].reshape(64,64,-1)
h=hadamard(64).astype(float)
p=(1+h)@x/2;n=(1-h)@x/2
for snr in [np.inf,40,30,20]:
 sig=[np.sqrt(np.mean(m*m,axis=(0,1),keepdims=True))*10**(-snr/20) for m in (p,n)]
 a,b=[m+rng.normal(size=m.shape)*sigma for m,sigma in zip((p,n),sig)]
 for name,z in [('pairs',a-b),('single',np.concatenate([a[:,:1],2*a[:,1:]-a[:,:1]],axis=1))]:
    err=np.mean((h@z/64-x)**2,axis=(0,1))
    v=(sig[0]**2+sig[1]**2)/64 if name=='pairs' else 316*sig[0]**2/4096
    print(snr,name,np.sqrt(err.mean()),'pred',np.sqrt(v.mean()))
 # equipment supplies RMS per arm. Choose minimum cost meeting a target in expectation.
 budget=.03
 ok1=316*sig[0]**2/4096<=budget**2
 ok2=(sig[0]**2+sig[1]**2)/64<=budget**2
 print('counts single,pairs,abstain',ok1.sum(),(~ok1&ok2).sum(),(~ok1&~ok2).sum())
