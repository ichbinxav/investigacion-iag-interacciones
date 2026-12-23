import json,glob,numpy as np,sys
from collections import defaultdict
P=sys.argv[1]; R=defaultdict(dict)
for f in sorted(glob.glob(P+'/v3/ex_*.jsonl')):
    for l in open(f):
        r=json.loads(l); R[r['q'],r['v'],r['k']][r['maquina']]=r
ms=sorted({m for x in R.values() for m in x}); print(ms)
for q in sorted({k[0] for k in R}):
    for a in ms:
        for b in ms:
            if (a,b) not in (('inventora','nueva'),('inventora','memoria'),('inventora','otra'),('inventora','inventora_otra'),('referencia','nueva'),('memoria','nueva'),('inventora_otra','nueva'),('otra','nueva')): continue
            K=[k for k in R if k[0]==q and a in R[k] and b in R[k]]
            if len(K)<6: continue
            out=[]
            for cap in (480,960,1920):
                f=lambda m:np.array([cap if R[k][m]['coste']==960 else R[k][m]['coste'] for k in K]); d=np.log(f(b)/f(a)); out.append(1-np.exp(-d.mean()))
                if cap==960: d9=d
            v=np.array([k[1] for k in K]); por=[d9[v==x].mean() for x in sorted(set(v))]; sw=np.sqrt(np.mean([d9[v==x].var(ddof=1) for x in set(v)]))
            tot=lambda m:np.array([R[k][m]['coste']+R[k][m]['seg']/.02 for k in K]); 
            print(q,a,'vs',b,'n',len(K),'ahorro cap480/960/1920',[round(100*x) for x in out],'por vida',[round(100*(1-np.exp(-x))) for x in por],'sd mundo %.2f'%sw,'ahorro coste total(log) %.0f'%(100*(1-np.exp(-np.log(tot(b)/tot(a)).mean()))),'no llega',sum(R[k][a]['coste']==960 for k in K),sum(R[k][b]['coste']==960 for k in K))
for D in ('v3','v4'):
    for f in sorted(glob.glob(P+f'/{D}/vida_*.jsonl')):
        L=[json.loads(l) for l in open(f)]
        print(D,f.split('/')[-1],len(L),'no llega',sum(x['coste']==960 for x in L),'obs',np.mean([x['obs'] for x in L]).round(),'seg %.1f entre %.2f neg %d errores %d t/mundo %.1f'%(np.mean([x['seg'] for x in L]),np.mean([x['entre'] for x in L]),sum(x['entre']<0 for x in L),sum(bool(x['error']) if 'error' in x else 0 for x in L),L[-1]['t']/len(L)))
for f in sorted(glob.glob(sys.argv[2]+'/sitio_*.jsonl')):
    L=[json.loads(l) for l in open(f)]; d=np.log([x['n']/x['r'] for x in L]); v=np.array([x['v'] for x in L]); print(f.split('/')[-1],len(L),'vidas',len(set(v)),'ahorro Ref %.0f'%(100*(1-np.exp(-d.mean()))),'sd %.2f'%d.std(ddof=1),{int(x):round(100*(1-np.exp(-d[v==x].mean()))) for x in set(v)},'nueva no llega',sum(x['n']==960 for x in L))
