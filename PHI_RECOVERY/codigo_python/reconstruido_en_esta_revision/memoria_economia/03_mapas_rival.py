"""PHI-49 A: 'desde cero' parando al EXTRAER el objetivo de la cola (no al generarlo), y rival bidireccional por problema."""
import numpy as np, time
from collections import deque
from statistics import median
BASE=[(1,1),(2,0),(3,0)]
def orden(p):
    vis={(1,0):0}; q=deque([(1,0)]); 
    while q:
        a,b=q.popleft()
        for u,v in BASE:
            s=(a*u%p,(b*u+v)%p)
            if s not in vis: vis[s]=len(vis); q.append(s)
    return vis
ps=(31,43,61); O={p:orden(p) for p in ps}
esp=sum(200*3*(len(O[p])-1)/2 for p in ps); sd=(sum(200*9*(len(O[p])**2-1)/12 for p in ps))**.5
print(f"A desde cero, parada al extraer: teorico {esp:.0f} ± {sd:.0f}; documento 1934913 (z={(1934913-esp)/sd:+.2f})")
def bidi(p,t):
    """distancia optima y nº de aplicaciones; hacia delante x->op(x), hacia atras desde t con inversas."""
    e=(1,0)
    if t==e: return 0,0
    inv=[(pow(u,-1,p),(-v*pow(u,-1,p))%p) for u,v in BASE]
    A={e:0}; B={t:0}; fa=[e]; fb=[t]; n=0; mejor=None; da=db=0
    while True:
        lado=len(fa)<=len(fb); F,V,W,ops=(fa,A,B,BASE) if lado else (fb,B,A,inv); nf=[]
        for a,b in F:
            for u,v in ops:
                n+=1; s=(a*u%p,(b*u+v)%p)
                if s not in V:
                    V[s]=V[(a,b)]+1; nf.append(s)
                    if s in W:
                        c=V[s]+W[s]; mejor=c if mejor is None or c<mejor else mejor
        if lado: fa=nf; da+=1
        else: fb=nf; db+=1
        if mejor is not None and mejor<=da+db: return mejor,n
def bfsd(p):
    d={(1,0):0}; q=deque([(1,0)])
    while q:
        a,b=q.popleft()
        for u,v in BASE:
            s=(a*u%p,(b*u+v)%p)
            if s not in d: d[s]=d[(a,b)]+1; q.append(s)
    return d
g=np.random.default_rng(1); T=[(p,int(a),int(b)) for p in ps for a,b in zip(g.integers(1,p,200),g.integers(0,p,200))]
D={p:bfsd(p) for p in ps}; tot=0; mal=0
for p,a,b in T:
    k,n=bidi(p,(a,b)); tot+=n; mal+=k!=D[p][(a,b)]
print(f"bidireccional por problema: {tot} aplicaciones en 600 problemas ({tot/600:.0f} por problema), distancias incorrectas {mal}")
print(f"mapa completo: 19188. Se amortiza frente a 'desde cero' (3225/problema) a partir de {19188/3225:.1f} problemas y frente a bidireccional a partir de {19188/(tot/600):.0f} problemas")
R={"bidireccional":[],"mapa":[]}
for r in range(7):
    for k in (("bidireccional","mapa") if r%2 else ("mapa","bidireccional")):
        t=time.perf_counter()
        if k=="mapa":
            M={p:bfsd(p) for p in ps}; s=sum(M[p][(a,b)] for p,a,b in T)
        else: s=sum(bidi(p,(a,b))[0] for p,a,b in T)
        R[k].append(1e3*(time.perf_counter()-t))
for k,v in R.items(): print(f"  {k}: {median(v):.1f} ms, 600 problemas")
