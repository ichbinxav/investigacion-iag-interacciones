"""7: certificado minimo por accion en H90: menor numero de estados cuya respuesta deja una sola regla (i,j,F). Fuerza bruta."""
from itertools import product,combinations
import collections,sys,random
def reglas(n,d):
    S=list(product(range(n),repeat=d));R=set()
    for i in range(d):
        for j in range(d):
            if i==j:continue
            for F in product(range(n),repeat=n*n):
                R.add(tuple(F[x[i]*n+x[j]]*1000**0 if False else (i,F[x[i]*n+x[j]]) if F[x[i]*n+x[j]]!=x[i] else None for x in S))
    R.discard((None,)*len(S));return S,sorted(R,key=str)
def minimo(S,R,r):
    # conjunto minimo de estados que choca con toda regla distinta de r
    dif=set()
    for t in R:
        if t!=r:dif.add(sum(1<<k for k in range(len(S)) if t[k]!=r[k]))
    dif=[m for m in sorted(dif,key=int.bit_count)]
    mn=[]
    for m in dif:
        if not any(z&m==z for z in mn):mn.append(m)
    def hay(c,k,i=0):
        f=next((m for m in mn if not m&c),None)
        if f is None:return True
        if k==0:return False
        while f:
            b=f&-f;f^=b
            if hay(c|b,k-1):return True
        return False
    k=0
    while not hay(0,k):k+=1
    return k
for n,d in ((2,2),(2,3)):
    S,R=reglas(n,d);c=collections.Counter(minimo(S,R,r) for r in R);print('n',n,'d',d,'reglas',len(R),'certificado minimo -> reglas',dict(c),'n^2 =',n*n,flush=True)
# n=3,d=2: 2*3^9 reglas; muestra de reglas, alternativas completas
S,R=reglas(3,2);rng=random.Random(8800007);sim=[r for r in R if len(set(r))<=2]
m=rng.sample(R,12)+rng.sample(sim,min(8,len(sim)));c=collections.Counter()
for r in m:
    # cota inferior exacta: si hay 9 alternativas que solo difieren en un estado cada una, hacen falta 9
    uno=sum(any(True for t in ()) for _ in ());sing=set()
    for t in R:
        if t!=r:
            z=[k for k in range(9) if t[k]!=r[k]]
            if len(z)==1:sing.add(z[0])
    c[len(sing)]+=1
print('n 3 d 2 reglas',len(R),'muestra',len(m),'estados imprescindibles -> reglas',dict(c),'n^2 = 9')
