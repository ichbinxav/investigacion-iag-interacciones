"""PHI-53/55: 600 consultas f^t(x). Parametros MIOS (n, tipo de f, reparto de consultas); t en 1000..5000 porque 1.773.497/600=2956.
Coste = nº de evaluaciones de f (caja negra) y tiempo de reloj. Todos los metodos dan la respuesta exacta y se comprueba."""
import random, time, sys
from statistics import median
def hacer(tipo,n,r):
    if tipo=="aleatoria": return [r.randrange(n) for _ in range(n)]
    if tipo=="permutacion":
        l=list(range(n)); r.shuffle(l); return l
    c=r.randrange(1,n); return [(x*x+c)%n for x in range(n)]
class F:
    __slots__=("t","n","ev")
    def __init__(s,t): s.t=t; s.n=len(t); s.ev=0
    def __call__(s,x): s.ev+=1; return s.t[x]
def directo(fs,Q):
    o=[]
    for i,x,t in Q:
        f=fs[i]
        for _ in range(t): x=f(x)
        o.append(x)
    return o
def ciclo(fs,Q):
    """guarda el recorrido hasta repetir; sin memoria entre consultas"""
    o=[]
    for i,x,t in Q:
        f=fs[i]; v={}; c=[]
        while x not in v and len(c)<t: v[x]=len(c); c.append(x); x=f(x)
        if x not in v: o.append(x)
        else: m=v[x]; o.append(c[t] if t<len(c) else c[m+(t-m)%(len(c)-m)])
    return o
def cache_punto(fs,Q):
    """memoria por (funcion, punto de partida)"""
    M={}; o=[]
    for i,x,t in Q:
        k=(i,x)
        if k not in M:
            f=fs[i]; v={}; c=[]
            while x not in v: v[x]=len(c); c.append(x); x=f(x)
            M[k]=(c,v[x])
        c,m=M[k]; o.append(c[t] if t<len(c) else c[m+(t-m)%(len(c)-m)])
    return o
def grafo(fs,Q):
    """RIVAL FUERTE: descomposicion perezosa y compartida del grafo funcional. Cada f(x) se evalua como mucho una vez."""
    G={}; o=[]
    for i,x,t in Q:
        if i not in G: G[i]=({}, {}, [])           # siguiente, info[x]=(distancia a ciclo, entrada, ciclo, pos), ciclos
        sig,inf,cic=G[i]
        if x not in inf:
            f=fs[i]; v={}; c=[]; y=x
            while y not in inf and y not in v: v[y]=len(c); c.append(y); z=f(y); sig[y]=z; y=z
            if y in inf: base,ci,pe=inf[y][0],inf[y][1],inf[y][2]; k=len(c)
            else:
                k=v[y]; ci=len(cic); C=c[k:]; cic.append(C)
                for j,w in enumerate(C): inf[w]=(0,ci,j)
                base,pe=0,0
            for j in range(k-1,-1,-1): base+=1; inf[c[j]]=(base,ci,pe)
        d,ci,pe=inf[x]
        if t>=d: C=cic[ci]; o.append(C[(pe+t-d)%len(C)])
        else:
            for _ in range(t): x=sig[x]
            o.append(x)
    return o
def duplicacion(fs,Q):
    """tablas f^(2^j) (la via de PHI-114/116), 13 niveles"""
    T={}; o=[]
    for i,x,t in Q:
        if i not in T:
            f=fs[i]; a=[f(y) for y in range(f.n)]; L=[a]
            for _ in range(12): a=[a[y] for y in a]; L.append(a)
            T[i]=L
        j=0; L=T[i]
        while t:
            if t&1: x=L[j][x]
            t>>=1; j+=1
        o.append(x)
    return o
MET=[directo,ciclo,cache_punto,grafo,duplicacion]
print("tipo n funciones | metodo: evaluaciones de f / ms (mediana)")
for tipo,n,nf in (("aleatoria",101,20),("permutacion",101,20),("cuadratica",1009,20),("permutacion",1009,20),("cuadratica",1009,600),("permutacion",1009,600),("permutacion",10007,600)):
    r=random.Random(5); tabs=[hacer(tipo,n,r) for _ in range(nf if n<5000 else 60)]; nf2=len(tabs)
    Q=[(k%nf2,r.randrange(n),r.randint(1000,5000)) for k in range(600)]; ref=None; res={m.__name__:[] for m in MET}; ev={}
    for rep in range(3 if n<5000 else 1):
        for m in (MET if rep%2 else MET[::-1]):
            if n>5000 and m is duplicacion: continue
            fs=[F(t) for t in tabs]; t0=time.perf_counter(); o=m(fs,Q); dt=1e3*(time.perf_counter()-t0)
            if ref is None: ref=o
            assert o==ref,m.__name__
            res[m.__name__].append(dt); ev[m.__name__]=sum(f.ev for f in fs)
    print(f"{tipo:11s} n={n:5d} funciones={nf2:3d} | "+" | ".join(f"{k}: {ev[k]:,} / {median(v):.1f}" for k,v in res.items() if v)); sys.stdout.flush()
