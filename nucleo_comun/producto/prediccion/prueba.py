import json, math, random, itertools
from functools import lru_cache
out=open('resultados.jsonl','w')
def g_(o): out.write(json.dumps(o)+'\n'); out.flush(); print(o,flush=True)

# --- 1. exhaustivo: monedero y cota inferior (enteros para evitar redondeo)
def monedero(sec,e,L,g):
    W=0;no=0;ok=True;peor=0
    for x in sec:
        if W+e>=L: W+=e+(g if x else -L)
        else: W+=e;no+=1
        ok&=W>=0
    return ok,no
malos=0;n=0
for e,L,g in [(1,20,80),(1,5,5),(1,3,7),(2,7,2),(3,8,30),(1,4,100),(5,5,5)]:
    for T in (1,5,12):
        for s in itertools.product((0,1),repeat=T):
            ok,no=monedero(s,e,L,g);n+=1
            if not ok or no*L>T*(L-e)+L: malos+=1
g_(dict(p='exhaustivo',secuencias=n,incumplen=malos))

# --- 2. comparación
def corre(sec,L,g,eps,rng):
    T=len(sec);eta=math.sqrt(8*math.log(2)/T)/(L+g)
    r=dict(siempre=0.,monedero=0.,marcador=0.,hedge=0.);W=0;D=0.;peor=0
    for x in sec:
        z=g if x else -L
        r['siempre']+=z
        if W+eps>=L-1e-12: r['monedero']+=z;W+=z
        W+=eps
        if D>=0: r['marcador']+=z
        if rng.random()<1/(1+math.exp(max(-700,min(700,-eta*D)))): r['hedge']+=z
        D+=z
    return {k:round(100*v/T,2) for k,v in r.items()}
T=5000
for a in (.05,.2,.5):
    L,g=a,1-a
    for q in (0.,.1,.3,.6,.9,1.):
        rs=[]
        for sem in range(3):
            rng=random.Random(sem);rs.append(corre([rng.random()<q for _ in range(T)],L,g,.01,rng))
        g_(dict(p='estable',a=a,q=q,ahorro_pct={k:round(sum(r[k] for r in rs)/3,2) for k in rs[0]}))
    for nom,sec in dict(bueno_malo=[t<T//2 for t in range(T)],malo_bueno=[t>=T//2 for t in range(T)]).items():
        g_(dict(p=nom,a=a,ahorro_pct=corre(sec,L,g,.01,random.Random(9))))
    # adversario contra el marcador: falla si intenta, acierta si no
    D=0.;sec=[]
    for t in range(T):
        x=not(D>=0);sec.append(x);D+=g if x else -L
    g_(dict(p='contra_marcador',a=a,ahorro_pct=corre(sec,L,g,.01,random.Random(9))))

# --- 3. ventanas pequeñas
def ventanas(n,w,k):
    m=w-k+1;V=[range(i,i+w) for i in range(n-w+1)]
    @lru_cache(None)
    def dec(s): return all(sum(s[i]==1 for i in v)>=k or sum(s[i]==0 for i in v)>=m for v in V)
    def pon(s,i,b): return s[:i]+(b,)+s[i+1:]
    @lru_cache(None)
    def quita(s): # menor certificado contenido en x, con x completa
        lib=[i for i in range(n)]
        for c in range(n+1):
            for S in itertools.combinations(lib,c):
                if dec(tuple(s[i] if i in S else 2 for i in range(n))): return c
    @lru_cache(None)
    def minC(s):
        if 2 not in s: return quita(s)
        i=s.index(2);return min(minC(pon(s,i,0)),minC(pon(s,i,1)))
    @lru_cache(None)
    def U(s):
        if dec(s): return n-s.count(2)-minC(s)
        return min(max(U(pon(s,i,0)),U(pon(s,i,1))) for i in range(n) if s[i]==2)
    v0=(2,)*n;G=U(v0);peor=G;mal=0;ej=None
    for h in itertools.product((0,1),repeat=n):
        ch=quita(h)
        @lru_cache(None)
        def P(s):
            r=n-s.count(2)
            if r>ch: return 99
            if dec(s): return r-minC(s)
            return min(max(P(pon(s,i,h[i])),U(pon(s,i,1-h[i]))) for i in range(n) if s[i]==2)
        p=P(v0)
        if p>G: mal+=1
        if p>peor: peor=p;ej=h
    return G,peor,mal,ej
for n,w,k in [(3,3,2),(4,3,2),(5,3,2),(6,3,2),(7,3,2),(5,4,2),(6,4,2),(7,4,2),(6,5,3),(7,5,3),(7,5,2)]:
    G,p,mal,ej=ventanas(n,w,k)
    g_(dict(p='ventanas',n=n,w=w,k=k,G=G,peor_obedeciendo=p,pronosticos_que_empeoran=mal,de=2**n,ejemplo=ej))

# --- 4. votos reales
import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import RandomForestClassifier
X,y=load_breast_cancer(return_X_y=True)
for sem in range(3):
    p=np.random.default_rng(sem).permutation(len(y));a,b=p[:len(y)//2],p[len(y)//2:]
    f=RandomForestClassifier(101,random_state=sem,n_jobs=1).fit(X[a],y[a])
    V=np.array([t.predict(X[b]) for t in f.estimators_]).T.astype(int);A=np.array([t.predict(X[a]) for t in f.estimators_]).T.astype(int)
    orden=np.argsort(-(A==(A.sum(1)>50)[:,None]).mean(0))   # pronóstico: árboles que más coincidieron en ajuste
    def lee(M): 
        c1=M.cumsum(1);c0=(1-M).cumsum(1);return float((np.maximum(c1,c0)>=51).argmax(1).mean()+1)
    g_(dict(p='votos',sem=sem,todos=101,orden_fijo=lee(V),orden_pronosticado=lee(V[:,orden]),oraculo=51))
