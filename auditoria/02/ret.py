# desviacion por mundo de acierto a 120 obs entre inventora y nueva; y suelos
import json,glob,numpy as np,sys
R={}
for f in glob.glob(sys.argv[1]+'/v3/ex_*.jsonl'):
    for l in open(f): r=json.loads(l); R[r['q'],r['v'],r['k'],r['maquina']]=r
for a,b in (('inventora_otra','nueva'),('memoria','nueva'),('inventora','nueva')):
    d=[R[k]['notas'][min(3,len(R[k]['notas'])-1)]-R[k[:3]+(b,)]['notas'][min(3,len(R[k[:3]+(b,)]['notas'])-1)] for k in R if k[3]==a and k[:3]+(b,) in R]; d=100*np.array(d); print(a,b,len(d),'media',d.mean().round(1),'sd',d.std(ddof=1).round(1))
N=[R[k] for k in R]; print('seg max',max(r['seg'] for r in N),'errores',sum(bool(r.get('error')) for r in N))
A=[x for r in N for x in r['notas'][3:]]; print('notas desde 120 obs entre .93 y .95:',sum(.93<=x<.95 for x in A),'de',len(A))
