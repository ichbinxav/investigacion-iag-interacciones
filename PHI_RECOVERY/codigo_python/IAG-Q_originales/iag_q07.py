import numpy as np
from scipy.linalg import expm
from scipy.optimize import least_squares
from itertools import product
I=np.eye(2); X=np.array([[0,1],[1,0]]); Y=np.array([[0,-1j],[1j,0]]); Z=np.diag([1,-1]); P=[I,X,Y,Z]
ops=np.array([np.kron(P[a],P[b]) for a,b in product(range(4),repeat=2) if a or b]); rng=np.random.default_rng(42)
# Short-time derivatives: d<O>/dt = i<[H,O]>; exact simulated expectations.
states=rng.normal(size=(24,4))+1j*rng.normal(size=(24,4)); states/=np.linalg.norm(states,axis=1)[:,None]
A=np.array([[np.real(1j*np.vdot(s,(h@o-o@h)@s)) for h in ops] for s in states for o in ops]);
# Pivoted QR selects independent measurement settings without knowing coefficients.
from scipy.linalg import qr
_,_,p=qr(A.T,pivoting=True,mode='economic'); chosen=p[:15]; errors=[]; pred=[]
for _ in range(100):
 c=np.zeros(15); ids=rng.choice(15,3,replace=False); c[ids]=rng.uniform(-1,1,3); b=A@c; fit=np.linalg.solve(A[chosen],b[chosen]); errors.append(np.max(abs(fit-c))); pred.append(np.max(abs(A@fit-b)))
print('rank',np.linalg.matrix_rank(A[chosen]),'settings',len(A),len(chosen),'max coefficient error',max(errors),'max prediction error',max(pred),'condition',np.linalg.cond(A[chosen]))
# finite difference and noisy derivative sensitivity
for dt in [0.01,0.001]:
 c=np.zeros(15); c[[0,5,14]]=[.3,-.7,.5]; H=np.einsum('i,ijk->jk',c,ops); U=expm(-1j*H*dt); V=U.conj().T
 b=[]
 for idx in chosen:
  s=states[idx//15]; o=ops[idx%15]; b.append(np.real(np.vdot(U@s,o@(U@s))-np.vdot(V@s,o@(V@s)))/(2*dt))
 print('dt',dt,'coefficient error',max(abs(np.linalg.solve(A[chosen],b)-c)))
