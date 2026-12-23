"""PHI-41/42, 49, 50: grupo afin x->ax+b mod p, operadores base {x+1,2x,3x} y macros {9x,4x,2x+2} (macros citadas en PHI-11-20).
p se DEDUCE de las cifras (930=31*30; 6396=31*30+43*42+61*60 o 29,47,59). Se comprueba con longitudes que no se usaron para deducir."""
import numpy as np, itertools, time
from collections import deque
from statistics import median
BASE=[(1,1),(2,0),(3,0)]; MAC=[(9,0),(4,0),(2,2)]
def bfs(p,ops,meta=None):
    """distancias desde la identidad. Si meta, para al encontrarla. Devuelve dist, nº de aplicaciones de operador."""
    d={(1,0):0}; q=deque([(1,0)]); n=0
    if meta==(1,0): return d,0
    while q:
        a,b=q.popleft(); k=d[(a,b)]+1
        for u,v in ops:
            n+=1; s=(a*u%p,(b*u+v)%p)
            if s not in d:
                d[s]=k; q.append(s)
                if s==meta: return d,n
    return d,n
def z(real,media,sd,n): return (real-n*media)/(sd*n**.5)
print("== mod 31 (PHI-41/42: 1347 y 903 instrucciones en 200 problemas; 2790 y 5580 expansiones)")
for nom,ops,real in (("base",BASE,1347),("base+macros",BASE+MAC,903)):
    d,n=bfs(31,ops); L=np.array(list(d.values())); print(f"  {nom}: estados {len(d)} expansiones {n} longitud media {L.mean():.3f} -> 200 problemas {200*L.mean():.0f} ± {L.std()*200**.5:.0f}; documento {real} (z={z(real,L.mean(),L.std(),200):+.2f})")
for ps in ((31,43,61),(29,47,59)):
    print("== modulos",ps,"200 problemas cada uno")
    for nom,ops,reales in (("base",BASE,(4838,4824)),("base+3 macros",BASE+MAC,(3083,3072)),("base+9x",BASE+MAC[:1],(3924,)),("base+4x",BASE+MAC[1:2],(3924,)),("base+(2x+2)",BASE+MAC[2:],(3924,))):
        m=v=0;n=0
        for p in ps:
            d,k=bfs(p,ops); L=np.array(list(d.values())); m+=200*L.mean(); v+=200*L.var(); n+=k
        print(f"  {nom}: expansiones {n}; instrucciones esperadas {m:.0f} ± {v**.5:.0f}; documento",", ".join(f"{r} (z={(r-m)/v**.5:+.2f})" for r in reales))
print("== desde cero por problema (documento 1.934.913), 600 objetivos al azar, 5 semillas")
for ps in ((31,43,61),(29,47,59)):
    tot=[]
    for sem in range(5):
        g=np.random.default_rng(sem); t=0
        for p in ps:
            for a,b in zip(g.integers(1,p,200),g.integers(0,p,200)): t+=bfs(p,BASE,(int(a),int(b)))[1]
        tot.append(t)
    print("  ",ps,tot,"media",round(np.mean(tot)))
print("== tiempo total medido, 600 problemas (mediana de 7, intercalado), incluye preparar mapa y consultar")
ps=(31,43,61); g=np.random.default_rng(1); T=[(p,int(a),int(b)) for p in ps for a,b in zip(g.integers(1,p,200),g.integers(0,p,200))]
def cero():
    return sum(bfs(p,BASE,(a,b))[0][(a,b)] for p,a,b in T)
def mapa(ops):
    def f():
        M={p:bfs(p,ops)[0] for p in ps}; return sum(M[p][(a,b)] for p,a,b in T)
    return f
met={"desde cero":cero,"mapa":mapa(BASE),"mapa+3 macros":mapa(BASE+MAC),"mapa+1 macro":mapa(BASE+MAC[1:2])}; R={k:[] for k in met}
for r in range(7):
    for k in (list(met) if r%2 else list(met)[::-1]):
        t=time.perf_counter(); met[k](); R[k].append(1e3*(time.perf_counter()-t))
for k,v in R.items(): print(f"  {k}: {median(v):.2f} ms (min {min(v):.2f})")
print("== criterio: en arbol, macro compensa si longitud'/longitud < log(b)/log(b+m)")
print("   b=3,m=3:",np.log(3)/np.log(6)," documento 3083/4838 =",3083/4838,"; m=1:",np.log(3)/np.log(4)," documento 3924/4838 =",3924/4838)
