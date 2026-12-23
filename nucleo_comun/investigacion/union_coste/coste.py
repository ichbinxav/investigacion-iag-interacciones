"""Modelo de coste total. Una funcion por formula del INFORME."""
from math import log, sqrt, ceil, floor, inf
def variable(ent,sal,cpu_s,pe=2e-6,ps=8e-6,pcpu=1/3600,reint=0.,cref=0.,err=0.,V=0.):
    return ent*pe+sal*ps+cpu_s*pcpu+reint*cref+err*V
def volumen(D,s): return D/s if s>0 else inf                       # T1
def certificado(s,V,a,delta=.05,D0=0.):                             # T2
    k=log(1/delta); t=1/(1+sqrt(1+D0*s/(k*a*V))) if a*V>0 else 0    # reparto optimo del ahorro
    p=t*s/V; n=ceil(log(delta)/log(1-p)) if 0<p<1 else 1
    return dict(theta=t,casos=n,N=(D0+a*n)/((1-t)*s))
def auditoria(lam,n,L,a,R=0.):                                      # T3
    al=min(1.,sqrt(lam*n*L/a)); return al, al*a+lam*(n*L/al+R)
def cache(rho,w,r,q): return (w+(q-1)*r)/q-rho                      # T4: >0 gana seleccionar
def q_empate(rho,w,r): return (w-r)/(rho-r) if rho>r else inf
def capacidad(M,W,porconv): return max(0,floor((M-W)/porconv))      # T5
