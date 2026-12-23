"""Identificar las 16 reglas de una red de H140 con DOS intervenciones: X fijo y un segundo estimulo calculado solo con las respuestas al primero.
prepara: escribe lo que sigue siendo posible en cada salida (entrada de segundo.c). comprueba: aplica el segundo estimulo y contrasta con la red.
Uso: adaptado.py CARPETA_H140 prepara|comprueba semilla_ini n [salida de segundo.c]"""
import sys;sys.path.insert(0,sys.argv[1])
import discover as a
from collections import defaultdict,Counter
from holdout.worlds import build
X=[14+7*i for i in range(16)];K=defaultdict(list)
for r in a.RULES:K[a.apply(r,X)].append(r)
S=range(int(sys.argv[3]),int(sys.argv[3])+int(sys.argv[4]));OP=dict(copy=0,min=1,max=2,gap=3)
if sys.argv[2]=='prepara':
 for s in S:
  y=build(s)[0](X);cl=[K[v] for v in sorted(set(y)) if len(K[v])>1]
  print(s,len(cl),*[z for R in cl for z in [len(R)]+[q for o,i,j,d in R for q in (OP[o],i,j,d)]])
else:
 c=Counter();lect=imp=0;F={int(l.split()[0]):list(map(int,l.split()[1:])) for l in open(sys.argv[5])};P=[]
 for s in S:
  if s not in F:continue
  bc,p,*Y=F[s];tick,meta=build(s);y1=tick(X);P.append(p);c['redes']+=1
  if bc:c['sin segundo estimulo limpio']+=1
  y2=tick(Y);V=[[r for r in K[y1[j]] if a.apply(r,Y)==y2[j]] for j in range(16)];unica=all(len(v)==1 for v in V)
  assert unica or bc
  assert all(tuple(m) in v for v,m in zip(V,meta['rules']))
  c['identificadas con 2']+=unica;lect+=16+sum(len(K[v])>1 for v in y1);imp+=2
  if not unica: # tercero, elegido del repertorio de H140 (192) sin mirar la red; se leen solo las salidas dudosas
   ids=[j for j in range(16) if len(V[j])>1];Z=next(z for z in a.POOL if all(len({a.apply(r,z) for r in V[j]})==len(V[j]) for j in ids))
   y3=tick(list(Z));V=[[r for r in V[j] if a.apply(r,Z)==y3[j]] for j in range(16)];lect+=len(ids);imp+=1;c['con 3']+=1
  assert [list(v[0]) for v in V]==meta['rules'] and all(len(v)==1 for v in V)
  # con UNA intervencion cualquiera, copia/min/max de i siempre empata con otra regla sobre i
  c['una sola no puede']+=any(r[0]!='gap' for r in meta['rules'])
 print(dict(c),'intervenciones',imp,'lecturas',lect,'pasos de busqueda mediana y maximo',sorted(P)[len(P)//2],max(P))
