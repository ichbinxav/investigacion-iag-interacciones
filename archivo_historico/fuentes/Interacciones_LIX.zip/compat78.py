from lp80 import hybrid
from sense import fit
import numpy as np,csv,time
from scipy.optimize import linprog
def compatible(A,y,z):
 j=np.flatnonzero(z)
 if not len(j):return z if (abs(y)>1).sum()<=4 else None
 D=A[:,j]*np.sign(z[j]);idx=np.argsort(abs(A@z-y))[:len(y)-4]
 p=linprog(np.zeros(len(j)),A_ub=np.vstack([D[idx],-D[idx]]),b_ub=np.r_[y[idx]+1,1-y[idx]],bounds=(80,120))
 if not p.success:return None
 v=np.zeros(256);v[j]=p.x*np.sign(z[j])
 return v if (abs(y-A@v)>1+1e-7).sum()<=4 else None
def test(s,k,mode):
 r=np.random.default_rng(s+k*100);x=np.zeros(256);j=r.choice(256,k,False);x[j]=r.choice([-1,1],k)*r.uniform(80,120,k)
 A=r.integers(2,size=(80,256)).astype(float);y=A@x+r.uniform(-1,1,80);i=r.choice(80,4,False)
 if mode==1:y[i]=2000
 if mode==2:y[i]+=r.uniform(-120,120,4)
 if mode==3:y[i]-=A[i,j[0]]*x[j[0]]
 if mode==4:y[i]*=-1
 t=time.perf_counter();z=hybrid(A,y);v=compatible(A,y,z)
 return [s,k,mode,int(v is not None),int(v is not None and set(np.flatnonzero(v))!=set(j)),1000*(time.perf_counter()-t)]
if __name__=='__main__':
 with open('feasible.csv','w') as f:
    w=csv.writer(f);w.writerow('seed k mode feasible wrong ms'.split())
    for s in range(114000,114025):
     for k in (1,8,15):
      for mode in range(5):w.writerow(test(s,k,mode))
     f.flush()
