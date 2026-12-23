"""Auditoria 26. ¿Ayuda dar menos peso a quien falla mucho? Solo las 3.000 imagenes de desarrollo. TECHO: usa el acierto real de cada persona, que en vivo no se sabe."""
import os,sys,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from parada import *
q=np.bincount(A,L==T)/200
for corte in (0,.8,.9):
    usa=q[A]>=corte;a,b=A[usa],I[usa];l=L[usa];v=np.bincount(b,minlength=NI);i0=np.r_[0,np.cumsum(v)[:-1]];out={}
    for s in range(100,110):
        pos=np.random.default_rng(s).permutation(NP);o=np.lexsort((pos[a],b));M=l[o][i0[:,None]+np.arange(TOPE)][DEV];t=traza_vent(M)
        for nom,pt in PT.items():
            for m in (3,4): n,g=para(*t,m,pt);out.setdefault((nom,m),[]).append((n.mean(),100*(P[DEV,g]!=mx[DEV]).mean(),100*(g!=ver[DEV]).mean()))
    print('sin personas por debajo de',corte,'quita',int((q<corte).sum()),{k:np.mean(x,0).round(2).tolist() for k,x in out.items()})
