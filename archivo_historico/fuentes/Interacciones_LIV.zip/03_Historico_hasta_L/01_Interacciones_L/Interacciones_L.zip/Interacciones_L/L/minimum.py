from scipy.linalg import hadamard
from scipy.optimize import linprog,milp,Bounds,LinearConstraint
from math import comb
import numpy as np
B=hadamard(256).astype(float)
for m in range(24,33):
 def K(i,j):return sum((-1)**r*comb(j,r)*comb(m-j,i-r) for r in range(i+1) if r<=j and i-r<=m-j)
 J=list(range(9,m-8))
 R=np.array([[K(i,j) for j in J] for i in range(2,m+1,2)])
 t=linprog(np.zeros(len(J)),A_ub=-R,b_ub=[2*comb(m,i) for i in range(2,m+1,2)],A_eq=[np.ones(len(J))],b_eq=[510],bounds=(0,None))
 print(m,t.success,flush=True)
 if not t.success:continue
 # Fix affine basis of selected rows
 lo=np.zeros(256);lo[[0]+[1<<i for i in range(8)]]=1
 res=milp(np.zeros(256),integrality=np.ones(256),bounds=Bounds(lo,1),constraints=LinearConstraint(B.T,np.r_[m,np.full(255,18-m)],np.r_[m,np.full(255,m-18)]),options={'time_limit':4})
 print(m,res.message,flush=True)
 if res.x is not None:
    ii=np.flatnonzero(res.x>.5)
    assert len(ii)==m and (m-abs(B[ii].sum(0)[1:]).max())>=18
    np.savetxt('minrows.txt',ii,fmt='%i')
    break
