"""Python 3.10+. Simulaciones deterministas. Cada consulta cuesta una unidad."""
from functools import cache
from itertools import combinations
from math import log2
from statistics import mean
def response(x,q,m):
    z=x&q
    a=z.bit_count()
    p=(z&(z>>1)).bit_count()
    return [a,a+p,a-p,min(a,2)][m]
def calibrate(m):
    pool=list(range(4)); trace=[]
    while len(pool)>1:
        q=min(range(1,64),key=lambda q:max(sum(response(q,q,i)==y for i in pool) for y in range(12)))
        r=response(q,q,m); trace.append((q,r))
        pool=[i for i in pool if response(q,q,i)==r]
        assert len(trace)<5
    assert pool==[m]
    return trace
def test(n,k,m):
    H=tuple(x for x in range(1<<n) if x.bit_count()==k)
    Q=[q for q in range(1,1<<n) if q.bit_count()<=4]
    @cache
    def solve(S,mode):
        if len(S)==1:return (0,)
        choices=[]
        for q in Q:
            d={}
            for x in S:d.setdefault(response(x,q,m),[]).append(x)
            if len(d)<2:continue
            groups=tuple(tuple(v) for v in d.values())
            sizes=list(map(len,groups))
            score=[0,sum(a*log2(a) for a in sizes),max(sizes),sum(a*a for a in sizes)][mode]
            choices.append((score,q,groups))
        if mode: choices=[min(choices)]
        def cost(groups):
            return tuple(1+t for g in groups for t in solve(g,mode))
        return min((cost(g) for _,_,g in choices),key=lambda t:(max(t),sum(t))) # desempate local
    return [max(solve(H,i)) for i in range(4)]
rows=[]
for m in range(4):
    print('modelo, calibracion (mascara decimal, lectura)',m,calibrate(m))
    for n in range(3,7):
        for k in range(1,n):
            r=test(n,k,m)
            assert r[0]<=min(r[1:])
            rows.append(r);print(n,k,m,*r)
print('medias de peores casos',list(map(mean,zip(*rows))))
print('victorias estrictas frente al mejor',sum(r[0]<min(r[1:]) for r in rows))
# Tres bancos de seis sensores. Un banco entero puede quedar bloqueado.
for b in (1,2,3):
    patterns=set()
    for x in range(64):
        for bad in range(b):
            for stuck in (0,63):
                readings=tuple((stuck if i==bad else x) for i in range(b))
                vote=sum(1<<j for j in range(6) if sum((r>>j)&1 for r in readings)>b/2)
                if b==3:assert vote==x
                patterns.add((readings,x))
    print(b,'bancos, lecturas ambiguas',sum(len({x for t,x in patterns if t==r})>1 for r in {t for t,x in patterns}))
