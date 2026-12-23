import numpy as np
from scipy.linalg import qr
from itertools import product
rng=np.random.default_rng(42)
I=np.eye(2); X=np.array([[0,1],[1,0]]); Y=np.array([[0,-1j],[1j,0]]); Z=np.diag([1,-1]); p=[I,X,Y,Z]
P=[np.kron(a,b) for a,b in product(p,repeat=2)][1:]
states=[(I+s*a)/2 for a in p[1:] for s in [-1,1]]
R=[np.kron(a,b) for a,b in product(states,repeat=2)]
A=np.array([[np.trace(r@(1j*(h@o-o@h))).real for h in P] for r in R for o in P]); B=np.array([np.trace(r@o).real for r in R for o in P]); _,_,idx=qr(A.T,pivoting=True); idx=idx[:15]
# exact finite time evolution, binomial shot noise, independent measurements
from scipy.linalg import expm
for shots in [1000,10000,100000]:
 errors=[[],[]]; supports=[0,0]; t=.05
 for trial in range(50):
  c=np.zeros(15); active=rng.choice(15,3,replace=False); c[active]=rng.choice([-1,1],3)*rng.uniform(.5,1,3); H=sum(v*h for v,h in zip(c,P)); U=expm(-1j*H*t); V=U.conj().T
  evolved=[U@r@V for r in R]; back=[V@r@U for r in R]
  ep=np.array([np.trace(r@o).real for r in evolved for o in P]); em=np.array([np.trace(r@o).real for r in back for o in P]);
  for j,ix in enumerate([idx,np.arange(len(A))]):
   # equal total shot budget across designs
   N=shots*15//len(ix)
   plus=2*rng.binomial(N,np.clip((1+ep[ix])/2,0,1))/N-1; minus=2*rng.binomial(N,np.clip((1+em[ix])/2,0,1))/N-1
   est=np.linalg.lstsq(A[ix],(plus-minus)/(2*t),rcond=None)[0]; errors[j].append(np.linalg.norm(est-c)/np.linalg.norm(c)); supports[j]+=set(np.argsort(abs(est))[-3:])==set(active)
 print(shots,[(float(np.median(e)),s) for e,s in zip(errors,supports)])
print('rank',np.linalg.matrix_rank(A[idx]),'configurations',len(A))
