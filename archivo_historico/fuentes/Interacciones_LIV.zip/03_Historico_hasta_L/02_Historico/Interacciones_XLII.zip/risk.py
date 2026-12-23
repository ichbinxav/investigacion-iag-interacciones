"""Small exact benchmark, integer probability weights. Six bits, four overlapping width-three ORs."""
import csv
from collections import Counter
from functools import lru_cache
from itertools import permutations
n=6
X=range(1<<n)
W=[7<<i for i in range(4)]
T={x:sum((1<<i)*bool(x&w) for i,w in enumerate(W)) for x in X}
def prior(p,q):
    def weight(x):
        a=1
        for i in range(n):
            r=q if i and x>>(i-1)&1 else p
            a*=r if x>>i&1 else 100-r
        return a
    return {x:weight(x) for x in X}
@lru_cache(None)
def states(mask,v):return tuple(x for x in X if x&mask==v)
def exact(p,q,kind,d,writer):
    P=prior(p,q);D=sum(P.values());assert D==100**n
    stress=prior(12,85)
    acts=[1<<i for i in range(n)] if kind=='bit' else W if kind=='window' else [63]+W+[1<<i for i in range(n)]
    def read(x,a):return (x&a).bit_count() if kind=='count' else int(bool(x&a))
    @lru_cache(None)
    def dp(S):
        counts=Counter()
        for x in S:counts[T[x]]+=P[x]
        mass=sum(counts.values());best=max(counts,key=counts.get)
        if safety=='noFN':
            best=0
            for label in list(counts):best|=label
        if safety=='both':
            su=sum(stress[x] for x in S)
            if 10000*sum(stress[x] for x in S if T[x]!=best)>d*su:best=-1
        if best>=0 and 10000*(mass-counts[best])<=d*mass:return 0,None,best
        choices=[]
        for a in acts:
            groups={}
            for x in S:groups.setdefault(read(x,a),[]).append(x)
            if len(groups)>1:
                choices.append((mass+sum(dp(tuple(g))[0] for g in groups.values()),a,None))
        return min(choices)
    opt=dp(tuple(X))[0]
    cost=err=err2=fn=anypos=0
    for x in X:
        S=tuple(X)
        while True:
            _,a,t=dp(S)
            if a is None:break
            cost+=P[x];S=tuple(y for y in S if read(y,a)==read(x,a))
        err+=P[x]*(t!=T[x]);err2+=stress[x]*(t!=T[x]);fn+=P[x]*bool(T[x]&~t);anypos+=P[x]*bool(T[x])
    assert cost==opt and err*10000<=D*d
    cert=fixed=greedy=None
    if kind=='bit' and d==0:
        def done(m,v):return all((w&v) or (m&w)==w for w in W)
        cert=sum(P[x]*min(m.bit_count() for m in X if done(m,x&m)) for x in X)
        @lru_cache(None)
        def pending(m):return sum(P[x] for x in X if not done(m,x&m))
        def order(a):
            m=c=0
            for b in a:c+=pending(m);m|=b
            return c
        fixed=min(map(order,permutations(acts)))
        @lru_cache(None)
        def g(m,v):
            if done(m,v):return 0
            def utility(m,v):return sum(3 if w&v else (m&w).bit_count() for w in W)
            S=states(m,v)
            b=max((a for a in acts if not a&m),key=lambda a:sum(P[x]*utility(m|a,v|(x&a)) for x in S))
            return sum(P[x] for x in S)+g(m|b,v)+g(m|b,v|b)
        greedy=g(0,0)
        assert cert<=opt<=min(fixed,greedy)
    writer.writerow([safety,p,q,kind,d/10000,*[round(x/D,8) if x!=None else '' for x in [cert,opt,fixed,greedy,err,err2]],round(fn/anypos,8)])
with open('safety.csv','w') as f:
 w=csv.writer(f);w.writerow('safety p q action delta cert opt fixed greedy error shift_error miss_given_any'.split())
 for safety in ['noFN','both']:
  p,q=1,1
  for kind in ['bit','window','count']:
        for d in [0,10,100,500,1000]:exact(p,q,kind,d,w)
