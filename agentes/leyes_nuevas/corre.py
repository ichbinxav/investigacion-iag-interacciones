"""uso: corre.py salida.jsonl semilla0 semilla1 [limite_s]  -- una semilla = un mundo por tipo, tamano y ruido. Reanudable."""
import sys,json,time,os,itertools as it; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from leyes import *; from metodos import analiza,predice
sal,s0,s1=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); lim=float(sys.argv[4]) if len(sys.argv)>4 else 100
hechos=set()
if os.path.exists(sal):
    for l in open(sal): d=json.loads(l); hechos.add((d['s'],d['tipo'],d['n'],d['eps']))
t0=time.time(); f=open(sal,'a'); k=0; tot=0
for s,n,eps,tp in it.product(range(s0,s1),(150,400,1000),(.05,.15,.30),TIPOS):
    tot+=1
    if (s,tp,n,eps) in hechos: continue
    if time.time()-t0>lim: print('PENDIENTE',k); sys.exit(3)
    w=mundo(tp,n,eps,s); R=analiza(w['X'],w['y'],n,s); y=w['y'][n:]
    d=dict(s=s,tipo=tp,n=n,eps=eps,techo=float((w['f'][n:]==y).mean()) if tp!='sinley' else .2,info=w['info'],est={},acc={})
    for m,(e,p,x) in R.items(): d['est'][m]=e; d['acc'][m]=float((p==y).mean())
    x=R['residuo_permutado'][2]; d['p']=[x['p_obs'],x['p_mem']]; x=R['certificado'][2]; d['ev']=x['ev']; m=x['m']; d['modelo']=m['clase']+(':'+m['modo'] if 'modo' in m else '')
    if 'leyes' in m:
        d['leyes']=[int(v) for v in m['leyes']]
        if 'G' in m:
            H=w['H'][:n]; S=len(m['leyes']); Q=max(S,H.max()+1); d['H_ac']=max(float((np.array(pp)[m['G']]==H).mean()) for pp in it.permutations(range(Q)))
    if w['info'].get('A') is not None and tp in('oc_despl','oc_leyes'):
        d['filtro']=float((predice(dict(clase='oculta',modo='markov',leyes=w['info']['leyes'],A=np.array(w['info']['A']),q=1-eps*(K-1)/K),w['X'],w['y'],n)==y).mean())
    f.write(json.dumps(d)+'\n'); f.flush(); k+=1
print('COMPLETO',k,'nuevos de',tot,round(time.time()-t0,1),'s')
