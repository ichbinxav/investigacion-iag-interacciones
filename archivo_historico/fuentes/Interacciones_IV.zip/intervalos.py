"""Adaptive order certificates and an optional independent sampling alternative."""
import csv,json,math,random
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
import os
for v in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[v]='1'
import numpy as np
from scipy.stats import binom
from clasificar import R,write
def water(h,q,d,G):
    # Condition on the unresolved cell sizes r and on the total remaining incidence G.
    mass=sum(h); assert mass<=G<=q*mass
    base=sum(v for r,v in enumerate(h) if r>=d)
    maxlow=sum(v*(q if r>=d else min(q,d-r)) for r,v in enumerate(h))
    budget=G-mass;deficit=max(0,G-maxlow);lo=F(base);hi=F(base)
    for r in range(len(h)-1,-1,-1):
        if not (r+1<=d<r+q and h[r]):continue
        loss=d-r;bonus=q-loss
        use=min(loss*h[r],budget);budget-=use;hi+=F(use,loss)
        use=min(bonus*h[r],deficit);deficit-=use;lo+=F(use,bonus)
    assert not deficit and lo<=hi
    return lo,hi
def sharp_small():
    from itertools import combinations_with_replacement,product
    records=0
    for q in range(1,5):
        for size in range(1,5):
            for cells in combinations_with_replacement(range(5),size):
                h=[cells.count(i) for i in range(5)]
                for d in range(9):
                    points={(sum(z),sum(i+j>d for i,j in zip(cells,z))) for z in product(range(1,q+1),repeat=size)}
                    for g in range(size,q*size+1):
                        l,u=water(h,q,d,g)
                        feasible=[v for b,v in points if b==g]
                        assert min(feasible)==math.ceil(l) and max(feasible)==math.floor(u)
                        records+=1
    return records
def adapt(tag):
    rows=list(csv.DictReader(open(R/(tag+'_steps.csv'))))
    curves=list(csv.DictReader(open(R/(tag+'_profiles.csv'))))
    ms=list(map(int,np.load(R/('caminos_'+tag+'.npz'))['path'].ravel()))
    n=len(ms)
    with open(R/(tag+'_queries.csv')) as f:T={int(a['mask']):int(a['numerator']) for a in csv.DictReader(f)}
    N=(1<<64)-1
    true=[sum(x.bit_count()>d for x in ms) for d in range(65)]
    out=[];full=[];P=0
    for j,row in enumerate(rows):
        if j:P|=1<<(int(row['last_pixel'])-1)
        G=sum(n-T[N^(1<<i)] for i in range(64) if not P>>i&1)
        c=curves[j*65:(j+1)*65]
        a=[int(r['own']) for r in c];h=[int(r['unresolved']) for r in c]
        low=[];high=[]
        for d in range(65):
            l,u=water(h,64-j,d,G)
            l+=sum(a[d+1:]);u+=sum(a[d+1:])
            assert int(c[d]['tail_min'])<=l<=true[d]<=u<=int(c[d]['tail_max'])
            low.append(math.ceil(l));high.append(math.floor(u))
            full.append(dict(step=j,d=d,lower=low[-1],upper=high[-1],actual=true[d]))
        order=lambda x,f:next(i for i,v in enumerate(x) if v*f<=n)
        out.append(dict(step=j,queries=int(row['queries']),outside_incidence=G,d95_low=order(low,20),d95_high=order(high,20),
                 d99_low=order(low,100),d99_high=order(high,100),lower10=low[10],upper10=high[10],lower11=low[11],upper11=high[11]))
    write(tag+'_water',out);write(tag+'_bands',full)
    first=lambda v:next(r for r in out if r[v+'_low']==r[v+'_high'])
    first95=first('d95');first99=first('d99')
    # Fixed independent with-replacement sampling design on the frozen list, one draw returns one path cardinality.
    rng=random.Random(315900 if tag=='cal' else 315901)
    draws=[rng.randrange(n) for _ in range(2048)];samples=[]
    for b in [128,512,2048]:
        degrees=sorted(ms[x].bit_count() for x in draws[:b])
        lo=int(binom.ppf(.025,b,.95));hi=int(binom.ppf(.975,b,.95))+1
        assert binom.cdf(lo-1,b,.95)<=.025 and binom.sf(hi-1,b,.95)<=.025
        samples.append(dict(n=b,lo_rank=lo,hi_rank=hi,d95_lo=degrees[lo-1] if lo else 0,d95_hi=degrees[hi-1] if hi<=b else 64,
             excess10=sum(i>10 for i in degrees),excess11=sum(i>11 for i in degrees)))
    return dict(observations=n,tail=true,step95=first95,step99=first99,draws=samples,seed=315900 if tag=='cal' else 315901)
def main():
    report={k:adapt(k) for k in ['cal','test']}
    print(report,flush=True)
    report['exhaustive_examples']=sharp_small()
    print(report['exhaustive_examples'],flush=True)
    (R/'intervalos.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':main()
