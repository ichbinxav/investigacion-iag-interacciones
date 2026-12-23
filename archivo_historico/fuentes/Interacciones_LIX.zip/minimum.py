"""MILP implementation. Numerical solver status is not a proof in exact arithmetic."""
import numpy as np
from scipy.optimize import milp,Bounds,LinearConstraint
def minimum(A,y,limit=None):
 m,n=A.shape
 y=np.clip(y,-1802,1802)
 I=np.eye(n);Z=np.zeros((n,m));E=np.eye(m)
 # x, positive, negative, row discarded
 B=np.block([[I,-120*I,80*I,Z],[-I,80*I,-120*I,Z],[0*I,I,I,Z],
             [A,0*A,0*A,-3602*E],[-A,0*A,0*A,-3602*E]])
 B=np.vstack([B,np.r_[np.zeros(n),np.ones(2*n),np.zeros(m)],np.r_[np.zeros(3*n),np.ones(m)]])
 hi=np.r_[np.zeros(2*n),np.ones(n),1+y,1-y,15,4]
 return milp(B[-2],integrality=np.r_[np.zeros(n),np.ones(2*n+m)],bounds=Bounds(np.r_[-120*np.ones(n),np.zeros(2*n+m)],np.r_[120*np.ones(n),np.ones(2*n+m)]),constraints=LinearConstraint(B,-np.inf,hi),options={'mip_rel_gap':0,**({} if limit is None else {'time_limit':limit})})
if __name__=='__main__':
 import time
 for n,k in [(12,3),(256,1),(256,8),(256,15)]:
    r=np.random.default_rng(59+k);A=r.integers(2,size=(80,n));x=np.zeros(n);j=r.choice(n,k,False);x[j]=r.uniform(80,120,k)*r.choice([-1,1],k);y=A@x+r.uniform(-1,1,80);y[:4]=2000
    t=time.perf_counter();p=minimum(A,y,4);print(n,k,p.status,p.fun,p.mip_dual_bound if hasattr(p,'mip_dual_bound') else None,time.perf_counter()-t,p.x is not None and set(np.flatnonzero(abs(p.x[:n])>40))==set(j),flush=True)
