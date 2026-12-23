from functools import lru_cache
from collections import Counter
@lru_cache(maxsize=16384)
def tree(weights):
    if len(weights)==1:return 0,None
    return min((sum(weights)+tree(weights[:i])[0]+tree(weights[i:])[0],i) for i in range(1,len(weights)))
def train(history):
    # Exponentially bucketed frequencies over last 4096 decoded bits
    h=[[1]*17 for _ in range(4)]
    for s in history:
        d=16
        for i in reversed(range(len(s))):
            d=0 if s[i] else min(d+1,16)
            if i+16<=len(s):h[2*s[i-2]+s[i-1] if i>=2 else 0][d]+=1
    return [tuple(1<<(v.bit_length()-1) for v in a) for a in h]
def decode(n,ask,model):
    y=[]
    while len(y)<n:
        i=len(y);limit=min(n-i,16);l=0;r=limit
        ctx=2*y[-2]+y[-1] if i>=2 else 0
        w=model[ctx]; w=w[:limit]+(sum(w[limit:]),)
        while l<r:
            k=l+tree(w[l:r+1])[1]
            if ask(i+l,i+k):r=k-1
            else:l=k
        y.extend([0]*l+[1]*(l<limit))
    return y
def complete(y,log,f):
    need=[f+1]*len(y)
    for i,j,z in log:
        s=sum(y[i:j])
        assert z==int(s>0)
        if not s:
            for k in range(i,j):need[k]-=1
        elif s==1:need[y.index(1,i,j)]-=1
    for i in range(len(y)):
        if need[i]<=0:continue
        j=i+1
        if not y[i]:
            while j<min(len(y),i+16) and not y[j]:j+=1
        d=need[i]
        for k in range(i,j):need[k]-=d
        for _ in range(d):yield i,j,y[i]
def execute(x,m,flips=(),f=1):
    log=[]
    def ask(i,j):
        assert 0<=i<j<=len(x) and j-i<=16
        z=int(any(x[i:j]))^(len(log) in flips);log.append((i,j,z));return z
    y=decode(len(x),ask,m);initial=len(log)
    for i,j,z in list(complete(y,log,f)):
        if ask(i,j)!=z:
            # At least one error already spent. Recover with residual budget.
            def reliable(a,b):return sum(ask(a,b) for _ in range(2*f-1))>=f
            y=decode(len(x),reliable,m)
            return y,initial,len(log),True
    return y,initial,len(log),False
