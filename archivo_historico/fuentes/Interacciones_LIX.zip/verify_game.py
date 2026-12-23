"""Independent exact check using feasible vector tuples, bit flips and interval packing DP."""
import json,sys,glob,math
from fractions import Fraction as F
from functools import lru_cache
def verify(file):
    obj=json.load(open(file));n=obj['n'];B=obj['B'];d=obj['d']
    X=tuple(range(2**n))
    masks=[(2**j-2**i) for i in range(n) for j in range(i+1,min(n,i+B)+1)]
    def pack(x,debts):
        # A subset may include every one and zeros spaced B or separated by a one
        cost=0;r=[0]
        for i in range(n):
            if (x>>i)&1:
                cost+=r[-1]+max(0,debts[i]);r=[0]
            else:r.append(max(r[-1],r[max(0,len(r)-B)]+debts[i]))
        return cost+r[-1]
    def terminal(x,H):
        deficits=[d-sum(bool(x&m)!=bool((x^(1<<i))&m) for m in H) for i in range(n)]
        return len(H)+pack(x,deficits)
    C=[pack(x,[d]*n) for x in X]
    q=list(map(F,obj['q']));assert min(q)>=0 and sum(q)==1
    weights=[q[x]/C[x] for x in X];D=math.lcm(*(w.denominator for w in weights))
    W=[int(w*D) for w in weights]
    @lru_cache(None)
    def val(S,H):
        if not any(W[x] for x in S):return 0
        if len(S)==1:return W[S[0]]*terminal(S[0],H)
        best=None
        for m in masks:
            A=tuple(x for x in S if not x&m)
            if not A or len(A)==len(S):continue
            HH=H|{m};v=val(A,HH)
            if best is not None and v>=best:continue
            v+=val(tuple(x for x in S if x&m),HH)
            best=v if best is None else min(v,best)
        return best
    @lru_cache(None)
    def clean(S):
        if len(S)==1:return 0
        total=sum(W[x] for x in S)
        return total+min(clean(A)+clean(tuple(x for x in S if x&m)) for m in masks
             if 0<len(A:=tuple(x for x in S if not x&m))<len(S))
    # d=1, use full hypercube, no residual cost once uniquely identified.
    # Otherwise defer non-splitting tests on the support of the dual distribution.
    if n==B==6 and d>1:
        import ctypes as ct
        assert (21+6*d)*sum(W)<2**62
        lib=ct.CDLL('./check.so')
        lib.check.restype=ct.c_int64
        lb=F(lib.check(d,(ct.c_int64*64)(*W)),D)
    else:
        lb=F(clean(X) if d==1 else val(tuple(x for x in X if W[x]),frozenset()),D)
    val.cache_clear()
    s=0;values=[F(0)]*len(X)
    for p,t in obj['trees']:
        p=F(p);assert p>0;s+=p
        for x in X:
            node=t;H=set()
            while type(node)!=int:
                a,u,v=node;m=masks[a];assert m not in H;H.add(m)
                node=v if x&m else u
            assert node==x
            values[x]+=p*terminal(x,H)/C[x]
    assert s==1 and lb==max(values)==F(obj['lower'])==F(obj['upper'])
    Z=sum(q[x]*d/C[x] for x in X)
    blocks=129//(n+1);guards=128-n*blocks
    bound=1+(lb-1)*blocks/(blocks+guards*Z)
    print(n,B,d,lb,(lb-1)*d,Z,bound,flush=True)
for path in sorted(sys.argv[1:] or glob.glob('proofs/*.json')):verify(path)
