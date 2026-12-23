"""H118 V2: límite de palabras de algebra.py y once coberturas con programación entera. Uso: programa CARPETA_V2 SALIDA"""
import sys,json,os
V=sys.argv[1];sal=os.path.abspath(sys.argv[2]);os.chdir(V);sys.path.insert(0,V)
import numpy as np
from scipy.optimize import milp,LinearConstraint,Bounds,linprog
from algebra import discover,verify_algebra
from copy import deepcopy
from teoria.verificar import check
from itertools import product
res={'limite':{}}
def mayoria(k,umbral,esp=False):
    n=1<<k
    return [[(2*i+a)%n for a in (0,1)] for i in range(n)],[int((i&31).bit_count()>=3 and not(esp and i&63==63)) if umbral is None else int(i.bit_count()>=umbral) for i in range(n)]
def lee(E,V_):
    def f(w):
        s=0
        for a in w:s=E[s][a]
        return V_[s]
    return f
for nom,(sis,ds) in {'campo':(mayoria(5,None),(3,4,5,6)),'esquina':(mayoria(6,None,True),(3,4,5,6)),'mayoria_de_7':(mayoria(7,4),(5,6,7))}.items():
    for d in ds:
        try:
            b,l=discover(lee(*sis),2,d);ok=verify_algebra(b,*sis);res['limite'][f'{nom} d={d}']=[l['tipos_finales'],l['sondeos'],ok]
        except Exception as e:res['limite'][f'{nom} d={d}']=['error '+type(e).__name__+' '+str(e)[:60]]
        print(nom,d,res['limite'][f'{nom} d={d}'],flush=True)
def cob(m,ms,r):
    A=np.array([[s>>i&1 for s in ms] for i in range(m)],float)
    x=milp(np.ones(len(ms)),constraints=LinearConstraint(A,lb=r),integrality=np.ones(len(ms)),bounds=Bounds(0,np.inf))
    assert x.status==0
    z=np.rint(x.x).astype(int);assert (A@z>=r).all()
    assert x.mip_gap<1e-6
    return int(z.sum())
tot=mal=mut=0;res['familias']={}
for t in json.load(open('teoria/tablas.json')):
    m,ms,inc=t['m'],t['mascaras'],t['incrementos'];q=len(inc);p=sum(inc);bad=0
    A=np.array([[s>>i&1 for s in ms] for i in range(m)],float)
    rho=linprog(np.ones(len(ms)),A_ub=-A,b_ub=-np.ones(m)).fun
    for r in range(1,2*q+2):
        pred=(r//q)*p+sum(inc[:r%q]);tot+=1;bad+=cob(m,ms,r)!=pred
    mal+=bad;assert check(t)
    for j in range(q):
        w=deepcopy(t);w['incrementos'][j]+=1
        try:check(w)
        except ValueError:mut+=1
    res['familias'][t['nombre']]=dict(p=p,q=q,rho=round(rho,6),p_q=round(p/q,6),r_probados=2*q+1,distintos=bad);print(t['nombre'],res['familias'][t['nombre']],flush=True)
res['resumen']=dict(comparaciones=tot,distintas=mal,mutaciones_rechazadas=mut)
B=[198,149,47,202,178,88,97,224];res['B_r15_r16']=[cob(8,B,15),cob(8,B,16),[sum(c for i,c in enumerate((4,2,3,3,6,5,8,4)) if s>>i&1) for s in B]]
print(res['resumen'],res['B_r15_r16']);json.dump(res,open(sal,'w'),indent=1)
