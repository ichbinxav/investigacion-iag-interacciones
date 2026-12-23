import numpy as np, scipy.sparse as sp
from scipy.optimize import linprog
n=70; b=np.r_[0,np.geomspace(.012,1,n)]
E=[(i,j) for i in range(n) for j in range(i+1,n+1)]; m=len(E)
Ae=np.zeros((n,m)); Au=np.zeros((n,m+2))
for k,(i,j) in enumerate(E):
    Ae[i,k]+=1
    if j<n: Ae[j,k]-=1
    Au[i:,k]=b[j]          # se compra b_j si b_i < d, con d=b_{i+1..n}
be=np.zeros(n);be[0]=1; Ae=np.c_[Ae,np.zeros((n,2))]
def val(mu,izq):
    M=Au.copy(); M[:,-2]=-1; M[:,-1]=-(b[:-1] if izq else b[1:])
    r=linprog(np.r_[np.zeros(m),1,mu],A_ub=sp.csr_matrix(M),b_ub=np.zeros(n),A_eq=sp.csr_matrix(Ae),b_eq=be,bounds=[(0,None)]*m+[(None,None),(0,None)],method="highs")
    return r.fun
for nom,izq in (("mu* >=",True),("mu* <=",False)):
    lo,hi=.15,.35
    for _ in range(9):
        x=(lo+hi)/2
        if val(x,izq)>.5: hi=x
        else: lo=x
    print(nom,round(lo if izq else hi,4),flush=True)
