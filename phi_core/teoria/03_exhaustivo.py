"""Comprueba EXHAUSTIVAMENTE los teoremas de 03.md en mundos finitos pequenos (busca contraejemplos)."""
import itertools, math
import numpy as np
D=lambda q,p:sum(a*math.log2(a/b) for a,b in ((q,p),(1-q,1-p)) if a>0)
def orbitas(k):
    C=list(itertools.product(range(k),repeat=2)); T=set(itertools.product(range(k),repeat=k*k)); idx={c:i for i,c in enumerate(C)}; O=[]
    while T:
        t=next(iter(T)); o=set()
        for s in itertools.permutations(range(k)):
            for w in (0,1): o.add(tuple(s[t[idx[(b,a) if w else (a,b)]]] for a,b in C))
        O.append(sorted(o)); T-=o
    return O
qs=[.01,.1,.3,.5,.8,.99]
# T1 y T2: todas las piezas (clases por renombrar salida y girar entradas), k=2 y k=3
for k in (2,3):
    O=orbitas(k); N=k**(k*k); peor=0; n=0; opt=0
    for m in sorted({len(o) for o in O}):
        q0=m/N
        for q in qs:
            for h in qs+[q0]:   # h = lo que la maquina cree; q = la verdad. Ganancia sumada universo a universo
                g=0.
                for encaja,num in ((1,m),(0,N-m)):
                    pq=(q/m if encaja else (1-q)/(N-m)); ph=(h/m if encaja else (1-h)/(N-m)); g+=num*pq*math.log2(ph*N)
                peor=max(peor,abs(g-(D(q,q0)-D(q,h)))); n+=1; opt=max(opt,g-D(q,q0))
    print(f'k={k}: {N} mundos, {len(O)} piezas distintas, tamanos {sorted({len(o) for o in O})}; {n} casos; error max identidad {peor:.1e}; exceso max sobre el techo {opt:.1e}')
# T3: con solo una parte vista, la ganancia nunca pasa del parentesco. k=2, todas las piezas y todos los subconjuntos de casillas
O=orbitas(2); W=list(itertools.product(range(2),repeat=4)); viol=neg=c=0
for o in O:
    q0=len(o)/16; S=set(o)
    if q0==1: continue
    for q in qs:
        P={w:(q/len(o) if w in S else (1-q)/(16-len(o))) for w in W}; ant={(): 0.}; G={}
        for r in range(5):
            for sub in itertools.combinations(range(4),r):
                M={}
                for w in W: M[tuple(w[i] for i in sub)]=M.get(tuple(w[i] for i in sub),0)+P[w]
                G[sub]=sum(p*math.log2(p*2**r) for p in M.values() if p>0); c+=1
                viol+=G[sub]>D(q,q0)+1e-12; neg+=any(G[sub]<G[s2]-1e-12 for s2 in G if set(s2)<set(sub))
print(f'T3: {c} casos (pieza, q, casillas vistas); violaciones del techo {viol}; no monotonas {neg}')
# T4: techo de cualquier medida previa frente a la mezcla uniforme, bibliotecas y creencias al azar
r=np.random.default_rng(3); peor=-9; m=0
for _ in range(20000):
    L=int(r.integers(1,8)); M=int(r.integers(2,30)); comp=r.dirichlet(np.full(M,.2),L+1); w=r.dirichlet(np.full(L+1,.1)); a=w@comp; b=comp.mean(0); ok=a>0
    peor=max(peor,float(np.log2(a[ok]/b[ok]).max()-math.log2(L+1))); m+=1
print(f'T4: {m} bibliotecas; exceso maximo sobre log2(L+1): {peor:.2e} (<=0 correcto)')
# T5: contar el universo donde nacio la pieza sesga; no contarlo no sesga (exacto por enumeracion de historias)
for q in (.02,.1,.4):
    for n in (5,):
        num=den=a=b=0.
        for h in itertools.product((0,1),repeat=n):
            if not any(h[:-1]): continue   # nacida antes del ultimo: hay al menos una segunda ocasion
            p=np.prod([q if x else 1-q for x in h]); j=h.index(1); den+=p; a+=p*sum(h)/n; b+=p*sum(h[j+1:])/(n-j-1)
        print(f'T5: q={q} n={n}: contando el nacimiento {a/den:.4f}; sin contarlo {b/den:.4f}')
