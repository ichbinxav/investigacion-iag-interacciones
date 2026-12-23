# Valor exacto con azar en los bordes (k=1): politica y adversario racionales, comprobados con fracciones.
import itertools,sys,time
from fractions import Fraction as F
from functools import lru_cache
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import lil_matrix
f=open('bordes.txt','w')
def p(*a): print(*a); print(*a,file=f,flush=True)
def caso(n,w):
    X=list(itertools.product((0,1),repeat=n)); V=[range(i,i+w) for i in range(n-w+1)]
    dec=lambda e:all(any(e[i]==1 for i in v) or all(e[i]==0 for i in v) for v in V)
    M=list(itertools.product((0,1),repeat=n))
    C={x:min(sum(m) for m in M if dec([x[i] if m[i] else None for i in range(n)])) for x in X}
    E=[]; vis=set(); pila=[(None,)*n]
    while pila:
        e=pila.pop()
        if e in vis or dec(e): continue
        vis.add(e); E.append(e)
        for i in range(n):
            if e[i] is None: pila+= [e[:i]+(b,)+e[i+1:] for b in (0,1)]
    var={(e,i):k for k,(e,i) in enumerate((e,i) for e in E for i in range(n) if e[i] is None)}
    T=len(var); A=lil_matrix((len(E),T+1)); b=np.zeros(len(E)); b[0]=1
    for r,e in enumerate(E):
        for i in range(n):
            if e[i] is None: A[r,var[e,i]]=1
            else:
                q=e[:i]+(None,)+e[i+1:]
                if (q,i) in var: A[r,var[q,i]]=-1
    U=lil_matrix((len(X),T+1)); 
    for r,x in enumerate(X):
        for (e,i),v in var.items():
            if all(a is None or a==c for a,c in zip(e,x)): U[r,v]=1
        U[r,T]=-1
    c=np.zeros(T+1); c[T]=1
    s=linprog(c,A_ub=U.tocsr(),b_ub=[C[x] for x in X],A_eq=A.tocsr(),b_eq=b,bounds=[(0,None)]*(T+1),method='highs-ds')
    y=-s.ineqlin.marginals
    for D in (60,300,2000,20000,10**6):
        # politica: probabilidades racionales en cada estado; vale siempre como politica
        sup=[F(0)]*len(X); al={E[0]:F(1)}; orden=sorted(E,key=lambda e:sum(a is not None for a in e)); re={}
        for e in orden:
            z=[(i,F(float(s.x[var[e,i]])).limit_denominator(D)) for i in range(n) if e[i] is None]; z=[(i,max(F(0),v)) for i,v in z]; t=sum(v for _,v in z)
            z=[(i,v/t) for i,v in z] if t else [(z[0][0],F(1))]
            m=al.get(e,F(0))
            if not m: continue
            re[e]=m
            for i,v in z:
                if v:
                    for bb in (0,1):
                        g=e[:i]+(bb,)+e[i+1:]
                        if not dec(g): al[g]=al.get(g,F(0))+m*v
        for r,x in enumerate(X): sup[r]=sum(m for e,m in re.items() if all(a is None or a==c0 for a,c0 in zip(e,x)))-C[x]
        yq=[max(F(0),F(float(v)).limit_denominator(D)) for v in y]; t=sum(yq); yq=[v/t for v in yq]
        P=[(x,v) for x,v in zip(X,yq) if v]
        @lru_cache(None)
        def mejor(e):                # lecturas que faltan, ponderadas, del mejor arbol
            if dec(e): return F(0)
            m=sum(v for x,v in P if all(a is None or a==c0 for a,c0 in zip(e,x)))
            if not m: return F(0)
            return m+min(sum(mejor(e[:i]+(bb,)+e[i+1:]) for bb in (0,1)) for i in range(n) if e[i] is None)
        inf=mejor(E[0])-sum(v*C[x] for x,v in P)
        if max(sup)==inf: break
    G=(w-1)*((n+1)//(w+1))
    p('n',n,'w',w,'G/2',F(G,2),'inferior',inf if max(sup)==inf else float(inf),'superior',max(sup) if max(sup)==inf else float(max(sup)),'EXACTO' if max(sup)==inf else 'sin cerrar','| mayor que G/2:',inf>F(G,2))
t0=time.time()
for n,w in ((2,2),(3,2),(4,2),(5,2),(4,3),(5,3),(5,4),(6,5),(6,4),(6,3),(6,2)):
    if time.time()-t0>25: p('tiempo agotado antes de',n,w); break
    caso(n,w)
