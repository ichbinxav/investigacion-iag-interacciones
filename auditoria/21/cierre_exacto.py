"""Selector por cierre de LXIV, corregido: admite parejas con probabilidad cero y mas de 10 documentos.
Aritmetica entera exacta. Corte minimo sobre n+2 nodos (sin un nodo por pareja):
  2*P(S) = sum_{i en S} grado_i - peso de aristas entre S y su complemento."""
from fractions import Fraction
from collections import deque
import numpy as np
def _corte(n,ar,ter):
    """max sum ter_i x_i - sum cap*|x_i-x_j|; devuelve el MAYOR optimo."""
    s,t=n,n+1;g=[[] for _ in range(n+2)];to=[];cap=[]
    def arc(i,j,a,b):
        g[i].append(len(to));to.append(j);cap.append(a);g[j].append(len(to));to.append(i);cap.append(b)
    for i,j,w in ar:arc(i,j,w,w)
    for i,v in enumerate(ter):
        if v>0:arc(s,i,v,0)
        elif v<0:arc(i,t,-v,0)
    while True:
        niv=[-1]*(n+2);niv[s]=0;q=deque([s])
        while q:
            u=q.popleft()
            for e in g[u]:
                if cap[e] and niv[to[e]]<0:niv[to[e]]=niv[u]+1;q.append(to[e])
        if niv[t]<0:break
        it=[0]*(n+2)
        def baja(u,f):
            if u==t:return f
            while it[u]<len(g[u]):
                e=g[u][it[u]];v=to[e]
                if cap[e] and niv[v]==niv[u]+1:
                    r=baja(v,min(f,cap[e]))
                    if r:cap[e]-=r;cap[e^1]+=r;return r
                it[u]+=1
            return 0
        while baja(s,1<<200):pass
    # mayor optimo: complemento de lo que aun alcanza al sumidero
    llega={t};q=deque([t])
    while q:
        u=q.popleft()
        for e in g[u]:
            if cap[e^1] and to[e] not in llega:llega.add(to[e]);q.append(to[e])
    return frozenset(i for i in range(n) if i not in llega)
def criticos(n,a,b,w,c):
    """Valor critico exacto (Fraction) de cada documento. w enteros >=0, c enteros >0."""
    a,b,w,c=([int(x) for x in v] for v in (a,b,w,c))
    if min(c)<=0 or min(w)<0:raise ValueError('costes positivos y pesos no negativos')
    ar=[(i,j,v) for i,j,v in zip(a,b,w) if v];gr=[0]*n
    for i,j,v in ar:gr[i]+=v;gr[j]+=v
    P=lambda S:sum(v for i,j,v in ar if i in S and j in S);K=lambda S:sum(c[i] for i in S)
    r=[Fraction(0)]*n;cortes=0;pila=[(frozenset(),frozenset(range(n)))]
    while pila:
        X,Y=pila.pop();l=Fraction(P(Y)-P(X),K(Y)-K(X))
        for i in Y-X:r[i]=l
        if l==0 or len(Y-X)==1:continue
        p,q=l.numerator,l.denominator;cortes+=1
        S=_corte(n,[(i,j,q*v) for i,j,v in ar],[q*gr[i]-2*p*c[i] for i in range(n)])
        if q*P(S)-p*K(S)>q*P(X)-p*K(X):
            assert X<S<Y;pila+=[(X,S),(S,Y)]
    return r,cortes
def desde_probabilidades(a,b,w,c,escala=10**12):
    """Pesos decimales redondeados a 1/escala. El optimo es exacto para los pesos redondeados."""
    w=np.asarray(w,float);w=w/w.sum();return [float(x)/escala for x in criticos(len(c),a,b,np.rint(w*escala).astype(object),c)[0]]
