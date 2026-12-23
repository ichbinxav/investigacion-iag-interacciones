"""Dominancia exacta sobre valores binary32, sin estados ni aprendizaje."""
from collections import defaultdict
from functools import reduce
from math import gcd
import numpy as np

def integer(x):
    n,d=float(x).as_integer_ratio()
    return n*((1<<149)//d)

def key(vec):
    g=reduce(gcd,vec,0)
    if not g:return tuple(vec),0
    if next(x for x in vec if x)!=abs(next(x for x in vec if x)):g=-g
    return tuple(x//g for x in vec),g

def retain(W,k=3):
    assert W.dtype==np.float32 and W.ndim==2 and np.isfinite(W).all()
    anchor=[integer(x) for x in W[0]]
    groups=defaultdict(list)
    for i,row in enumerate(W):
        v=[integer(row[j])-anchor[j] for j in range(2)]
        groups[key(v)[0]].append(i)
    kept=[];large=0;verified=0
    for ids in groups.values():
        if len(ids)<=k:kept.extend(ids);continue
        full=defaultdict(list)
        for i in ids:
            d,t=key([integer(x)-a for x,a in zip(W[i],anchor)])
            full[d].append((t,i));verified+=1
        for line in full.values():
            if len(line)>k:large+=1
            keep={i for _,i in sorted(line)[:k]}
            keep.update(i for _,i in sorted(line,key=lambda p:(-p[0],p[1]))[:k])
            keep.update(sorted(i for _,i in line)[:k])
            kept.extend(keep)
    return np.array(sorted(kept)),dict(families=large,verified_rows=verified)

def collective(W,i,pairs,k=3):
    # For each disjoint pair, at least one member dominates i; tie by ID.
    if len(pairs)<k:return False
    ids=[j for p in pairs for j in p]
    if len(set(ids))!=len(ids) or any(j>=i or j<0 for j in ids):return False
    row=[integer(x) for x in W[i]]
    return all(all(2*a==integer(b)+integer(c) for a,b,c in zip(row,W[j],W[l])) for j,l in pairs)

def rank_mod(W,p=65521):
    # p is prime. Nonzero minor mod p proves rank over Q at least r.
    A=np.array([[integer(x)%p for x in row] for row in W[:1025]],dtype=np.int64)
    A=(A[1:]-A[0])%p
    r=0
    for c in range(A.shape[1]):
        ids=np.flatnonzero(A[r:,c])
        if not len(ids):continue
        j=r+ids[0];A[[r,j]]=A[[j,r]]
        A[r,c:]=A[r,c:]*pow(int(A[r,c]),-1,p)%p
        A[r+1:,c:]=(A[r+1:,c:]-A[r+1:,c,None]*A[r,None,c:])%p
        r+=1
        if r==len(A):break
    return r

if __name__=='__main__':
    from init import *
    t=time.perf_counter();r=rank_mod(W);rank_sec=time.perf_counter()-t
    t=time.perf_counter();ids,meta=retain(W);line_sec=time.perf_counter()-t
    rng=np.random.default_rng(17)
    directions=rng.integers(-100,101,(100,8))
    # common anchor, exact integer coefficients (FP32 exactly representable)
    S=np.vstack([np.zeros((1,8)),(directions[:,None,:]*np.arange(-500,501)[None,:,None]).reshape(-1,8)]).astype('f')
    t=time.perf_counter();keep,sm=retain(S);sbuild=time.perf_counter()-t
    X=rng.integers(-100,101,(128,8));X[0]=0
    def top(M,ids,x):return ids[np.lexsort((ids,-(M.astype('i8')@x)))[:3]]
    allids=np.arange(len(S));ta=tb=0
    for x in X:
        t=time.perf_counter();a=top(S,allids,x);ta+=time.perf_counter()-t
        t=time.perf_counter();b=top(S[keep],keep,x);tb+=time.perf_counter()-t
        assert np.array_equal(a,b)
    # Three disjoint symmetric pairs, lower IDs: certificate independent of x.
    P=np.array([[1,0],[-1,0],[0,2],[0,-2],[3,4],[-3,-4],[0,0]],'f')
    assert collective(P,6,[(0,1),(2,3),(4,5)])
    P[5,0]=-4;assert not collective(P,6,[(0,1),(2,3),(4,5)])
    result=dict(real=dict(rows=len(W),kept=len(ids),rank_mod_p=r,rank_seconds=rank_sec,line_seconds=line_sec,**meta),
          synthetic=dict(rows=len(S),kept=len(keep),queries=len(X),build_seconds=sbuild,direct_seconds=ta,reduced_seconds=tb,**sm),
          collective_positive_and_negative=True)
    (base/'dominancia.json').write_text(json.dumps(result,indent=2));print(result)
