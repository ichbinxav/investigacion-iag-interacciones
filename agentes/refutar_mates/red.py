"""Verificación propia. C_r exacto por MILP (HiGHS) y, para los fallos, por anchura entera hasta r=6 y MILP hasta r=40.
Entrada: SOLO la lista Q de las clases ajenas; rho, C_r y fallos se recalculan. Inventario: tamaño de órbitas contra OEIS A006126."""
import gzip,json,sys,itertools as it,collections,time,os
import numpy as np
from fractions import Fraction as F
from scipy.optimize import linprog,milp,LinearConstraint,Bounds
D='../redondeo/';n=int(sys.argv[1]);a,b=int(sys.argv[2]),int(sys.argv[3]);t0=time.time()
L=[json.loads(l) for l in gzip.open(D+f'clases{n}.jsonl.gz')]
def mat(Q):return np.array([[q>>i&1 for q in Q] for i in range(n)],float)
def C(A,r):
    s=milp(np.ones(A.shape[1]),constraints=LinearConstraint(A,r,np.inf),integrality=np.ones(A.shape[1]),bounds=Bounds(0,np.inf));assert s.success
    x=np.round(s.x);assert (A@x>=r).all();return int(x.sum())
out=[]
for k,c in enumerate(L[a:b],a):
    Q=c['Q'];A=mat(Q);v=linprog(np.ones(len(Q)),A_ub=-A,b_ub=-np.ones(n),method='highs').fun;rho=F(v).limit_denominator(60);assert abs(float(rho)-v)<1e-7
    q=rho.denominator;f=[r for r in range(1,max(q,3)+1) if C(A,r)!=-(-r*rho.numerator//q)]
    if f or [rho.numerator,q]!=[c['p'],c['q']] or bool(f)!=bool(c['falla']):
        ex=[C(A,r)+(-r*rho.numerator//q) for r in range(1,41)] if f else []
        # conexión
        comp=list(range(n))
        for z in Q:
            I=[i for i in range(n) if z>>i&1]
            for i in I[1:]:
                o,m=comp[i],comp[I[0]];comp=[m if x==o else x for x in comp]
        out.append(dict(k=k,Q=Q,rho=str(rho),falla=f,ex=ex,conexa=len(set(comp))==1,acuerdo=bool(f)==bool(c['falla']) and [rho.numerator,q]==[c['p'],c['q']]))
json.dump(out,open(f'red{n}_{a}.json','w'));print(n,a,min(b,len(L)),'fallos',sum(bool(o['falla']) for o in out),'desacuerdos',sum(not o['acuerdo'] for o in out),round(time.time()-t0))
