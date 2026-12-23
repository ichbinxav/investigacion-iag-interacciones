"""Intervalos compatibles con las 36 mediciones y el perfil exacto por orden.
La información adicional del perfil se extrae de la simulación exacta."""
import os,warnings
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import numpy as np,csv,json
from scipy.optimize import linprog,OptimizeWarning
from cuantica import out,n,sets,zeta,sup,haar,start,transform,sizes
from cotas import assess
from itertools import combinations
warnings.filterwarnings('ignore',category=OptimizeWarning,message='Unrecognized options detected.*')
def lp(c,A,b):
 sol=linprog(c,A_eq=A,b_eq=b,bounds=(0,None),method='highs',options={'threads':1,'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
 assert sol.success,sol.message
 assert np.max(abs(A@sol.x-b))<1e-7
 y=sol.eqlin.marginals
 # Con masa total uno, la mayor violación dual limita la corrección necesaria.
 assert max(A.T@y-c)<1e-7 and abs(b@y-sol.fun)<1e-7
 return sol.fun
def diameter(n,t,profile=None):
 # Simetrizar dentro de las dos partes es suficiente para el máximo entre
 # dos sistemas con consultas idénticas. La matriz agrega por orden e intersección.
 bins=np.array([(k,r) for k in range(1,n+1) for r in range(max(0,k-n+t),min(k,t)+1)])
 k,r=bins.T
 row=(k[None,:]==np.arange(1,n+1)[:,None]).astype(float)
 moments=np.stack([r,r*(r-1),r*(k-r)])
 both=np.hstack([moments,-moments])
 if profile is not None:
    zero=np.zeros_like(row)
    A=np.vstack([both,np.hstack([row,zero]),np.hstack([zero,row])])
    b=np.r_[np.zeros(3),profile,profile]
 else:
    A=np.vstack([both,np.hstack([row,-row]),np.r_[np.ones(len(r)),np.zeros(len(r))]])
    b=np.r_[np.zeros(3+n),1.]
 c=(r==0).astype(float)
 return -lp(np.r_[-c,c],A,b)
def check():
 grid=[]
 for n0 in range(3,17):
    for t in range(1,n0):
       d=diameter(n0,t)
       a=(t-1)**2//4
       if n0>=2*t:assert abs(d-a/(t+a))<1e-8
       assert d<=a/(t+a)+1e-7
       grid.append([n0,t,n0-t,d])
 with open(out/'diametros.csv','w',encoding='utf-8',newline='') as f:
    q=csv.writer(f);q.writerow(['n','borrados','conservados','maxima_diferencia']);q.writerows(grid)
 return grid
def main():
 grid=check()
 allm=np.arange(1,256)
 tests=np.array([i for i in range(256) if i.bit_count() in [1,2]])
 indicators=((tests[:,None]&allm)==0).astype(float)
 sizesA=(sizes[1:][None,:]==np.arange(1,9)[:,None]).astype(float)
 A=np.vstack([indicators,sizesA])
 A0=np.vstack([indicators,np.ones(255)])
 rows=[]
 for seed in range(24):
    rng=np.random.default_rng(20261221+seed);c=start()
    for j in range(13):
       if j in [0,2,4,8,12]:
          w=np.bincount(sup,weights=c.ravel()**2,minlength=256)
          mask,score,_,lo,hi,_,_=assess(w)
          obj=((allm&mask)==allm).astype(float)
          u=w[1:]
          low0=lp(obj,A0,A0@u);high0=-lp(-obj,A0,A0@u)
          low=lp(obj,A,A@u);high=-lp(-obj,A,A@u)
          diam=diameter(8,4,sizesA@u)
          assert lo-1e-7<=low0<=low+1e-7 and high0<=hi+1e-7 and high<=high0+1e-7
          assert low-1e-7<=score<=high+1e-7 and high-low<=diam+1e-7
          rows.append([seed,j,score,hi-lo,high0-low0,high-low,low,high,diam])
       if j<12:
          for i in range(j%2,n-1,2):c=transform(c,i,haar(4,rng))
 fields=['semilla','capas','R','ancho_momentos','ancho_36','ancho_perfil','inferior','superior','diametro_perfil']
 with open(out/'limites.csv','w',encoding='utf-8',newline='') as f:
    q=csv.writer(f);q.writerow(fields);q.writerows(rows)
 res={j:dict(zip(fields[2:],np.mean([r[2:] for r in rows if r[1]==j],axis=0).tolist())) for j in [0,2,4,8,12]}
 (out/'limites.json').write_text(json.dumps(res,indent=2))
 print(res)
if __name__=='__main__':main()
