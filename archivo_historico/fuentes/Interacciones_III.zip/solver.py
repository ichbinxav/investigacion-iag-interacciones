"""An exact solver for all allowed orders and complete free layers in the note.
Public API solve() accepts integer masses. Subsets are integer bit masks.
one=True tests the last coordinate. Scores and thresholds use the same units.
"""
from pathlib import Path
from math import comb
from fractions import Fraction as F
from random import Random
import json
from flint import fmpz_mat
from design_general import basis,design,fit,at,masks
from profiles import arbitrary
def radial(rows,target):
    """Return alpha with alpha times rows equal to the given target."""
    if not any(target):return [F(0)]*len(rows)
    A=fmpz_mat(rows+[target]).transpose()
    N,r=A.nullspace()
    j=next(t for t in range(r) if N[len(rows),t])
    return [F(-int(N[i,j]),int(N[len(rows),j])) for i in range(len(rows))]
def decompose(n,b,table):
    """Compute harmonic polynomials from the given scores on a complete layer."""
    polys=[(j,g) for j in range(min(b,n-b)+1) for g in basis(n,j)]
    sets=list(masks(n,b))
    A=fmpz_mat([[at(g,S) for j,g in polys] for S in sets])
    v=A.solve(fmpz_mat([[table[S]] for S in sets]))
    comp={}
    for i,(j,g) in enumerate(polys):
        z=v[i,0];c=F(int(z.numerator),int(z.denominator))
        out=comp.setdefault(j,{})
        for mask,a in g.items():out[mask]=out.get(mask,0)+a*c
    return comp
def known(n,k,totals,layers,J):
    offset={0:sum(F(w*comb(k,l),comb(n,l)) for l,w in totals.items())}
    cache={}
    for j in range(1,min(k,n-k)+1):
        if j in J:continue
        L=[l for l in totals if j<=l<=n-j]
        Bs=[b for b in layers if j<=b<=n-j]
        p=lambda b:[comb(b-j,l-j) for l in L]
        coeff=radial([p(b) for b in Bs],p(k))
        for b,a in zip(Bs,coeff):
            if a:
                if b not in cache:cache[b]=decompose(n,b,layers[b])
                for mask,z in cache[b][j].items():
                    offset[mask]=offset.get(mask,0)+a*z
    return {T:c for T,c in offset.items() if c}
def bound_search(m,k,poly,tau,only_one):
    """Search or refute all completions using grouped coefficient bounds."""
    everything=(1<<m)-1
    count=0;core=everything;nodes=0;witness=None
    def branch(free,fixed):
        nonlocal count,core,nodes,witness
        nodes+=1
        left=k-fixed.bit_count()
        assert 0<=left<=free.bit_count()
        pool=free|fixed
        groups={}
        for A,c in poly.items():
            if A&pool==A:
                key=((A&fixed).bit_count(),(A&free).bit_count())
                groups.setdefault(key,[]).append(c)
        lo=hi=0
        for (u,v),vals in groups.items():
            total=comb(fixed.bit_count(),u)*comb(free.bit_count(),v)
            used=comb(fixed.bit_count(),u)*comb(left,v)
            # Omitted monomials have zero coefficient. Count their zeros implicitly.
            neg=sorted(x for x in vals if x<0)
            pos=sorted((x for x in vals if x>0),reverse=True)
            excluded=total-used
            lo+=sum(neg[:used])+sum(pos[excluded:])
            hi+=sum(pos[:used])+sum(neg[excluded:])
        assert lo<=hi
        if hi<tau:return
        if lo>=tau:
            count+=comb(free.bit_count(),left)
            core&=(pool if left==free.bit_count() else fixed)
            if witness is None:
                z=free;witness=fixed
                for _ in range(left):
                    t=z&-z;witness|=t;z^=t
            return
        assert 0<left<free.bit_count()
        i=free&-free
        branch(free^i,fixed|i)
        if only_one and count:return
        branch(free^i,fixed)
    branch(everything,0)
    if only_one:return dict(mandatory=count==0,outsider=witness,nodes=nodes)
    return dict(valid=count,core=core if count else None,witness=witness,nodes=nodes)
def solve(n,k,totals,layers,oracle,tau,one=False):
    """totals maps active orders to positive integer total masses.
    layers maps known set sizes to complete {mask: integer score} dictionaries.
    oracle(mask) returns an exact score. The single-coordinate task assumes feasibility.
    """
    assert 1<=k<n and min(totals)<=k and max(totals)<=n and min(totals)>=1
    assert min(totals.values())>0 and 0<tau<sum(totals.values())
    qa,qi,J,M=arbitrary(n,k,totals,layers)
    offset=known(n,k,totals,layers,J)
    plan=design(n-int(one),k,M if one else J)
    assert len(plan)==(qi if one else qa)
    coeff=fit(plan,oracle,lambda S:at(offset,S))
    for T,a in offset.items():coeff[T]=coeff.get(T,0)+a
    out=bound_search(n-int(one),k,coeff,tau,one)
    out.update(queries=len(plan),J=J,restricted=M)
    return out,coeff
def test():
    rng=Random(761)
    report=[]
    for n in range(2,9):
        for k in range(1,n):
            for r in range(4):
                orders=sorted({rng.randint(1,k)}|{j for j in range(1,n+1) if rng.random()<.54})
                B=[b for b in range(1,n) if rng.random()<.36]
                W={A:rng.randint(1,13) for j in orders for A in masks(n,j)}
                f=lambda S:at(W,S)
                totals={l:sum(w for p,w in W.items() if p.bit_count()==l) for l in orders}
                layers={b:{S:f(S) for S in masks(n,b)} for b in B}
                tau=f(rng.choice(list(masks(n,k))))
                good=[S for S in masks(n,k) if f(S)>=tau]
                core=(1<<n)-1
                for S in good:core&=S
                for one in [False,True]:
                    observed=[]
                    def oracle(S):
                        observed.append(S);return f(S)
                    result,c=solve(n,k,totals,layers,oracle,tau,one)
                    assert result['queries']==len(set(observed))==len(observed)
                    assert all(at(c,S)==f(S) for S in masks(n-int(one),k))
                    if one:
                        assert bool(core>>(n-1))==result['mandatory']
                        if not result['mandatory']:assert result['outsider'] in good
                    else:
                        assert result['core']==core and result['valid']==len(good)
                        assert result['witness'] in good
                    report.append(dict(n=n,k=k,K=orders,B=B,one=one,tau=tau,**result))
    print('Solver cases vs exhaustive search',len(report),flush=True)
    (Path(__file__).parent/'resultados'/'validacion_general.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':test()
