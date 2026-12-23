import json,gzip,sys,time
import numpy as np,pandas as pd
from scipy.stats import binomtest,binom,betabinom
O=sys.argv[1];L=O+'/LXIX/'
z=np.load(L+'ensemble_scores.npz');C,Y,F=z['cost'],z['hit'],z['full'];names=[tuple(x) for x in json.load(open(L+'ensemble_names.json'))]
ids=[json.loads(l)['id'] for l in gzip.open(O+'/IX_Lanzar/questions.jsonl.gz','rt')];w=np.array([i[:4]=='wiki' for i in ids])
print('total',F.sum(),C.shape)
o=pd.read_csv(L+'oracle.csv')
h=lambda m:o[o.method==m].set_index('id').loc[ids].hit.to_numpy()
def mc(a,b,t):
 g=int(((a==1)&(b==0)).sum());l=int(((a==0)&(b==1)).sum());print(t,'+%d/-%d p=%.4g'%(g,l,binomtest(g,g+l).pvalue if g+l else 1))
I={n:k for k,n in enumerate(names)}
B=h('B');E=Y[:,I[('hybrid',5)]];mc(E,B,'E vs B')
for r in (3,10,20):mc(Y[:,I[('hybrid',r)]],B,'hybrid%d vs B'%r)
e=pd.read_csv(L+'ensemble_cf.csv.gz',usecols=['id','target','hit','cost']);G=e[np.isclose(e.target,.6)].set_index('id').loc[ids];mc(G.hit.to_numpy(),E,'G vs E')
r=pd.read_csv(L+'rescue_crossfit.csv.gz');R=r[np.isclose(r.target,.6)].set_index('id').loc[ids];mc(R.hit.to_numpy(),E,'L vs E');mc(R.hit.to_numpy(),B,'L vs B')
P=h('prior');print('prior falla',(P==0).sum())
print('PROMESA DE CALIBRACION: r fallos en 1000 de calibracion por corpus')
ad=pd.read_csv(L+'alldoc_plans.csv.gz',usecols=['domain','i','rule','hit','tokens']);ad['id']=ad.domain+':'+ad.i.astype(str)
def show(t,hit,r):
 m=(hit==0)
 for d,s in (('wiki',w),('hot',~w)):
  n=s.sum();k=m[s].sum();kp=(m&(P==1))[s].sum() 
  # predictiva exacta: fallos ~ BetaBinomial(n, r+1?, ...) : umbral = r-esimo valor => cobertura Beta(1001-(r),r)
  a=r+1;p=betabinom.sf(k-1,n,a,1001-a)
  p2=betabinom.sf(kp-1,n,a,1001-a)
  print(t,r,d,'esperados %.1f'%(n*(r+1)/1001),'reales',k,'p',round(p,5),'| sin contar los del filtro',kp,'p',round(p2,5))
for r in (0,1,3,5,10,20,30):show('hibrido',Y[:,I[('hybrid',r)]],r)
for r in (0,1,3,5,10,20,30):show('todos_docs',ad[ad.rule==r].set_index('id').loc[ids].hit.to_numpy(),r)
