"""Rival de protection: una pasada + resumen SHA-256 fiable guardado aparte; <=2 rondas malas."""
import sys,json,hashlib
sys.path.insert(0,sys.argv[2])
from itertools import product; from random import Random
from protection.audit import protect,minimal_cover
def H(b): return hashlib.sha256(bytes(b)).digest()
def lee(x,seed,fallos):
    n=len(x); plan=[(b//6,m) for b in range(0,n,6) for m in minimal_cover(min(n-b,6),1)]
    R=Random(seed); malas=set(R.sample(range(min(len(plan),10**9)),min(fallos,len(plan)))) ; k=[0]
    falta=[fallos-len(malas)]
    def r(b,m):
        v=sum(z<<j for j,z in enumerate(x[6*b:6*b+6]))&m
        if k[0] in malas or (k[0]>=len(plan) and falta[0]>0):
            if k[0] not in malas: falta[0]-=1
            e=0
            while not e: e=R.randrange(1,64)&m
            v^=e
        k[0]+=1; return v
    d=H(x)
    def arma(vs):
        o=[0]*n
        for (b,m),v in zip(plan,vs):
            for j in range(6):
                if m>>j&1: o[6*b+j]=v>>j&1
        return o
    v1=[r(*q) for q in plan]; 
    if H(arma(v1))==d: return arma(v1),k[0]
    v2=[r(*q) for q in plan]; dif=[i for i in range(len(plan)) if v1[i]!=v2[i]]
    for c in product((0,1),repeat=len(dif)):
        v=list(v1)
        for i,z in zip(dif,c): v[i]=(v1,v2)[z][i]
        if H(arma(v))==d: return arma(v),k[0]
    # las dos mentiras ya gastadas
    v=[r(*q) for q in plan] if not dif else [r(*plan[i]) if i in dif else v1[i] for i in range(len(plan))]
    assert H(arma(v))==d; return arma(v),k[0]
T=dict(h116=0,fijo=0,resumen_2fallos=0,resumen_0fallos=0,h116_sin_fallos=0,bits=0)
for seed in range(7160000,7161000):
    R=Random(seed); x=[R.randrange(2) for _ in range(R.randint(1,256))]
    y,i=protect(x,seed); assert y==x
    a,ka=lee(x,seed,2); b,kb=lee(x,seed,0); assert a==x==b
    T['bits']+=len(x); T['h116']+=i['rounds']; T['fijo']+=i['fixed_rounds']; T['resumen_2fallos']+=ka; T['resumen_0fallos']+=kb; T['h116_sin_fallos']+=i['rounds']-i['repairs']
print(T); json.dump(T,open(sys.argv[1]+'/p6.json','w'))
