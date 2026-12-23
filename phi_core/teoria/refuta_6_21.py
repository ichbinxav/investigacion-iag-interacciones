"""Refuta 21: (r) reduccion T3 con k=3 (el autor solo miro k=2); (e) enchufe con mas mundos y con la ley verdadera fuera de las rivales."""
import sys, os, itertools as it, importlib.util, random, types, time
AQ=os.path.dirname(os.path.abspath(__file__))
def reduccion(m,E,k):
    T={}; L={}; ini=['s0']+[f't{i}' for i in range(m)]
    def pon(a,u,b,l=()): T[a,u]=b; L[a,u]=list(l)
    pon('s0','p','s_0' if 0 else 'S0')
    for i in range(m):
        pon(f'S{i}','p',f't{i}',[f'e{i},{j}' for j in range(m) if (min(i,j),max(i,j)) in E]); pon(f't{i}','p',f'S{i+1}' if i+1<m else 'G')
        for j in range(m):
            if (min(i,j),max(i,j)) in E and i!=j: pon(f'e{i},{j}','p',f'S{j}')
    for a in ini:
        for h in range(k):
            pon(a,f'a{h}',f'{a}/{h}/0')
            for z in range(m+1): pon(f'{a}/{h}/{z}','p',f'{a}/{h}/{z+1}' if z<m else 'G',['POZO'])
    return T,L
def llega(T,s):
    ady={}
    for (a,_),b in T.items(): ady.setdefault(a,[]).append(b)
    v={s}; P=[s]
    while P:
        for y in ady.get(P.pop(),()):
            if y=='G': return True
            if y not in v: v.add(y); P.append(y)
    return s=='G'
if sys.argv[1]=='r':
    k=3; mal=0; n=0
    for m in (2,3):
        ed=list(it.combinations(range(m),2))
        for b in range(1<<len(ed)):
            E={e for i,e in enumerate(ed) if b>>i&1}; T,L=reduccion(m,E,k); q=[c for c in T if L[c]]; malos=[]; largo=[('s0','p')]+[c for i in range(m) for c in ((f'S{i}','p'),(f't{i}','p'))]
            crit=set()
            for j in range(1,k+1):
                for C in it.combinations(q,j):
                    if j==3 and sum(c[0][0]=='S' for c in C)==0: continue       # sin mentiras en S no toca al plan largo
                    pr=next((c for c in largo if c in C),None)
                    if pr is None and j>1: continue
                    for V in it.product(*[L[c] for c in C]):
                        W=dict(T); W.update(zip(C,V))
                        if j==1 and not llega(W,V[0]) and llega(W,'s0'): crit.add(C[0])
                        if pr and not llega(W,V[C.index(pr)]) and llega(W,'s0'): malos.append(set(C))
            atajos=all(c in crit for c in q if '/' in c[0])
            pr=next(z for z in range(len(q)+1) if any(all(set(Q)&d for d in malos) for Q in it.combinations([c for c in q if c[0][0]=='S'],z)))
            vc=next(z for z in range(m+1) if any(all(set(Q)&set(e) for e in E) for Q in it.combinations(range(m),z)))
            n+=1; mal+=pr!=vc or not atajos
    print('k=3 grafos',n,'fallos',mal)
else:
    def _c(n,f): s=importlib.util.spec_from_file_location(n,os.path.join(AQ,f)); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
    Z=_c('ench','21_enchufe.py'); X=_c('exp21','21_experimento.py'); P=Z.P; forma=dict(entrada=[(0,3,True)],salida=['entero']); corr=float(sys.argv[2]); dentro=sys.argv[3]=='dentro'; r=random.Random(sys.argv[4]); R={k:[0,0] for k in ('directo','corto','entero')}; k=0; t=time.time()
    while time.time()-t<42:
        T,L,s,G=X.rejilla(r,corr)
        if s not in X.alcanza(T,G): continue
        F=[T]; cam=X.camino(T,G,s,lambda q:0); Q=[q for q in T if L[q]]
        def otra(): W=dict(T); W.update({q:r.choice(L[q]) for q in {r.choice(cam),r.choice(Q),r.choice(Q)}}); return W
        F+=[otra() for _ in range(4)]; V=r.choice(F) if dentro else otra()
        if s not in X.alcanza(V,G): continue
        k+=1; meta=lambda o:0. if o[0]==G else 1.; maq=lambda C:types.SimpleNamespace(C=C,forma=forma,estado='fiable'); C0=[(.2,Z.Ley(W),1.,'toy') for W in F]
        for m in R:
            C,n=(C0,0) if m=='directo' else Z.ensaya(Z.Mundo(V),maq(C0),meta,40,.1,m=='entero'); R[m][0]+=P.actua(Z.Mundo(V),maq(C),meta,60,.03)['conseguido']; R[m][1]+=n
    print(sys.argv[2:],'mundos',k,{m:(round(100*a/k,1),round(n/k,1)) for m,(a,n) in R.items()})
