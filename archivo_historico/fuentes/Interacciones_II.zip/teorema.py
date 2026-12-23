"""Verificación finita independiente de las demostraciones del informe."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from itertools import combinations,product
import numpy as np,csv,json
from pathlib import Path
out=Path(__file__).parent/'resultados';out.mkdir(exist_ok=True)
def exact():
 n=6; states=np.arange(1<<n)
 X=2*((states[:,None]>>np.arange(n))&1)-1
 examples=[['123','145','246','356'],['124','135','236','456']]
 R=[]
 for blocks in examples:
    f=sum(X[:,[int(q)-1 for q in t]].prod(1) for t in blocks)/2
    assert f.mean()==0 and np.mean(f*f)==1
    computed=[]
    for mask in states:
       labels=states&mask
       mean=np.bincount(labels,weights=f)[labels]/np.bincount(labels)[labels]
       score=1-np.mean((f-mean)**2)
       pred=sum(all(mask&(1<<(int(q)-1)) for q in t) for t in blocks)/4
       assert score==pred
       computed.append(score)
    R.append(np.array(computed))
 sizes=np.array([i.bit_count() for i in range(64)])
 for p in np.linspace(0,1,101):
    assert np.allclose(np.array(R)@(p**sizes*(1-p)**(n-sizes)),p**3)
 assert np.array_equal(R[0][sizes>=4],R[1][sizes>=4])
 assert np.all((R[0]*R[1])[sizes==3]==0)
 with open(out/'seis.csv','w',encoding='utf-8',newline='') as f:
    q=csv.writer(f);q.writerow(['mascara','visibles','R_A','R_B']);q.writerows(zip(states,sizes,*R))
 return examples
def general(d,m):
 # d+1 grupos de m variables. Índices que suman s módulo m.
 n=(d+1)*m
 sets=np.array([sum(1<<(j*m+i) for j,i in enumerate(a)) for a in product(range(m),repeat=d+1)],'i8')
 shift=np.array([sum(a)%m for a in product(range(m),repeat=d+1)])
 # Recuento exacto de conjuntos de soporte que sobreviven a cada borrado.
 nq=0
 for h in range(1,d+1):
    for sub in combinations(range(n),h):
       mask=sum(1<<i for i in sub)
       hist=np.bincount(shift[(sets&mask)==0],minlength=m)
       assert hist.min()==hist.max()
       nq+=1
 # Solo los soportes conservan masa entre las elecciones de d+1 variables.
 assert len(sets)==len(set(sets))==m**(d+1)
 assert np.all(np.bincount(shift)==m**d)
 import math
 return [d,m,n,m**d,nq,math.comb(n,d+1),1/m**d,1/m]
def positive():
 rng=np.random.default_rng(20261221)
 n=8
 counts=np.array([s.bit_count() for s in range(2**n)])
 subset=np.arange(2**n)
 def zeta(w):
    v=w.copy()
    for i in range(n):
       part=v.reshape(-1,2,2**i);part[:,1]+=part[:,0]
    return v
 worst=0.
 for _ in range(2000):
    w=rng.exponential(size=2**n);w[0]=0
    w[counts>=3]*=10**rng.uniform(-5,1)
    w/=w.sum()
    vis=counts==rng.integers(3,8)
    best=zeta(w)[vis]
    partial=zeta(w*(counts<=2))[vis]
    gap=best.max()-best[partial.argmax()]
    tau=w[counts>=3].sum()
    assert gap<=tau+1e-12
    worst=max(worst,gap/tau)
 return worst
if __name__=='__main__':
 ex=exact()
 rows=[general(d,m) for d,mmax in [(1,10),(2,10),(3,6),(4,4)] for m in range(2,mmax+1)]
 with open(out/'familia.csv','w',encoding='utf-8',newline='') as f:
    q=csv.writer(f);q.writerow(['orden_maximo_borrado','m','n','terminos','borrados','selecciones','optimo','garantia_relativa']);q.writerows(rows)
 r=dict(ejemplos=ex,familias=len(rows),consultas=sum(r[4] for r in rows),pruebas_positivas=2000,max_cociente=positive())
 (out/'teorema.json').write_text(json.dumps(r,indent=2))
 print(r)
