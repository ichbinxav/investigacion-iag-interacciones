import numpy as np
from scipy.integrate import solve_ivp
from itertools import product
rng=np.random.default_rng(29)
# learner sees trajectories only; generator supplies hidden dynamics
systems={'oscillator':lambda t,z:[z[1],-z[0]],'quartic':lambda t,z:[z[1],-z[0]**3],'exponential':lambda t,z:[z[0],-z[1]],'nonconservative':lambda t,z:[1+z[0],2*z[1]+z[0]]}
def trajectories(f,n):
 return [solve_ivp(f,[0,0.6],rng.uniform(-1,1,2),t_eval=np.linspace(0,.6,25),rtol=1e-11,atol=1e-13).y.T for _ in range(n)]
def matrix(ts,powers):
 return np.vstack([((z[:,0,None]**powers[:,0])*(z[:,1,None]**powers[:,1]))[1:]-((z[:,0,None]**powers[:,0])*(z[:,1,None]**powers[:,1]))[:1] for z in ts])
for name,f in systems.items():
 train,test=trajectories(f,12),trajectories(f,12)
 for d in range(1,7):
  p=np.array([(i,j) for i,j in product(range(d+1),repeat=2) if 0<i+j<=d]); a=matrix(train,p); _,s,v=np.linalg.svd(a,full_matrices=False); c=v[-1]; err=np.max(np.abs(matrix(test,p)@c));
  if s[-1]<1e-8 and err<1e-8:
   print(name,d,err,[(tuple(map(int,k)),round(float(x/max(abs(c))),5)) for k,x in zip(p,c) if abs(x)>1e-5]);break
 else: print(name,'no invariant accepted through degree 6')
