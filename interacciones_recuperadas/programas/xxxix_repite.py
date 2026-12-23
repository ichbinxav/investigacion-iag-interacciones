# XXXIX: W(n,f)=(f+1)n+f. Juego exacto propio: consultas OR de cualquier intervalo, hasta f respuestas falsas, identificar x.
import sys
from functools import lru_cache
def W(n,f):
    X=range(2**n);Q=[sum(1<<i for i in range(a,b)) for a in range(n) for b in range(a+1,n+1)];R=[[int(bool(x&q)) for x in X] for q in Q]
    @lru_cache(None)
    def puede(e,h):   # e: mentiras gastadas si la verdad es x (f+1 = descartado); se puede acabar en h consultas?
        v=[x for x in X if e[x]<=f]
        if len(v)<=1:return True
        if h==0:return False
        from math import comb
        if sum(sum(comb(h,j) for j in range(min(f-e[x],h)+1)) for x in v)>2**h:return False
        for r in R:
            a=tuple(min(f+1,e[x]+(r[x]!=0)) for x in X);b=tuple(min(f+1,e[x]+(r[x]!=1)) for x in X)
            if puede(a,h-1) and puede(b,h-1):return True
        return False
    h=0
    while not puede((0,)*2**n,h):h+=1
    return h
for n,f in [(1,0),(1,1),(1,2),(1,3),(2,0),(2,1),(2,2),(3,0),(3,1)]:print(n,f,'juego',W(n,f),'formula',(f+1)*n+f,flush=True)
