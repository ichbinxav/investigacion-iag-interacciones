"""Comparacion secundaria, decidida DESPUES de ver la semilla 22: mi selector con objetivo 0,62 frente a L y G con objetivo 0,62,
y frente a L con objetivo 0,60 en tokens. mismo_gasto.py LXX carpeta semilla"""
import sys,numpy as np,pandas as pd
from scipy.stats import binomtest
O,c,s=sys.argv[1:4];d=pd.concat(pd.read_csv(f'{c}/c{s}_{k}.csv') for k in range(5));r=pd.read_csv(O+'/LXIX/rescue_crossfit.csv.gz');e=pd.read_csv(O+'/LXIX/ensemble_cf.csv.gz',usecols=['id','target','hit','cost'])
m=d[d.objetivo==.62].set_index('id').sort_index();F=m.completo.sum()
for n,q in (('L',r),('G',e)):
 v=q[np.isclose(q.target,.62)].set_index('id').loc[m.index];g=int((m.acierto>v.hit).sum());l=int((m.acierto<v.hit).sum())
 print(f'semilla {s} 0,62: mio {m.acierto.sum()} al {1-m.coste.sum()/F:.4f}; {n} {v.hit.sum()} al {1-v.cost.sum()/F:.4f}; +{g}/-{l} p={binomtest(g,g+l).pvalue:.5f}')
v=r[np.isclose(r.target,.6)].set_index('id').loc[m.index];a,b=m.coste.to_numpy(),v.cost.to_numpy();R=np.random.default_rng(22);t=[a[i].sum()/b[i].sum()-1 for i in (R.integers(0,len(a),len(a)) for _ in range(5000))]
print(f'  frente a L 0,60: evidencia {m.acierto.sum()} y {v.hit.sum()}; tokens {a.sum()/b.sum()-1:+.4f} IC95 {np.percentile(t,[2.5,97.5]).round(4)}')
