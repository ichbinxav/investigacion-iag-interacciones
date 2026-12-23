"""Solo tareas en que los cinco metodos acertaron (evita premiar al que se equivoca pronto). Analisis anadido DESPUES de ver E2."""
import json,sys,random
rows=[r for f in sys.argv[1:] for r in json.load(open(f)) if r['reg']=='related' and r['kind']!='cerradura'];rng=random.Random(5)
for o in ('X0','W1','W2','R100','R300','M300'):
    rs=[r for r in rows if r['o']==o and all(v[2] for v in r['m'].values())];w={}
    for r in rs:w.setdefault((r['kind'],r['w']),[]).append(r)
    v=list(w.values());print(o,len(rs),{m:round(sum(r['m'][m][0] for r in rs)/len(rs),1) for m in rs[0]['m']},end=' ')
    for a,b in (('reuso_L','frio_L'),('reuso_acum','frio_arbol')):
        f=lambda z:100*(1-sum(x['m'][a][0] for x in z)/sum(x['m'][b][0] for x in z))
        q=sorted(f([x for g in rng.choices(v,k=len(v)) for x in g]) for _ in range(2000));print(a+'/'+b,'%.1f [%.1f; %.1f]'%(f(rs),q[50],q[-51]),end=' ')
    print()
