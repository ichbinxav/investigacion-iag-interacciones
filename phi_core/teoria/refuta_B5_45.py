"""Refutacion 45. (a) conjetura 'insistir es optimo' con estado reducido (m, c_1..c_b): exacto y polinomico, llega a n grandes.
(b) contraejemplo al teorema 1 si el buscador CONOCE la descripcion de la meta (toro 20x20)."""
import sys
from functools import lru_cache
sys.setrecursionlimit(10**6)
def dp(n,b):
    @lru_cache(None)
    def V(m,c):               # mejor adaptativo; c ordenado
        if m==0: return 0.
        r=[]
        for u in range(b):
            if c[u]<n-m and (u==0 or c[u]!=c[u-1]):
                p=m/(n-c[u]); d=tuple(sorted(c[:u]+(c[u]+1,)+c[u+1:],reverse=True))
                r.append(p*V(m-1,d)+(1-p)*V(m,d))
        return m/(n-1)+min(r) if r else 0.
    @lru_cache(None)
    def I(m,c):
        if m==0: return 0.
        for u in range(b):
            if c[u]<n-m:
                p=m/(n-c[u]); d=c[:u]+(c[u]+1,)+c[u+1:]; return m/(n-1)+p*I(m-1,d)+(1-p)*I(m,d)
        return 0.
    z=(0,)*b; return V(n-1,z),I(n-1,z)
for b,N in ((2,(3,4,5,6,8,10,15,20,30,40)),(3,(3,4,5,6,8,10,14)),(4,(3,4,5,6,8))):
    for n in N:
        v,i=dp(n,b); print('b',b,'n',n,'mejor %.6f insistir %.6f dif %.2e n/2 %.1f'%(v,i,i-v,n/2),flush=True)
L=20; c=[]
for g in range(1,L*L):
    x,y=divmod(g,L); c.append(min(x,L-x)+min(y,L-y))
print('toro 20x20, meta conocida por sus coordenadas: coste medio',sum(c)/len(c),'; el teorema 1 diria >= n/2 =',L*L/2)
