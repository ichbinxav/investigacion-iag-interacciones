"""uso: p2.py AQUI H116 semilla familia"""
import sys,json,time
A,H,seed,fam,out=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4],sys.argv[5]
sys.path.insert(0,H); sys.path.insert(0,A)
from propio import *; from rival import *
from isolated import bootstrap; from run import benchmark
from worlds import source; from compact import optimize; from inquire import learn
g,_=bootstrap(); filas=[]; t0=time.process_time(); cpu=dict(c=0,d=0)
for i,p in enumerate(benchmark(seed)[fam]):
    r=dict(f=fam,i=i,seed=seed)
    a,h=learn(g,*source(p)); W=maximal(list(h))
    r['a']=[a['queries'],a['input_items'],a['output_items'],a['model'] is not None and equivalentes(a['model'],p) is True]
    r['b']=[len(W),sum(map(len,W)),sum(len(h[w]) for w in W),r['a'][3]]
    b,_h=optimize(g,*source(p),mode='all'); r['b2']=[b['queries'],b['inputs'],b['outputs'],equivalentes(b['model'],p) is True]
    t=time.process_time(); c,hc=optimize(g,*source(p),walk=True); cpu['c']+=time.process_time()-t
    r['c']=[c['queries'],c['inputs'],c['outputs'],equivalentes(c['model'],p) is True and c['status']=='ready' and cota(c['model'],7,c['ids'],hc)]
    t=time.process_time(); d,hd,rep,tr=rival(g,*source(p),semilla=i); cpu['d']+=time.process_time()-t
    r['d']=[d['queries'],d['inputs'],d['outputs'],equivalentes(d['model'],p) is True and d['status']=='ready' and metodoH(d['model'],7,rep,tr,hd)]
    m=len(c['model']); r['m']=m
    e,_h=optimize(g,*source(p),bound=m,walk=True); r['exacta']=[e['queries'],e['inputs'],e['outputs'],equivalentes(e['model'],p) is True]
    filas.append(r)
json.dump(filas,open(out,'w'))
s={k:[sum(r[k][j] for r in filas) for j in range(4)] for k in ('a','b','b2','c','d','exacta')}
print(seed,fam,s,{k:round(v,1) for k,v in cpu.items()},round(time.process_time()-t0,1),flush=True)
