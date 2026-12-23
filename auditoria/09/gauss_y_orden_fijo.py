"""Auditoria 09. Dos rivales que el informe de PHI cita sin medir exactamente asi.
A) PHI-95/98: 812 -> 579. Que hace falta para que Gauss llegue a 579: ordenes de columnas, formas (A, traspuesta, inversa, las dos) o ambas cosas.
B) PHI-124/126: 435 frente a 500. El rival de 500 hace SIEMPRE las 5 preguntas. Aqui el mismo plan fijo PARA en cuanto queda una sola ley."""
import itertools, sys, numpy as np
def ident(n): return tuple(1<<i for i in range(n))
def grupo(n):
    I=ident(n); d={I:0}; c=[I]
    for a in c:
        for i in range(n):
            for j in range(n):
                if i!=j:
                    b=a[:i]+(a[i]^a[j],)+a[i+1:]
                    if b not in d: d[b]=d[a]+1; c.append(b)
    return d
def tr(a): return tuple(sum((r>>j&1)<<i for i,r in enumerate(a)) for j in range(len(a)))
def gj(a,o):
    """Gauss-Jordan sumando fila (sin intercambios). Devuelve puertas y comprueba que acaba en la identidad."""
    a=list(a); k=0
    for t,c in enumerate(o):
        if not a[c]>>c&1:
            p=next(i for i in o[t+1:] if a[i]>>c&1); a[c]^=a[p]; k+=1
        for i in o:
            if i!=c and a[i]>>c&1: a[i]^=a[c]; k+=1
    assert tuple(a)==ident(len(a)); return k
def inv(a):
    n=len(a); m=[r|1<<(n+i) for i,r in enumerate(a)]
    for c in range(n):
        p=next(i for i in range(c,n) if m[i]>>c&1); m[c],m[p]=m[p],m[c]
        for i in range(n):
            if i!=c and m[i]>>c&1: m[i]^=m[c]
    return tuple(r>>n for r in m)
for n in (3,4):
    d=grupo(n); O=list(itertools.permutations(range(n))); L=list(d); opt=sum(d.values()); print(f'A) GL({n},2): {len(L)} matrices, optimo {opt}')
    F={'solo A':lambda a:(a,),'A y traspuesta':lambda a:(a,tr(a)),'las 4 formas':lambda a:(a,tr(a),inv(a),tr(inv(a)))}
    for nf,f in F.items():
        for no,o in (('1 orden',O[:1]),(f'{len(O)} ordenes',O)):
            s=sum(min(gj(z,q) for z in f(a) for q in o) for a in L); print(f'   {nf:16s} {no:10s} total {s}  sobre el optimo +{100*(s/opt-1):.2f} %')
# ---- B
q=5; pts=np.array(list(itertools.product(range(q),repeat=3))); mons=[e for e in itertools.product(range(3),repeat=3) if sum(e)<=2]; assert len(mons)==10
ev=np.stack([np.prod(pts**np.array(e),axis=1)%q for e in mons],1); H=[np.zeros(125,int)]
for i in range(10):
    for c in range(1,q): H.append(c*ev[:,i]%q)
for i,j in itertools.combinations(range(10),2):
    for c in range(1,q):
        for e in range(1,q): H.append((c*ev[:,i]+e*ev[:,j])%q)
H=np.array(H); N=len(H); assert N==len({tuple(h) for h in H})==761
def coste(Q):
    """media de preguntas con orden fijo Q y parada al quedar una sola ley compatible; None si no separa todas"""
    cod=np.zeros(N,np.int64); viv=np.ones(N,bool); tot=0
    for k in Q:
        tot+=viv.sum(); cod=cod*q+H[:,k]; _,i,c=np.unique(cod,return_inverse=True,return_counts=True); viv&=c[i]>1
        if not viv.any(): return tot/N
    return None
def voraz(largo=12,k0=None,r=None):
    Q=[] if k0 is None else [k0]; cod=np.zeros(N,np.int64)
    for k in Q: cod=cod*q+H[:,k]
    while len(np.unique(cod))<N:
        v=np.array([(np.bincount(np.unique(cod*q+H[:,k],return_inverse=True)[1])**2).sum() for k in range(125)]); m=np.flatnonzero(v==v.min()); k=int(r.choice(m)); Q.append(k); cod=cod*q+H[:,k]; cod=np.unique(cod,return_inverse=True)[1]
    return Q
r=np.random.default_rng(9); idx=lambda p:int(np.flatnonzero((pts==p).all(1))[0])
Q5=[idx(p) for p in ((2,1,1),(2,0,2),(1,3,2),(0,3,4),(1,2,1))]; c5=min((coste(o),o) for o in itertools.permutations(Q5)); print(f'B) las 5 preguntas fijas del informe: siempre 5.0000 ; con parada, su mejor orden {c5[0]:.4f} = {100*c5[0]:.0f} por 100 leyes')
mej=(9,None)
import time; t=time.process_time(); n=0
while time.process_time()-t<20:
    Q=voraz(k0=int(r.integers(125)),r=r); c=coste(Q); n+=1
    for _ in range(40):
        i=r.integers(len(Q)); Z=list(Q); Z[i]=int(r.integers(125)); z=coste(Z)
        if z is not None and z<c: Q,c=Z,z
    if c<mej[0]: mej=(c,Q)
c,Q=mej; print(f'   mejor plan fijo con parada en {n} intentos: media {c:.4f}, largo {len(Q)}, preguntas {[tuple(map(int,pts[k])) for k in Q]}'); print(f'   arbol adaptativo voraz 4.3574 -> ahorro frente a este rival {100*(1-4.3574/c):.1f} % (frente a 5 fijas {100*(1-4.3574/5):.1f} %)')
