"""Audit of the mixed-order example without the solver or FLINT."""
from pathlib import Path
from math import comb
from fractions import Fraction
import json
def run():
    doc=json.loads((Path(__file__).parent/'resultados/caso_mixto.json').read_text())
    W={int(A):v for A,v in doc['weights'].items()}
    assert len(W)==comb(20,2)+comb(20,3) and all(0<A<1<<20 and A.bit_count() in [2,3] and v>=0 for A,v in W.items())
    tau=Fraction(doc['threshold'])
    total=sum(W.values())
    assert tau==Fraction(19*total,20)
    big=3;second=1|(1<<19)
    assert total-min(W[big],W[second])<tau<=W[big]+W[second]
    for j in [2,3]:
        assert sum(v for A,v in W.items() if A.bit_count()==j)==doc['totals'][str(j)]
    def audit(scores,b,m):
        for mask,c in scores.items():
            S=int(mask)
            assert S.bit_count()==b and 0<S<1<<m
            assert c==sum(v for A,v in W.items() if S&A==A)
    for b in (18,19):
        scores=doc['free_layers'][str(b)]
        assert len(scores)==comb(20,b)
        audit(scores,b,20)
    for name,q,m in [('all',1120,20),('one',968,19)]:
        Q=doc[name]['observed']
        assert len(Q)==doc[name]['answer']['queries']==q
        audit(Q,5,m)
    assert doc['one']['answer']['mandatory']
    assert doc['all']['answer']['core']==big|second
    assert doc['all']['answer']['valid']==comb(17,2)==136
    p=Path(__file__).parent/'resultados/interpolacion_directa.json'
    if p.exists():
        alt=json.loads(p.read_text())
        audit(alt['observed'],5,20)
        assert len(alt['observed'])==1120
        for key in ['core','valid','queries']:
            assert alt['answer'][key]==doc['all']['answer'][key]
    print('Mixed experiment verified',tau,doc['one']['answer'],doc['all']['answer'])
if __name__=='__main__':run()
