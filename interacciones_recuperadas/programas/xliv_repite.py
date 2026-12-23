# Tabla de XLIV (n=2,3,4; B=n) con metodo propio: juego de suma cero, generacion de columnas, mejor respuesta por programacion dinamica.
import sys,itertools,time,numpy as np
from fractions import Fraction as F
from functools import lru_cache
from scipy.optimize import linprog
def juego(n,d):
    X=list(range(2**n));Q=[sum(1<<i for i in range(a,b)) for a in range(n) for b in range(a+1,n+1)];nq=len(Q)
    A=[[int(bool(x&q)) for x in X] for q in Q]
    def deuda(x,H):  # testigos que faltan: d por cada uno; en rachas de ceros, maximo de deuda (B=n: un solo punto por racha)
        c=[sum(A[j][x]!=A[j][x^(1<<i)] for j in H) for i in range(n)];t=0;i=0
        while i<n:
            if x>>i&1:t+=max(0,d-c[i]);i+=1
            else:
                m=0
                while i<n and not x>>i&1:m=max(m,d-c[i]);i+=1
                t+=m
        return t
    C=[deuda(x,()) for x in X]
    def mejor(p):
        @lru_cache(None)
        def v(S,H):
            if len(S)==1:return (p[S[0]]*(len(H)+deuda(S[0],H))/C[S[0]],None)
            b=(9e9,None)
            for j in range(nq):
                a0=tuple(x for x in S if not A[j][x]);a1=tuple(x for x in S if A[j][x])
                if a0 and a1:
                    K=tuple(sorted(H+(j,)));w=v(a0,K)[0]+v(a1,K)[0]
                    if w<b[0]-1e-13:b=(w,j)
            return b
        col=[0]*len(X)
        def baja(S,H):
            j=v(S,H)[1]
            if j is None:col[S[0]]=(len(H)+deuda(S[0],H))/C[S[0]];return
            K=tuple(sorted(H+(j,)));baja(tuple(x for x in S if not A[j][x]),K);baja(tuple(x for x in S if A[j][x]),K)
        r=v(tuple(X),())[0];baja(tuple(X),());return r,col
    cols=[mejor([1/len(X)]*len(X))[1]];lb=0;t0=time.time()
    while True:
        M=np.array(cols).T;k=M.shape[1]
        r=linprog([0]*k+[1],A_ub=np.hstack([M,-np.ones((len(X),1))]),b_ub=np.zeros(len(X)),A_eq=[[1]*k+[0]],b_eq=[1],bounds=[(0,None)]*k+[(None,None)],method='highs')
        p=-r.ineqlin.marginals;p=np.maximum(p,0);p/=p.sum();val,c=mejor(list(p));lb=max(lb,val)
        if r.fun-lb<1e-9 or time.time()-t0>50:return lb,r.fun,k
        cols.append(c)
T={2:['4/3','7/6','10/9','13/12'],3:['13/9','19/16','9/8','35/32'],4:['44/29','49/40','23/20','89/80']}
n,f=int(sys.argv[1]),int(sys.argv[2]);a,b,k=juego(n,f+1);print(f'n={n} f={f} inferior {a:.9f} superior {b:.9f} XLIV {T[n][f]} = {float(F(T[n][f])):.9f} {"IGUAL" if abs(a-F(T[n][f]))<1e-7 and abs(b-F(T[n][f]))<1e-7 else "?"} ({k} arboles)')
