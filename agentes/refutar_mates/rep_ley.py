"""Repite con el código ajeno una semilla del examen y mide una semilla nueva; además prueba C1 con ruidos y n no usados."""
import sys,json;B='../leyes_nuevas/';sys.dont_write_bytecode=True;sys.path.insert(0,B)
import numpy as np;from leyes import *;from metodos import analiza
s=int(sys.argv[1]);eps=[float(sys.argv[2])];R={(d['s'],d['tipo'],d['n'],d['eps']):d for a in(910000,910010,910020) for d in map(json.loads,open(B+f'examen/e_{a}.jsonl'))};o=open(f'ley_{s}_{eps[0]}.jsonl','w')
for n in(150,400,1000):
    for e in eps:
        for tp in TIPOS:
            w=mundo(tp,n,e,s);r=analiza(w['X'],w['y'],n,s);y=w['y'][n:]
            d=dict(tipo=tp,n=n,eps=e,est={m:v[0] for m,v in r.items()},acc={m:float((v[1]==y).mean()) for m,v in r.items()});k=R.get((s,tp,n,e))
            if k:d['igual']=k['est']==d['est'] and all(abs(k['acc'][m]-d['acc'][m])<1e-9 for m in d['acc'])
            o.write(json.dumps(d)+'\n');o.flush()
