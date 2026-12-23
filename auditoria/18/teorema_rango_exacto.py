"""Interacciones II, apartado 2: el maximo c se alcanza si y solo si n-t >= floor((t-1)/2) (antes solo se probaba para n>=2t).
Comprueba la construccion de INFORME.md con fracciones exactas (t=3..200) y por enumeracion de borrados (t<=8)."""
from fractions import Fraction as F
from itertools import combinations
from math import comb
def mundos(t):
    m=(t-1)//2
    if t%2:c=F(m*m,(m+1)**2);u=F(1,2*(m+1));alto=m+1
    else:c=F(m,m+2);u=F(1,2*(m+2));alto=m+2
    p=1-c-u;A={};B={}
    def pon(W,r,s,v):W[r,s]=W.get((r,s),0)+v
    for s in range(1,m+1):pon(A,0,s,c/m);pon(B,1,s-1,c/m)      # r=0, tamano s   <->  r=1, tamano s
    pon(A,m+1,0,p);pon(B,1,m,p)                                # tamano m+1
    pon(A,alto,t-alto,u);pon(B,t,0,u)                          # tamano t
    return m,c,A,B
for t in range(3,201):
    m,c,A,B=mundos(t);a=(t-1)**2//4;assert c==F(a,t+a)
    for W in (A,B):assert sum(W.values())==1 and all(v>=0 and 0<=r<=t and 0<=s<=m and r+s>=1 for (r,s),v in W.items())
    E=lambda W,f:sum(v*f(r,s) for (r,s),v in W.items())
    for f in (lambda r,s:r,lambda r,s:r*(r-1),lambda r,s:r*s,lambda r,s:s,lambda r,s:s*(s-1)):assert E(A,f)==E(B,f)
    assert all(E(A,lambda r,s:r+s==k)==E(B,lambda r,s:r+s==k) for k in range(1,t+m+1))
    assert E(A,lambda r,s:r==0)-E(B,lambda r,s:r==0)==c
for t in range(3,9):
    m,c,A,B=mundos(t);n=t+m
    def peso(W):return {T:W.get((r,s),0)/comb(t,r)/comb(m,s) for k in range(1,n+1) for T in combinations(range(n),k) for r in [sum(i<t for i in T)] for s in [k-r] if (r,s) in W}
    P,Q=peso(A),peso(B);R=lambda w,D:sum(v for T,v in w.items() if not D&set(T))
    for k in (1,2):
        for D in combinations(range(n),k):assert R(P,set(D))==R(Q,set(D))
    d=R(P,set(range(t)))-R(Q,set(range(t)));assert d==c;print('t',t,'n',n,'(antes hacia falta n>=',2*t,') diferencia',d)
print('t=3..200 correcto con fracciones exactas')
