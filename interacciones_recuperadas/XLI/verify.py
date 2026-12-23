from xli import solve
from core import train
from itertools import product
from random import Random
m=train([]);count=0
for n in range(1,7):
 for bits in product([0,1],repeat=n):
    for mode in ['tree',(16,1)]:
        def explore(errors):
            global count
            q=0
            def oracle(i,j):
                nonlocal q
                v=int(any(bits[i:j]))^(q in errors);q+=1;return v
            assert solve(n,oracle,mode,m,2,3)==list(bits)
            count+=1
            if len(errors)<2:
                for k in range(errors[-1]+1 if errors else 0,q):explore(errors+(k,))
        explore(())
print('adaptive paths',count,flush=True)
rng=Random(41)
for b in (1,2):
    for _ in range(2000):
        x=[int(rng.random()<.1) for i in range(128)]
        bad=set(rng.sample(range(2*b+1),b));stuck=rng.randrange(2)
        flips=rng.sample(range(16),2);p=q=0
        def ask(i,j):
            global p,q
            c=[0,0];q+=1
            for bank in range(2*b+1):
                v=stuck if bank in bad else int(any(x[i:j]))
                c[v^(p in flips)]+=1;p+=1
                if max(c)>b:return int(c[1]>b)
        assert solve(128,ask,(16,1),None)==x
    print('persistent banks',b,2000,flush=True)
