import sys
sys.path[:0]=['engine','engine/previous']
import numpy as np,csv,time
from scipy.optimize import linprog
from fractions import Fraction as Q
import sense,legacy
from lp80 import hybrid
from fast import propose
from cap import risk
def exact(A,y,z,tol):
 j=np.flatnonzero(z)
 if not np.all(np.isfinite(z)) or len(j)>15 or not np.all((abs(z[j])>=80)&(abs(z[j])<=120)):return False
 vals=[Q(float(e)) for e in z[j]]
 return sum(abs(Q(float(v))-sum(a for a,b in zip(vals,row) if b))>tol for row,v in zip(A[:,j],y))<=4
def fit(A,y,z,K):
 j=np.flatnonzero(z)
 if len(j)>K:return None
 if len(j):
    sel=np.argsort(abs(A@z-y))[:-4]
    D=A[sel][:,j]*np.sign(z[j]);B=np.vstack([D,-D])
    p=linprog(np.r_[np.zeros(len(j)),1],A_ub=np.c_[B,-np.ones(len(B))],b_ub=np.r_[y[sel],-y[sel]],bounds=[(80,120)]*len(j)+[(0,1)])
    if not p.success:return None
    z=z.copy();z[j]=np.sign(z[j])*p.x[:-1]
 return set(j) if exact(A,y,z,1) else None
def route(A,y):
 for m,K in [(56,1),(78,9)]:
    z=(propose if m==56 else hybrid)(A[:m],y[:m])
    ans=fit(A[:m],y[:m],z,K)
    if ans is not None:return m,ans
 _,ans=legacy.verify(A,y)
 if ans is None:return 100,None
 j=list(ans)
 if not j:return 100,(set() if exact(A,y,np.zeros(256),1) else None)
 z=sense.fit(A,y,j);v=np.zeros(256);lo=np.where(z[j]>0,82,-118)
 u=np.clip((z[j]-lo)/9,0,4);v[j]=lo+9*np.floor(u)
 for i in [-1]+list(np.argsort(-(u-np.floor(u)))):
    if i!=-1:
        if u[i]==np.floor(u[i]):continue
        v[j[i]]+=9
    if exact(A,y,v,Q(77,2)):return 100,ans
 return 100,None
if __name__=='__main__':
 p=max(risk(56,s,1)+risk(78,s,9) for s in range(16))
 print(float(p),sense.bound(100),float(p)+sense.bound(100)[0],flush=True)
 with open('extended.csv','w') as f:
    out=csv.writer(f);out.writerow('seed k mode m abstain wrong ms'.split())
    for seed in range(8):
     for k in range(1,16):
        r=np.random.default_rng(610000+100*seed+k)
        x=np.zeros(256);j=r.choice(256,k,False);x[j]=r.choice([-1,1],k)*r.uniform(80,120,k)
        A=r.integers(2,size=(100,256)).astype(float);base=A@x+r.uniform(-.999,.999,100);i=r.choice(100,4,False)
        for mode in range(5):
            y=base.copy()
            if mode==1:y[i]=2000
            if mode==2:y[i]+=r.uniform(-120,120,4)
            if mode==3:y[i]-=A[i,j[0]]*x[j[0]]
            if mode==4:y[i]*=-1
            t=time.perf_counter();m,a=route(A,y)
            out.writerow([seed,k,mode,m,int(a is None),int(a is not None and a!=set(j)),1000*(time.perf_counter()-t)])
        f.flush()
