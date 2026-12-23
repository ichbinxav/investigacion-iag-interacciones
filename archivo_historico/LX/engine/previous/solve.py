import numpy as np, time,csv
from scipy.optimize import linprog
def decode(A,y,weight):
 m,n=A.shape
 B=np.c_[A,-A]
 c=np.ones(2*n)
 if weight:
    B=np.c_[B,np.eye(m),-np.eye(m)]
    c=np.r_[c,np.full(2*m,weight)]
 p=linprog(c,A_ub=np.vstack([B,-B]),b_ub=np.r_[y+1,-y+1],method='highs')
 if not p.success:return None
 x=p.x[:n]-p.x[n:2*n]
 j=np.where(abs(x)>40)[0]
 if len(j)>15:return None
 v=np.sign(x[j])*np.clip(abs(x[j]),80,120)
 D=A[:,j]
 for _ in range(3):
    i=np.argsort(abs(y-D@v))[:m-4]
    z=np.linalg.lstsq(D[i],y[i],rcond=None)[0]
    v=np.where(z>=0,1,-1)*np.clip(abs(z),80,120)
 return set(j) if sum(abs(y-D@v)>38.5)<=4 else None
def sample(s,k,mode):
 r=np.random.default_rng(s+k*100);x=np.zeros(256);j=r.choice(256,k,False);x[j]=r.choice([-1,1],k)*r.uniform(80,120,k)
 A=r.integers(2,size=(111,256)).astype(float);y=A@x+r.uniform(-1,1,111)
 i=r.choice(111,4,False)
 if mode==1:y[i]=r.choice([-1,1],4)*2000
 if mode==2:y[i]+=r.uniform(-120,120,4)
 if mode==3:
    i=r.choice(np.flatnonzero(A[:,j[0]]),4,False);y[i]-=x[j[0]]
 return A,y,set(j)
if __name__=='__main__':
 with open('trials.csv','w') as f:
    w=csv.writer(f);w.writerow('seed k mode weight abstain wrong ms'.split())
    for s in range(90000,90040):
     for k in (1,8,15):
      for mode in range(4):
       A,y,j=sample(s,k,mode)
       for b in (0,.25):
        t=time.perf_counter();a=decode(A,y,b)
        w.writerow([s,k,mode,b,int(a is None),int(a is not None and a!=j),1000*(time.perf_counter()-t)])
     f.flush()
