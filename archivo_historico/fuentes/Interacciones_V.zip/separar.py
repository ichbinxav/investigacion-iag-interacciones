"""Constraint generation for exact minimum cardinality. No subset table is queried."""
from pathlib import Path
import numpy as np,json,sys
from scipy.optimize import Bounds,LinearConstraint,milp
from seis_campos import witness,labels,K
p=Path(__file__).parent
def solve(F,features,tol):
    n=len(features);A=[];cuts=[]
    while True:
        # A secondary integer objective selects a reproducible mask among ties.
        cost=2**n+2**np.arange(n)
        cons=LinearConstraint(np.array(A),1,np.inf) if A else None
        r=milp(cost,integrality=1,bounds=Bounds(0,1),constraints=cons,options={'mip_rel_gap':0})
        assert r.success and r.mip_gap==0
        mask=sum(1<<int(i) for i in np.flatnonzero(r.x>.5))
        lo,hi,u,v=witness(F,mask)
        if v-u<=tol:
            return dict(k=mask.bit_count(),mask=mask,subset=labels(mask,features),bound=(v-u)/20000,
                        calls=1+len(A),possible=2**n,cuts=cuts)
        # Strengthen a new cut by making more entries equal while preserving its violation.
        # This is optional and may stop before finding the smallest violating set.
        for j in (range(n) if "--sin-ajuste" not in sys.argv else []):
            if lo[j]==hi[j]:continue
            u0=lo[:j]+(slice(None),)+lo[j+1:]
            v0=hi[:j]+(slice(None),)+hi[j+1:]
            gaps=F[v0]-F[u0]
            z=int(np.argmax(gaps))
            if gaps[z]>tol:
                lo=lo[:j]+(z,)+lo[j+1:];hi=hi[:j]+(z,)+hi[j+1:]
                u=int(F[lo]);v=int(F[hi])
        row=[int(x!=y) for x,y in zip(lo,hi)]
        assert any(row) and row not in A
        A.append(row)
        cuts.append(dict(mask=mask,lo=lo,hi=hi,width=v-u,hit=[i for i,b in enumerate(row) if b]))
def main():
    out={}
    for key in K:
        d=json.loads((p/'resultados'/(key+'.json')).read_text())
        F=np.load(p/'resultados'/(key+'.npz'))['full']
        a=solve(F,d['features'],round(d['scale']*10000)//5)
        assert a['k']==d['optimal']['model']['k']
        print(key,a['calls'],a['possible'],a['k'],a['subset'],a['bound'])
        out[key]=a
    (p/'resultados'/('separacion.json' if '--sin-ajuste' in sys.argv else 'cortes.json')).write_text(json.dumps(out,indent=2))
if __name__=='__main__':main()
