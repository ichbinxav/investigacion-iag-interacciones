"""Contraste de la fórmula de mayor transversal minimal fuera de los caminos."""
from collections import deque
from functools import lru_cache
from pathlib import Path
import json
import itertools,random

def antichain(edges):
    edges=set(edges)
    return tuple(sorted(e for e in edges if not any((d&e)==d and d!=e for d in edges)))

def audit(m,edges):
    def hits(p):
        return all(p&e for e in edges)
    theory=max(t.bit_count() for t in range(1<<m)
               if hits(t) and all(not hits(t^(1<<j)) for j in range(m) if t>>j&1))
    # Grupos de dos bits. La política no conoce qué consulta será positiva.
    words=[x for x in range(1<<(2*m)) if hits(sum(1<<i for i in range(m) if x>>(2*i)&3))]
    allset=(1<<len(words))-1
    columns=[sum(1<<i for i,x in enumerate(words) if x>>j&1) for j in range(2*m)]
    def branches(p):
        for k in columns:
            u=p&k
            if u and p!=u:yield u,p^u
    cost={allset:0};todo=deque([allset])
    while todo:
        s=todo.popleft()
        for pair in branches(s):
            for t in pair:
                if t not in cost:cost[t]=1+cost[s];todo.append(t)
    @lru_cache(None)
    def value(p):
        if p.bit_count()==1:return -cost[p]
        return 1+min(max(value(u),value(v)) for u,v in branches(p))
    val=value(allset)
    assert val==theory
    value.cache_clear()
    return len(words)

if __name__=='__main__':
    cases={antichain(k for k in range(1,8) if mask>>(k-1)&1) for mask in range(128)}
    rng=random.Random(23)
    extended={antichain([3,5,6,9,10,12]),antichain([7,11,13,14])}
    while len(extended)<48:extended.add(antichain(rng.sample(range(1,16),rng.randrange(2,7))))
    results={str(m):dict(sistemas=len(C),entradas=sum(audit(m,E) for E in sorted(C))) for m,C in [(3,cases),(4,extended)]}
    print(results);Path(__file__).with_suffix('.json').write_text(json.dumps(results,indent=2))
