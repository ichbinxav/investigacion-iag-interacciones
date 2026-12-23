"""Ampliacion no local: tareas al azar de su lenguaje, tareas nuevas de fuera, y rival de tabla completa."""
import sys,json
sys.path.insert(0,sys.argv[2])
from random import Random; from collections import Counter; from itertools import groupby
from nonlocal_rules import induce,execute_new,probes,signs,equations,solve,finish
from distant import primitive_library,checks
from rewrite import evolve,run,Reject,pretrain
from transfer_long import LONG
lib=primitive_library(); base,_=pretrain(); casos=checks(); R=Random(912360001)
filas_sondas=list(dict.fromkeys(probes()))
def tabla(ask):
    "rival: tabla completa de 64 firmas, sin buscar soporte minimo"
    rows=[(w,signs(w),tuple(ask(w))) for w in filas_sondas]; eq=equations(rows,63)
    if eq is None: return None
    for sol in solve(eq,{},[0]):
        for post in ('','R','S','SR'):
            if all(finish(tuple(v for v,b in zip(w,s) if sol.get(b,0)),post,lib)==y for w,s,y in rows):
                return lambda w: finish(tuple(v for v,b in zip(w,signs(w)) if sol.get(b,0)),post,lib)
def mide(f):
    p,_=induce(f,lib); t=tabla(f); r={}
    r['nolocal']=None if p is None else sum(execute_new(p,w,lib)!=f(w) for w in casos)
    r['tabla']=None if t is None else sum(t(w)!=f(w) for w in casos)
    r['soporte']=None if p is None else len(p['registers'])
    return r
azar=[]
for i in range(60):
    k=R.randint(1,6); reg=sorted(R.sample(range(6),k)); msk=sum(1<<j for j in reg); post=R.choice(['','R','S','SR'])
    tb={s:R.random()<.5 for s in range(64)}
    azar.append(mide(lambda w: finish(tuple(v for v,b in zip(w,signs(w)) if tb[b&msk]),post,lib)))
fuera={
 'mediana':lambda w: (sorted(w)[len(w)//2],) if w else (),
 'segunda_aparicion':lambda w: tuple(x for i,x in enumerate(w) if w[:i].count(x)==1),
 'dos_mayores_antes':lambda w: tuple(x for i,x in enumerate(w) if sum(y>x for y in w[:i])>=2),
 'mayor_que_vecino_izq':lambda w: tuple(x for i,x in enumerate(w) if i and x>w[i-1]),
 'pares':lambda w: tuple(x for x in w if x%2==0),
 'maximos_locales':lambda w: tuple(w[i] for i in range(1,len(w)-1) if w[i-1]<w[i]>w[i+1]),
 'orden_por_frecuencia':lambda w: tuple(sorted(w,key=lambda x:(-w.count(x),x))),
 'mitad_primera':lambda w: w[:len(w)//2],
 'aparece_tres':lambda w: tuple(x for x in w if w.count(x)>=3),
 'sin_extremos':lambda w: w[1:-1],
 'un_distinto_menor_antes':lambda w: tuple(x for i,x in enumerate(w) if len({y for y in w[:i] if y<x})==1),
 'intercambia_parejas':lambda w: tuple(w[i^1] if (i^1)<len(w) else w[i] for i in range(len(w)))}
of={}
for n,f in fuera.items():
    r=mide(f); _,p,m,_=evolve(base,f,[],True); r['local']=None
    if p is not None:
        e=0
        for w in casos:
            try: e+=run(p,w)!=f(w)
            except Reject: e+=1
        r['local']=e
    of[n]=r; print(n,r,flush=True)
s=dict(azar=dict(n=60,nolocal_propone=sum(r['nolocal'] is not None for r in azar),nolocal_exacta=sum(r['nolocal']==0 for r in azar),
  tabla_propone=sum(r['tabla'] is not None for r in azar),tabla_exacta=sum(r['tabla']==0 for r in azar)),
  banco_L_tabla=sum(mide(f)['tabla']==0 for _,f in LONG),fuera=of,casos=len(casos),sondas=len(filas_sondas))
print({k:v for k,v in s.items() if k!='fuera'}); json.dump(s,open(sys.argv[1]+'/p7.json','w'),indent=0)
