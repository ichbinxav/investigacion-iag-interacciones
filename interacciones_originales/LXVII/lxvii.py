"""LXVII. Lecturas binarias exactas por callback. Sin historial."""
from collections import deque

def umbral(costes,k,leer):
    n=len(costes)
    if not 1<=k<=n or any(not 0<c<float('inf') for c in costes):
        raise ValueError('umbral o coste')
    falta=[n-k+1,k]
    testigos=[[],[]]
    for i in sorted(range(n),key=costes.__getitem__):
        v=int(leer(i))
        testigos[v].append(i)
        falta[v]-=1
        if not falta[v]:
            return v,testigos[v]

def ventanas(n,w,k,leer):
    """Produce (decisión, lecturas acumuladas) con memoria O(w)."""
    if not 1<k<w<=n: raise ValueError('requiere umbral intermedio')
    libres=deque()
    vistos={}
    cnt=[0,0]
    q=0
    for j in range(n):
        if j-w in vistos: cnt[vistos.pop(j-w)]-=1
        if libres and libres[0]<=j-w: libres.popleft()
        libres.append(j)
        if j+1<w: continue
        while cnt[1]<k and cnt[0]<w-k+1:
            i=libres.pop()
            v=int(leer(i))
            vistos[i]=v
            cnt[v]+=1
            q+=1
        yield int(cnt[1]>=k),q

def limite(n,w,k):
    if not 1<k<w<=n: raise ValueError
    d=max(w-k,k-1)
    q,r=divmod(n-w,w+1)
    return d*(1+q)+min(d,max(0,r-2))
