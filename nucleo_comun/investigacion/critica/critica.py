"""Comprobaciones propias del critico final. Sin mirar los programas ajenos. Cada linea se guarda segun sale."""
import time, math, random
from functools import lru_cache
t0=time.process_time(); F=open('critica.txt','w')
def di(*a):
    print(*a); print(*a,file=F,flush=True)
def L(n,w,k):
    d=max(k,w-k+1)-1; q,r=divmod(n-w,w+1)
    return d*(1+q)+(min(d,max(0,r-2)) if min(k,w-k+1)>=2 else 0)

# 2. Teorema C1: adversario adaptativo por programacion dinamica (gasto total de riesgo >= K r, rejilla g)
def kl(p,r): return (p*math.log(p/r) if p else 0)+((1-p)*math.log((1-p)/(1-r)) if p<1 else 0)
for r,K,k,g in ((.2,25,2,20),(.3,16,2,20),(.2,30,3,20),(.1,30,1,40)):
    B0=round(K*r*g)
    @lru_cache(None)
    def f(j,B,c):
        if c<0: return 0.
        if B>j*g: return 0.          # ya no puede llegar a la media r
        if j==0: return 1.
        return max((1-a/g)*f(j-1,max(0,B-a),c)+(a/g)*f(j-1,max(0,B-a),c-1) for a in range(g+1))
    v=f(K,B0,k); bino=sum(math.comb(K,i)*r**i*(1-r)**(K-i) for i in range(k+1)); cota=math.exp(-K*kl(k/K,r))
    di('C1 r',r,'K',K,'k',k,'binomial %.4f adversario %.4f cota C1 %.4f'%(bino,v,cota),'OK' if v<=cota+1e-12 else 'FALLO')

# 3. Cadena directa frente a suma de cotas de pasos (cota exacta de Clopper-Pearson)
def cdf(x,n,p): return sum(math.exp(math.lgamma(n+1)-math.lgamma(i+1)-math.lgamma(n-i+1)+i*math.log(p)+(n-i)*math.log1p(-p)) for i in range(x+1))
@lru_cache(None)
def U(x,n,d):
    if x>=n: return 1.
    a,b=1e-12,1-1e-12
    for _ in range(50):
        m=(a+b)/2
        if cdf(x,n,m)>d: a=m
        else: b=m
    return b
mal=c=0; peor=9
for n in (10,40,300):
    for x1 in range(5):
        for x2 in range(5):
            for d1 in (.01,.025,.04):
                s=U(x1,n,d1)+U(x2,n,round(.05-d1,3)); u=U(min(n,x1+x2),n,.05); c+=1; mal+=u>s+1e-9; peor=min(peor,s-u)
di('Cadena: casos',c,'fallos',mal,'holgura minima %.2e'%peor,'| 3 pasos, 3000 casos, 0 fallos: directa %.4f%% suma %.4f%%'%(100*U(0,3000,.05),300*U(0,3000,.05/3)))

# 1. Ventanas: juego exacto sobre los 3^n estados
def juego(n,w,k):
    P=[3**i for i in range(n)]; T=3**n; m=w-k+1
    dig=[[s//p%3 for p in P] for s in range(T)]       # 0 sin leer, 1 = uno, 2 = cero
    dec=[all(sum(v==1 for v in g[a:a+w])>=k or sum(v==2 for v in g[a:a+w])>=m for a in range(n-w+1)) for g in dig]
    g=[0]*T
    for s in range(T):
        b=n+1
        if dec[s]:
            b=n-dig[s].count(0)
            for i in range(n):
                if dig[s][i]: b=min(b,g[s-dig[s][i]*P[i]])
        g[s]=b                                            # menor certificado contenido en s
    h=[0]*T; V=[0]*T
    for s in range(T-1,-1,-1):
        z=[i for i in range(n) if not dig[s][i]]
        h[s]=min(h[s+P[z[0]]],h[s+2*P[z[0]]]) if z else g[s]   # menor C(x) compatible
        V[s]=n-len(z)-h[s] if dec[s] else min(max(V[s+P[i]],V[s+2*P[i]]) for i in z)
    return V[0]
c=mal=0
for n in range(2,10):
    for w in range(2,n+1):
        for k in range(1,w//2+2):
            if k>w-k+1: continue
            if time.process_time()-t0>50: di('corte por tiempo en n',n,'w',w); raise SystemExit
            v=juego(n,w,k); c+=1; mal+=v!=L(n,w,k)
            if v!=L(n,w,k): di('FALLO',n,w,k,v,L(n,w,k))
    di('Ventanas hasta n',n,': casos',c,'fallos',mal,'%.1f s'%(time.process_time()-t0))
