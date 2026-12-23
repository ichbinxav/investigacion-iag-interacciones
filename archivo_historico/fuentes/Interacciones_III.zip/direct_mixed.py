"""An alternative interpolation for groups of sizes 2 and 3 with s=2.
The observed losses identify the incident masses at both orders. Promote the
score to degree three, where exactly n independent constraints are then known.
"""
from flint import fmpz_mat
from fractions import Fraction as F
from math import comb
from algorithm import design,rat
from design_general import masks,at
from solver import bound_search
def fast_all(n,k,totals,layers,oracle,tau):
    assert set(totals)=={2,3} and 3<=k<=n-3
    full=(1<<n)-1;total=sum(totals.values())
    di=[total-layers[n-1][full^(1<<i)] for i in range(n)]
    constraints=[]
    for i in range(n):
        vi=sum(di[i]+di[j]-total+layers[n-2][full^(1<<i)^(1<<j)] for j in range(n) if j!=i)
        w3=vi-di[i];w2=di[i]-w3
        constraints.append((k-2)*w3+(n-3)*w2+totals[2])
    mon=list(masks(n,3));d=len(mon)
    rows=[sum(1<<i for i in X) for X in design(n,k,3)]
    A=[[int(t&S==t) for t in mon] for S in rows]
    C=[[t>>i&1 for t in mon] for i in range(n)]
    # Select n rows to replace by the constraints.
    D=fmpz_mat(A).transpose().solve(fmpz_mat(C).transpose()).transpose()
    R,rank=D.rref();assert rank==n
    pivots=[next(j for j in range(d) if R[i,j]) for i in range(n)]
    targets=[]
    for j,S in enumerate(rows):
        if j in pivots:
            t=pivots.index(j);A[j]=C[t]
            targets.append([constraints[t]])
        else:targets.append([(k-2)*oracle(S)])
    x=fmpz_mat(A).solve(fmpz_mat(targets))
    coeff={T:rat(x[i,0])/(k-2) for i,T in enumerate(mon)}
    assert all(sum(coeff[t] for t in mon if (t>>i)&1)*(k-2)==constraints[i] for i in range(n))
    out=bound_search(n,k,coeff,tau,False)
    out.update(queries=d-n,J=[2,3],restricted=[1,2,3])
    return out,coeff
if __name__=='__main__':
    from random import Random
    import time,json
    from pathlib import Path
    a=time.time();n=20;k=5;rng=Random(601)
    W={A:rng.randint(1,5) for j in [2,3] for A in masks(n,j)}
    W[3]=100000;W[(1<<19)|1]=20000
    totals={l:sum(w for p,w in W.items() if p.bit_count()==l) for l in [2,3]}
    layers={b:{S:at(W,S) for S in masks(n,b)} for b in [18,19]}
    tau=F(sum(totals.values())*19,20)
    observed={}
    def oracle(S):
        assert S not in observed
        observed[S]=at(W,S);return observed[S]
    out,coef=fast_all(n,k,totals,layers,oracle,tau)
    assert all(v==W[T]+F(sum(W[T^(1<<i)] for i in range(n) if T>>i&1),k-2) for T,v in coef.items())
    assert len(observed)==1120 and out['valid']==136 and out['core']==3|(1<<19)
    print(out,time.time()-a)
    (Path(__file__).parent/'resultados'/'interpolacion_directa.json').write_text(json.dumps(dict(answer=out,observed=observed),indent=2))
