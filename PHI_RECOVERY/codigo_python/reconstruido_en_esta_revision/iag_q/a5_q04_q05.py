"""Q04: la busqueda a ciegas del programa falla (None) y las cifras buenas usan las coordenadas verdaderas.
Rival: probar TODOS los subconjuntos de 6 columnas de 32 (906.192) buscando uno que separe los estados vistos.
Q05: conjunto separador voraz (media 7,55) frente al minimo exacto."""
import numpy as np, json, pathlib
from itertools import combinations
from numba import njit
from time import perf_counter as reloj
AQUI=pathlib.Path(__file__).resolve().parent
n=32;k=6; terms=[s for d in range(4) for s in combinations(range(k),d)]
def feat(x,d): return np.column_stack([np.prod(x[:,s],axis=1,dtype=np.uint8) if s else np.ones(len(x),dtype=np.uint8) for s in terms if len(s)<=d])
def fit(A,B):
    p=A.shape[1]; M=np.column_stack([A,B]).copy(); r=0; piv=[]
    for j in range(p):
        ids=np.flatnonzero(M[r:,j])
        if not len(ids): continue
        s=r+ids[0]; M[[r,s]]=M[[s,r]]; mask=M[:,j].astype(bool); mask[r]=False; M[mask]^=M[r]; piv.append(j); r+=1
    if M[r:,p:].any(): return None
    C=np.zeros((p,B.shape[1]),dtype=np.uint8); C[piv]=M[:r,p:]; return C
@njit
def separadores(E,n,maxi):
    """E: estados distintos como enteros. Todos los 6-subconjuntos de columnas inyectivos sobre E (hasta maxi)."""
    out=np.zeros((maxi,6),np.int64); c=0; prob=0
    for a in range(n):
     for b in range(a+1,n):
      for d in range(b+1,n):
       for e in range(d+1,n):
        for f in range(e+1,n):
         for g in range(f+1,n):
            prob+=1; visto=np.uint64(0); ok=True
            for x in E:
                key=((x>>a)&1)|((x>>b)&1)<<1|((x>>d)&1)<<2|((x>>e)&1)<<3|((x>>f)&1)<<4|((x>>g)&1)<<5
                bit=np.uint64(1)<<np.uint64(key)
                if visto&bit: ok=False; break
                visto|=bit
            if ok:
                out[c]=np.array([a,b,d,e,f,g]); c+=1
                if c==maxi: return out[:c],prob
    return out[:c],prob
emp=lambda D: np.unique(D.astype(np.int64)@(1<<np.arange(D.shape[1])))
separadores(np.arange(3),8,1)     # compilar fuera del cronometro
R4=[]
for sem in (42,1,2,3,4,5,6,7,8,9):
    rng=np.random.default_rng(sem); W=rng.integers(0,2,(len(terms),n-k),dtype=np.uint8); perm=rng.permutation(n)
    def sample(t):
        x=rng.integers(0,2,(t,k),dtype=np.uint8); return np.column_stack([x,feat(x,3)@W%2])[:,perm]
    D=sample(256); V=sample(256); T=sample(5000); t=reloj(); cand,prob=separadores(emp(D),n,200); res=None
    for cols in cand:
        for d in (1,2,3):
            C=fit(feat(D[:,cols],d),D)
            if C is not None and np.array_equal(feat(V[:,cols],d)@C%2,V): res=(cols,d,C); break
        if res: break
    seg=reloj()-t; cols=res[0] if res else None; real=sorted(int(np.where(perm==i)[0][0]) for i in range(k))
    R4.append(dict(semilla=sem,estados_vistos=len(emp(D)),candidatos=len(cand),segundos=seg,encontrado=res is not None,
        son_las_verdaderas=res is not None and sorted(map(int,cols))==real,grado=res[1] if res else None,
        errores_en_5000=int(np.any(feat(T[:,cols],res[1])@res[2]%2!=T,axis=1).sum()) if res else None)); print(R4[-1],flush=True)
# ---- Q05, mismas 100 instancias
rng=np.random.default_rng(42); z=((np.arange(64)[:,None]>>np.arange(k))&1).astype(np.uint8)
F=np.column_stack([np.ones(64,dtype=np.uint8)]+[np.prod(z[:,s],axis=1) for d in range(1,4) for s in combinations(range(k),d)])
vor=[];ex=[];t1=t2=0.; a,b=np.triu_indices(64,1)
for _ in range(100):
    Xx=np.column_stack((z,(F@rng.integers(0,2,(F.shape[1],26),dtype=np.uint8))%2)); Xx=Xx[:,rng.permutation(n)]
    t=reloj(); diff=Xx[a]!=Xx[b]; live=np.ones(len(a),bool); ch=[]
    while live.any(): j=int(diff[live].sum(axis=0).argmax()); ch.append(j); live&=~diff[:,j]
    t1+=reloj()-t; vor.append(len(ch)); t=reloj(); c,_=separadores(emp(Xx),n,1); t2+=reloj()-t; ex.append(6 if len(c) else 7)
q5=dict(voraz_media=float(np.mean(vor)),histograma={int(v):vor.count(v) for v in sorted(set(vor))},optimo_media=float(np.mean(ex)),cota='6 = log2(64)',ms_voraz=t1*10,ms_exacto=t2*10)
print(q5); (AQUI/'salidas/a5_q04_q05.json').write_text(json.dumps(dict(q04=R4,q05=q5),indent=1))
