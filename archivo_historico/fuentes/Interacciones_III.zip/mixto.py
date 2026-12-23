"""An instance with a missing order and two free deletion layers.
The final coordinate in this script is number 20 in one-based notation.
"""
from pathlib import Path
from math import comb
from fractions import Fraction
from random import Random
import json,time
from design_general import masks,at
from solver import solve
def run():
    n=20;k=5;rng=Random(601)
    W={A:rng.randint(1,5) for j in [2,3] for A in masks(n,j)}
    W[3]=100000;W[(1<<19)|1]=20000
    totals={l:sum(w for p,w in W.items() if p.bit_count()==l) for l in [2,3]}
    layers={b:{S:at(W,S) for S in masks(n,b)} for b in [18,19]}
    tau=Fraction(sum(totals.values())*19,20)
    # All choices containing 1, 2 and 20 pass and all others fail.
    assert sum(totals.values())-20000<tau<=120000
    report=dict(n=n,k=k,totals=totals,threshold=str(tau),free_layers=layers,weights=W)
    for one in (True,False):
        start=time.time()
        observed={}
        def oracle(S):
            assert S.bit_count()==k and S not in observed
            observed[S]=at(W,S);return observed[S]
        result,coef=solve(n,k,totals,layers,oracle,tau,one)
        assert len(observed)==result['queries']==(968 if one else 1120)
        if one:assert result['mandatory']
        else:assert result['core']==3|(1<<19) and result['valid']==comb(17,2)
        assert result['J']==[2,3] and result['restricted']==[1,2,3]
        print(one,result,round(time.time()-start,2),flush=True)
        report['one' if one else 'all']=dict(answer=result,observed=observed)
    (Path(__file__).parent/'resultados'/'caso_mixto.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':run()
