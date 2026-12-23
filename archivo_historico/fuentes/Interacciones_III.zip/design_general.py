"""Exact query selection on arbitrary harmonic orders, without scanning the target slice.
Bit masks are 0-based. The design works after subtraction of the known components.
No construction routine receives a list of the possible target subsets.
"""
from functools import lru_cache
from itertools import combinations
from math import comb,gcd
from fractions import Fraction
import json
from pathlib import Path
from flint import fmpz_mat
def masks(m,j):
    for A in combinations(range(m),j):yield sum(1<<i for i in A)
def h(m,j):return comb(m,j)-(comb(m,j-1) if j else 0)
def basis(m,j):
    """Integer basis of the kernel of the down map."""
    if j==0:
        yield {0:1};return
    mon=list(masks(m,j))
    B,d=fmpz_mat([[int(z&a==z) for a in mon] for z in masks(m,j-1)]).nullspace()
    assert d==h(m,j)
    for t in range(d):yield {a:int(B[i,t]) for i,a in enumerate(mon) if B[i,t]}
def at(g,S):return sum(c for a,c in g.items() if a&S==a)
def primitive(g):
    g={i:c for i,c in g.items() if c}
    div=gcd(*g.values());assert div
    return {i:c//div for i,c in g.items()} if div>1 else g
def pivot(m,k,g):
    """Find a k-set S with g(S) != 0 using conditional sums of monomials."""
    sizes=[comb(m-i,k-i) if i<=k else 0 for i in range(m+1)]
    def total(A):return sum(c*sizes[(a|A).bit_count()] for a,c in g.items())
    S=next(a for a in g if total(a))
    while S.bit_count()<k:
        S=next(S|1<<t for t in range(m) if not S>>t&1 and total(S|1<<t))
    assert at(g,S)
    return S
def design(m,k,orders):
    assert 0<=k<=m
    done=[]
    for j in sorted(set(orders)):
        assert 0<=j<=min(k,m-k)
        for g in basis(m,j):
            for S,p,b in done:
                a=at(g,S)
                if a:
                    g={i:c*b for i,c in g.items()}
                    for i,c in p.items():g[i]=g.get(i,0)-a*c
                    g=primitive(g)
            T=pivot(m,k,g)
            done.append((T,g,at(g,T)))
    assert len({S for S,g,b in done})==sum(h(m,j) for j in set(orders))
    return done
def fit(plan,oracle,offset=lambda S:0):
    """The score offset equals the layer mean plus any known harmonic components.
    oracle and offset use exact integers or Fraction values and a bit mask argument.
    Returns a sparse polynomial for the residual, to add to the offset.
    """
    coef={}
    for S,g,b in plan:
        alpha=Fraction(oracle(S)-offset(S)-at(coef,S),b)
        for a,v in g.items():coef[a]=coef.get(a,0)+alpha*v
    return {a:v for a,v in coef.items() if v}
def check():
    count=0;rows=0
    for m in range(1,9):
        for k in range(1,m+1):
            for code in range(1<<(1+min(k,m-k))):
                J=[j for j in range(1+min(k,m-k)) if code>>j&1]
                A=design(m,k,J)
                assert all(not at(p,T) for j,(S,p,b) in enumerate(A) for T,q,c in A[:j])
                # Test interpolation on an independently chosen linear combination.
                def f(S):return sum((i+1)*at(g,S) for i,(_,g,_) in enumerate(A))
                def offset(S):return 12+int(S&1)
                x=fit(A,lambda S:f(S)+offset(S),offset)
                # Full enumeration below is solely a small-instance validation.
                assert all(at(x,S)==f(S) for S in masks(m,k))
                count+=1;rows+=len(A)
    out=Path(__file__).parent/'resultados';out.mkdir(exist_ok=True)
    stats=dict(tests=count,triangular_rows=rows,examples=[])
    print('All small designs',count,rows,flush=True)
    from profiles import counts
    for n,k,K,s,one in [(40,20,[1],0,False),(40,20,[1],0,True),(14,6,[2],1,False),(14,6,[2],1,True),(12,5,[1,3],1,False)]:
        a,b,J,M=counts(n,k,K,s)
        plan=design(n-int(one),k,M if one else J)
        assert len(plan)==(b if one else a)
        assert all(not at(p,T) for j,(S,p,z) in enumerate(plan) for T,q,c in plan[:j])
        entry=dict(n=n,k=k,K=K,s=s,omit_last=one,all_target_sets=comb(n-int(one),k),
           J=M if one else J,queries=len(plan),query_masks=[S for S,g,b in plan])
        print(n,k,K,s,one,len(plan),entry['all_target_sets'],flush=True)
        stats['examples'].append(entry)
    (out/'disenos_generales.json').write_text(json.dumps(stats,indent=2))
if __name__=='__main__':check()
