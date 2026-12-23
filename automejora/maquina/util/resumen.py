"coste (media geometrica) y cociente entre maquinas, por tipo de mundo; intervalo por vidas si hay 3 o mas"
import json,glob,sys,math
from collections import defaultdict
O=['nueva','agente','compresor','memoria','otra','inventora','referencia']; R=defaultdict(dict)
for D in sys.argv[1:]:
    for f in glob.glob(D+'/ex_*.jsonl'):
        for l in open(f): r=json.loads(l); R[r['q'],r['v'],r['k']][r['maquina']]=r
ms=[m for m in O if any(m in x for x in R.values())]; T=[0,0,12.71,4.30,3.18,2.78,2.57,2.45,2.36,2.31,2.26,2.23]
for q in sorted({k[0] for k in R})+['TODOS']:
    N=[k for k in R if (k[0]==q or q=='TODOS') and all(m in R[k] for m in ms)]; print(f"{q}: {len(N)} mundos, {len({k[1] for k in N})} vidas")
    if not N: continue
    for m in ms:
        g=math.exp(sum(math.log(R[k][m]['coste']) for k in N)/len(N)); o=''
        for b in ms:
            if b==m or (b!='nueva' and m!='inventora'): continue
            vs=defaultdict(list); [vs[k[1]].append(math.log(R[k][m]['coste']/R[k][b]['coste'])) for k in N]; z=[sum(v)/len(v) for v in vs.values()]; c=sum(z)/len(z); s=(sum((x-c)**2 for x in z)/(len(z)-1))**.5 if len(z)>1 else 0
            o+=f"  /{b} {math.exp(c):.2f}"+(f" [{math.exp(c-T[len(z)]*s/len(z)**.5):.2f}-{math.exp(c+T[len(z)]*s/len(z)**.5):.2f}]" if len(z)>2 else '')
        print(f"   {m:15s} {g:5.0f} obs, no llega {sum(R[k][m]['coste']==960 for k in N):2d}, {sum(R[k][m]['seg'] for k in N)/len(N):4.1f} s |{o}")
