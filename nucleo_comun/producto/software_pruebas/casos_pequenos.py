"""1) Teoremas 1 y 2 en TODOS los programas de lectura adaptativa sobre 3 bits. 2) Contraejemplo de la memoria intermedia."""
import itertools,functools,sys
@functools.cache
def A(vs):   # arboles: 0, 1 o (i, rama0, rama1)
    r=[0,1]
    for i in vs:
        s=A(tuple(v for v in vs if v!=i)); r+=[(i,a,b) for a in s for b in s]
    return r
def ej(t,x):
    tr=()
    while type(t) is tuple: tr+=((t[0],x[t[0]]),); t=t[1+x[t[0]]]
    return tr,t
X=list(itertools.product((0,1),repeat=3)); T=A((0,1,2)); mundo={}
for t in T:
    R=[ej(t,x) for x in X]
    for tr,r in R:
        s=mundo.setdefault((tr,r),[set() for _ in X])
        for j,(_,q) in enumerate(R): s[j].add(q)
suf=mini=mal=0
for (tr,r),s in mundo.items():
    for j,x in enumerate(X):
        if all(x[i]==v for i,v in tr): suf+=1; mal+=s[j]!={r}
        else: mini+=1; mal+=s[j]!={0,1}
print(len(T),'programas;',len(mundo),'registros;',suf,'casos de suficiencia;',mini,'de minimalidad; contradicciones:',mal)
def f(n): return n+1
g=functools.lru_cache(None)(lambda n:f(n))
def pA(): g(1)                 # usa f, pero no comprueba el valor
def pB(): assert g(1)==2       # comprueba el valor
def deps(p):
    d=set(); sys.setprofile(lambda fr,e,a: d.add(fr.f_code.co_name) if e=='call' else None); p(); sys.setprofile(None); return d
g.cache_clear(); dA=deps(pA); dB=deps(pB); print('sin vaciar: f en pA',('f' in dA),'| f en pB',('f' in dB))
g.cache_clear(); print('vaciando: f en pB','f' in deps(pB))
f.__code__=(lambda n:n+2).__code__; g.cache_clear(); fall=[]
for p in(pA,pB):
    g.cache_clear()
    try:p()
    except AssertionError: fall.append(p.__name__)
print('tras romper f fallan de verdad',fall,'; seleccion con registro sucio ejecuta',[n for n,d in(('pA',dA),('pB',dB)) if 'f' in d])
