import numpy as np, time,csv
from scipy.optimize import linprog
def raw(A,y,weight):
 m,n=A.shape
 B=np.c_[A,-A]
 c=np.ones(2*n)
 if weight:
    B=np.c_[B,np.eye(m),-np.eye(m)]
    c=np.r_[c,np.full(2*m,weight)]
 p=linprog(c,A_ub=np.vstack([B,-B]),b_ub=np.r_[y+1,-y+1],method='highs')
 if not p.success:return None
 x=p.x[:n]-p.x[n:2*n]
 return x
from sense import accept,fit
def rescue(A,y):
 for weight in (.1,.5):
    x=raw(A,y,weight)
    if x is None:continue
    for s in range(15,0,-1):
        a=accept(A,y,fit(A,y,np.argsort(-abs(x))[:s]))
        if a is not None:return a
 return None
