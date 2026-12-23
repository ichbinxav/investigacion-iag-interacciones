"""PHI-130/132: estados invisibles, certificados de existencia.
RECONSTRUCCION NUESTRA (dic-2026), NO es el programa original, que no existe.
Documento: 40 automatas, 280 estados, 4.994 consultas; el oraculo de equivalencia conocia el sistema.
Supuestos MIOS, fijados antes de ejecutar:
 S1 7 estados cada uno (280/40), minimos y alcanzables, salida binaria por estado, transiciones al azar. S2 alfabeto de 2 o de 3 letras.
 S3 consulta = palabra distinta desde el arranque, se ve la salida final. S4 aprendiz L* clasico, contraejemplo mas corto.
Rivales: L* con busqueda binaria del contraejemplo (Rivest-Schapire); y SIN oraculo: metodo W con cota de estados, y palabras al azar.
 'gratis' = se ven las salidas de todo el camino, asi que una palabra da tambien sus prefijos (lo natural en PHI CORE)."""
import collections, itertools, math
import numpy as np
def corre(D,q,w):
    for a in w: q=D[q][a]
    return q
def firmas(D,F,p):
    """columnas de salidas de los n estados tras cada palabra corta, sin repetir particiones: {columna: palabra mas corta}"""
    col={}; q=collections.deque([((),tuple(range(len(D))))]); vis={q[0][1]}
    while q:
        w,e=q.popleft(); c=tuple(F[s] for s in e); c=c if c[0]==0 else tuple(1-v for v in c); col.setdefault(c,w)
        for a in range(p):
            e2=tuple(D[s][a] for s in e)
            if e2 not in vis and len(w)<len(D)-1: vis.add(e2); q.append((w+(a,),e2))
    return {c:w for c,w in col.items() if any(c)}
def automata(g,p,n=7):
    while True:
        D=g.integers(0,n,(n,p)).tolist(); F=g.integers(0,2,n).tolist(); vis={0}; pila=[0]
        while pila:
            for t in D[pila.pop()]:
                if t not in vis: vis.add(t); pila.append(t)
        if len(vis)==n and len(set(zip(*firmas(D,F,p))))==n: return D,F
def distinto(D,F,D2,F2):
    cola=collections.deque([(0,0,())]); vis={(0,0)}
    while cola:
        s,q,w=cola.popleft()
        if F[s]!=F2[q]: return w
        for a in range(len(D[0])):
            k=(D[s][a],D2[q][a])
            if k not in vis: vis.add(k); cola.append((*k,w+(a,)))
class Caja:
    def __init__(s,D,F,gratis): s.D,s.F,s.g,s.c,s.n,s.simb=D,F,gratis,{},0,0
    def m(s,w):
        if w not in s.c:
            s.n+=1; s.simb+=len(w)
            for i in (range(len(w)+1) if s.g else (len(w),)): s.c[w[:i]]=s.F[corre(s.D,0,w[:i])]
        return s.c[w]
def lstar(m,p,equiv,clasico):
    S=[()]; E=[()]; fila=lambda s: tuple(m(s+e) for e in E)
    while True:
        while True:
            fs={}
            for s in S: fs.setdefault(fila(s),s)
            nuevo=next((s+(a,) for s in S for a in range(p) if fila(s+(a,)) not in fs),None)
            if nuevo is not None: S.append(nuevo); continue
            if clasico:
                inc=next(((a,)+e for s,t in itertools.combinations(S,2) if fila(s)==fila(t) for a in range(p) for e in E if m(s+(a,)+e)!=m(t+(a,)+e)),None)
                if inc is not None: E.append(inc); continue
            break
        acc=list(fs.values()); num={f:i for i,f in enumerate(fs)}; D=[[num[fila(s+(a,))] for a in range(p)] for s in acc]; F=[m(s) for s in acc]; w=equiv(D,F,acc,E)
        if w is None: return D,F
        if clasico: S+=[w[:i] for i in range(1,len(w)+1) if w[:i] not in S]; continue
        lo,hi=0,len(w); v0=m(w)
        while hi-lo>1:
            k=(lo+hi)//2
            if m(acc[corre(D,0,w[:k])]+w[k:])==v0: lo=k
            else: hi=k
        E.append(w[hi:])
def prueba(s,p,modo,par=0,clasico=False,gratis=False):
    g=np.random.default_rng([1300,p,s]); D,F=automata(g,p); c=Caja(D,F,gratis)
    def eq(D2,F2,acc,E):
        if modo=="oraculo": return distinto(D,F,D2,F2)
        W=(tuple(g.integers(0,p,g.integers(1,15)).tolist()) for _ in range(par)) if modo=="azar" else (u+v+e for d in range(par-len(D2)+2) for u in acc for v in itertools.product(range(p),repeat=d) for e in E)
        return next((w for w in W if c.m(w)!=F2[corre(D2,0,w)]),None)
    D2,F2=lstar(c.m,p,eq,clasico); return c.n,c.simb,distinto(D,F,D2,F2) is None
print("documento: 4.994 consultas en 40 automatas (124,9 por automata), con oraculo que conocia el sistema")
for p in (2,3):
    for nom,a in {"L* clasico + ORACULO":("oraculo",0,True),"RS + ORACULO":("oraculo",),"RS + W, cota 7, sin oraculo":("W",7),"RS + W, cota 7, gratis":("W",7,False,True),"RS + W, cota 9, sin oraculo":("W",9),"RS + W, cota 9, gratis":("W",9,False,True),"RS + W, cota 5 (falsa)":("W",5),"RS + 100 al azar":("azar",100)}.items():
        N=80 if "cota 9" in nom else 200; R=np.array([prueba(s,p,*a) for s in range(N)]); t=R[:,0].reshape(-1,40).sum(1)
        print(f"  {p} letras, {nom:28s} consultas en 40 automatas {t.mean():7,.0f} [{t.min():,}-{t.max():,}]; letras por automata {R[:,1].mean():6,.0f}; correctos {100*R[:,2].mean():.1f} % de {N}",flush=True)
    H=[]
    for s in range(40):
        D,F=automata(np.random.default_rng([1300,p,s]),p); C=firmas(D,F,p); cs=list(C)
        k=next(k for k in range(3,7) if any(len(set(zip(*q)))==7 for q in itertools.combinations(cs,k))); H.append(k)
    print(f"  {p} letras, PHI-131: finales minimos para separar los 7 estados {np.mean(H):.2f} (suelo log2(7) -> 3; sale 3 en {H.count(3)} de 40, maximo {max(H)}): {7*np.mean(H):.0f} consultas prueban que hay AL MENOS 7",flush=True)
