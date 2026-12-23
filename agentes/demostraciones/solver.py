"""Minimax exacto con coste por pregunta. No usa ninguna formula del informe.
Estado: mentiras que le quedan a cada mundo (-1 = descartado). Una pregunta es la tupla de respuestas de cada mundo.
Respuestas que no coinciden con ningun mundo se omiten: dejan un estado menor componente a componente, nunca peor para quien pregunta."""
import itertools as it
from functools import lru_cache
INF=float('inf')
def minimax(tablas,costes,f,una_vez=False):
    n=len(tablas[0]);K=len(tablas)
    @lru_cache(None)
    def V(e,libres):
        if sum(r>=0 for r in e)<=1:return 0
        best=INF
        for q in range(K):
            if una_vez and not libres>>q&1:continue
            t=tablas[q]
            ys={t[w] for w in range(n) if e[w]>=0}
            if len(ys)<2:continue            # inutil: el adversario contesta lo unico posible y nada cambia
            peor=0;l=libres&~(1<<q) if una_vez else 0
            for y in ys:
                h=tuple(r if r<0 else r-(t[w]!=y) for w,r in enumerate(e))
                v=costes[q]+V(h,l)
                if v>peor:peor=v
                if peor>=best:break
            if peor<best:best=peor
        return best
    return V((f,)*n,(1<<K)-1 if una_vez else 0)
def cobertura(n,sets,costes,r,una_vez=False):
    """coste minimo de un multiconjunto (o conjunto, si una_vez) que cubre r veces cada elemento 0..n-1; Dijkstra/PD"""
    import heapq
    if una_vez:
        best=INF
        for k in range(1<<len(sets)):
            s=[i for i in range(len(sets)) if k>>i&1]
            if all(sum(e in sets[i] for i in s)>=r for e in range(n)):best=min(best,sum(costes[i] for i in s))
        return best
    ini=(0,)*n;fin=(r,)*n;d={ini:0};h=[(0,ini)]
    while h:
        c,s=heapq.heappop(h)
        if s==fin:return c
        if c>d[s]:continue
        for q,k in zip(sets,costes):
            u=tuple(min(r,v+(i in q)) for i,v in enumerate(s))
            if u!=s and c+k<d.get(u,INF):d[u]=c+k;heapq.heappush(h,(c+k,u))
    return INF
def tabla(S,q):return tuple(tuple(x[i] for i in q) for x in S)
def T(tablas,costes,x,r):
    """T_r(x): cobertura minima r veces de los demas mundos por preguntas que los separan de x"""
    o=[w for w in range(len(tablas[0])) if w!=x]
    return cobertura(len(o),[{j for j,w in enumerate(o) if t[w]!=t[x]} for t in tablas],costes,r)
def estrella(S):
    s=set(S);m=len(S[0]);
    return any(all(any(sum(a!=b for a,b in zip(x,y))==1 and x[i]!=y[i] for y in s) for i in range(m)) for x in s)
