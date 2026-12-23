# XLII: dos bits, consultas A,B,C=A OR B, f mentiras. Valor minimax de coste limpio/certificado = 1+1/(3d), d=f+1.
# Se calcula por la formula de XLIV (coste limpio = historia + completar testigos) y programacion lineal propia sobre arboles de separacion.
import itertools,numpy as np
from scipy.optimize import linprog
X=[(0,0),(0,1),(1,0),(1,1)];Q={'A':lambda x:x[0],'B':lambda x:x[1],'C':lambda x:x[0]|x[1]}
def flip(x,i):y=list(x);y[i]^=1;return tuple(y)
def completar(x,H,d):   # minimo de consultas extra (repetibles) para que toda alternativa y difiera en >=d respuestas
    best=99
    for k in range(0,4*d+1):
        for c in itertools.combinations_with_replacement('ABC',k):
            L=list(H)+list(c)
            if all(sum(Q[q](x)!=Q[q](y) for q in L)>=d for y in X if y!=x):return k
def arboles(S):
    if len(S)==1:yield None;return
    for q in 'ABC':
        a=[x for x in S if Q[q](x)==0];b=[x for x in S if Q[q](x)==1]
        if a and b:
            for l in arboles(a):
                for r in arboles(b):yield (q,l,r)
def ruta(T,x):
    H=[]
    while T:H.append(T[0]);T=T[1+Q[T[0]](x)]
    return H
Ts=list(arboles(X))
for d in(1,2,3,4):
    C=[completar(x,[],d) for x in X];M=np.array([[(len(ruta(T,x))+completar(x,ruta(T,x),d))/c for T in Ts] for x,c in zip(X,C)])
    n=len(Ts);r=linprog([0]*n+[1],A_ub=np.hstack([M,-np.ones((4,1))]),b_ub=np.zeros(4),A_eq=[[1]*n+[0]],b_eq=[1],bounds=[(0,None)]*n+[(None,None)])
    print('f',d-1,'certificados',C,'valor',round(r.fun,9),'1+1/(3d)',round(1+1/(3*d),9))
