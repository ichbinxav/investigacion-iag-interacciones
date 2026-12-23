from xl import *
from core import train
from itertools import product
from random import Random
rng=Random(40)
checks=cases=0
for n in range(1,10):
    for _ in range(100):
        L=[]
        for k in range(rng.randrange(1,30)):
            i=rng.randrange(n);j=rng.randrange(i+1,n+1)
            L.append((i,j,rng.randrange(2)))
        r,v=marg(n,bytes(a for q in L for a in q))
        truth=[(x,sum(any(x[i:j])!=z for i,j,z in L)) for x in product((0,1),repeat=n)]
        assert v==[min(d for x,d in truth if x[i]==b) for i in range(n) for b in (0,1)]
        assert min(v)==r;checks+=len(v)
print('marginal checks',checks,flush=True)
m=train([])
for n in range(1,7):
 for x in product((0,1),repeat=n):
    for mode in ['tree',(16,1)]:
        def paths(err):
            global cases
            q=measure(list(x),mode,m,2,err)[0];cases+=1
            if len(err)<2:
                for j in range(err[-1]+1 if err else 0,q):paths(err+(j,))
        paths(())
print('paths',cases)
