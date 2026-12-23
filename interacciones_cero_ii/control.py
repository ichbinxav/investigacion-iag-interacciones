"""Contraste exhaustivo del límite de una lectura extra, con empates."""
import itertools as it
import numpy as np
from pesos import resolver
def control(n=3):
    triples=[(a,b,c) for a in range(4) for b in range(a,4) for c in range(b,4)]
    counts=[0,0]
    for case in it.product(triples,repeat=n):
        l,v,u=np.array(case,dtype=float).T
        g=int(v.argmax())
        def cert(s):
            lower=v[g] if g in s else l[g]
            return all((lower,-g) >= (v[i] if i in s else u[i],-i)
                       for i in range(n) if i!=g)
        k=next(k for k in range(n+1) if any(cert(s) for s in it.combinations(range(n),k)))
        j,c=resolver(l,u,v.__getitem__)
        assert g==j and k<=c<=k+1
        counts[c-k]+=1
    print(counts)
if __name__=='__main__':control()
