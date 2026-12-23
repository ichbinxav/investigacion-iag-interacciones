"""Límite exacto de indeterminación con borrados de orden dos. Aritmética racional y datos simulados."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np,csv,json
from fractions import Fraction as F
from math import comb
from itertools import combinations
from cuantica import out,n,sets,zeta,sup,haar,start,transform
def family(t):
 j=(t+1)//2
 a=(j-1)*(t-j)
 d=F(a,t+a)
 # A admite cero pérdidas o j. B admite 1 o t. Condicionar a r y tomar
 # un soporte uniforme de r posiciones del conjunto borrado y t-r del resto.
 A={0:d,j:1-d}
 v=F(j-1,(t-1)*(t+1-j))
 B={1:1-v,t:v}
 def mom(P):return [sum(p*(r**i) for r,p in P.items()) for i in [0,1,2]]
 assert mom(A)==mom(B)
 assert A[0]-B.get(0,0)==d
 for r in range(t+1):
    h=(r-1)*(r-t)
    assert h>=-a
    assert F(h,t)<=int(r==0)<=F(h+a,t+a)
 if t<=7:
    # Comprobación por enumeración de cada borrado, además del cálculo analítico.
    terms=list(combinations(range(2*t),t))
    visible=np.array([sum(1<<j for j in c) for c in terms])
    mass=[]
    for P in [A,B]:
       m=np.array([float(P.get(r,F(0))/(comb(t,r)**2)) for r in (sum(j<t for j in c) for c in terms)])
       assert abs(m.sum()-1)<1e-10
       mass.append(m)
    for k in [1,2]:
       for I in combinations(range(2*t),k):
          sel=(visible&sum(1<<j for j in I))==0
          assert abs((mass[0][sel]-mass[1][sel]).sum())<1e-10
    assert abs(mass[0][-1]-mass[1][-1]-float(d))<1e-10
 return [t,j,str(d),float(d),str(v)]
pairs=np.array(list(combinations(range(n),2)))
drop=np.array([[(s&(1<<i))==0 for i in range(n)] for s in sets],float)
both=drop[:,pairs[:,0]]*drop[:,pairs[:,1]]
def assess(w):
 # El algoritmo recibe solo las puntuaciones de borrados simples y dobles.
 f=zeta(w)
 single=1-f[255-(1<<np.arange(8))]
 intersect=single[pairs].sum(1)-(1-f[255-(1<<pairs).sum(1)])
 mu=drop@single;v=both@intersect
 linear=1-mu+.5*v
 low=np.maximum(0,linear)
 high=np.min(np.stack([1-2*mu/(k+1)+2*v/(k*(k+1)) for k in range(1,5)]),axis=0)
 assert np.min(high-low)>-1e-10 and np.max(high-low)<=1/3+1e-10
 pick=np.argmax(linear)
 # Solo en la auditoría se emplea la respuesta exacta para cada uno de los 70 conjuntos.
 target=f[sets]
 assert np.all(low<=target+1e-10) and np.all(high>=target-1e-10)
 cert=min(high.max()-low[pick],1/3)
 assert target.max()-target[pick]<=cert+1e-10
 return [int(sets[pick]),target[pick],target.max(),max(0.,low[pick]),min(1.,high[pick]),max(0.,cert),float((high-low).mean())]
def main():
 with open(out/'incertidumbre.csv','w',encoding='utf-8',newline='') as f:
    q=csv.writer(f);q.writerow(['borrados','j','diametro_exacto','diametro','probabilidad_t_en_B'])
    q.writerows(family(t) for t in range(3,101))
 rows=[]
 for seed in range(24):
    rng=np.random.default_rng(20261221+seed);c=start()
    for j in range(13):
       if j in [0,2,4,8,12]:
          w=np.bincount(sup,weights=c.ravel()**2,minlength=256)
          rows.append([seed,j]+assess(w))
       if j<12:
          for i in range(j%2,n-1,2):c=transform(c,i,haar(4,rng))
 fields=['semilla','capas','seleccion','logrado','optimo','minimo','maximo','cota_perdida','ancho_medio']
 with open(out/'certificados.csv','w',encoding='utf-8',newline='') as f:
    q=csv.writer(f);q.writerow(fields);q.writerows(rows)
 res={j:dict(zip(fields[3:],np.mean([r[3:] for r in rows if r[1]==j],axis=0).tolist())) for j in [0,2,4,8,12]}
 (out/'cotas.json').write_text(json.dumps(res,indent=2))
 print(res)
if __name__=='__main__':main()
