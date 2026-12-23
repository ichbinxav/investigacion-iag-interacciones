"""Verifica por fuerza bruta, en un diccionario pequeño, que el peso del rival conjunto es exacto."""
import itertools,collections,random
from math import comb
H=9;S=8;r=random.Random(4);T=[tuple(r.randrange(S) if r.random()<.6 else x for x in range(S)) for _ in range(H)]
cp=lambda a,b:tuple(b[x] for x in a)
for caso in range(20):
    iv=r.sample(range(H),4);obs=[cp(T[a],T[b]) for a,b in [r.choices(iv,k=2) for _ in range(3)]]
    # directo: suma sobre los C(9,4) grupos
    dire=collections.Counter()
    for Q in itertools.combinations(range(H),4):
        cu=collections.Counter(cp(T[a],T[b]) for a in Q for b in Q);p=1
        for o in obs:p*=cu[o]
        for t,k in cu.items():
            if p:dire[t]+=p*k
    pools={frozenset():1}
    for o in obs:
        nv=collections.Counter()
        for p,m in pools.items():
            for a in range(H):
                for b in range(H):
                    if cp(T[a],T[b])==o and len(p|{a,b})<=4:nv[p|{a,b}]+=m
        pools=nv
    ind=collections.Counter()
    for p,m in pools.items():
        for a in range(H):
            for b in range(H):
                k=len(p|{a,b})
                if k<=4:ind[cp(T[a],T[b])]+=m*comb(H-k,4-k)
    assert dire==ind
print('peso conjunto exacto en 20 casos por enumeracion directa')
