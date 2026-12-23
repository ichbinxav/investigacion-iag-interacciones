"""Refutacion 47: rival simple. Mismos mundos que 47_catas.simula, 3 catas: los 3 puntos que mas veces han fallado."""
import numpy as np
from collections import Counter
def vida(sem,comp=True,N=400,tau=3,r=6,mundos=600):
    g=np.random.default_rng([1047,sem]); W=g.choice(N,tau,replace=False); C={'frecuentes, fallo entero':Counter(),'frecuentes, un solo punto visto':Counter()}; R=dict.fromkeys(C,0)
    for _ in range(mundos):
        if g.random()<.5: continue
        F={int(x) for x in g.choice(N,r,replace=False)}
        if comp: F=set(list(F)[:r-1])|{int(g.choice(W))}
        for n,c in C.items():
            S={x for x,_ in c.most_common(tau)}
            if not F&S:
                R[n]+=1
                c.update(F if 'entero' in n else [int(g.choice(sorted(F)))])
            elif 'entero' in n: c.update(F)
            else: c.update([int(g.choice(sorted(F&S)))])
    return R
for comp in (True,False):
    o=[vida(s,comp) for s in range(10)]
    for k in o[0]: print('debil comun' if comp else 'control',k,'golpes media',np.mean([x[k] for x in o]),'max',max(x[k] for x in o))
