import os
for t in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[t]='1'
from datos import datasets
from plan import *
import csv
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import ExtraTreesClassifier
from scipy.stats import rankdata
def scores(A,L,Y,a,b):
 yield 'orden',-np.arange(len(A)-a)
 best=(-1,None,None)
 for i in range(A.shape[1]):
  col=A[:a,i]
  if col.min()==col.max():continue
  auc=(rankdata(col)[Y[:a]==1].mean()-(a+1)*.5)/(a-Y[:a].sum())
  if abs(auc)>best[0]:best=(abs(auc),i,1 if auc>=0 else -1)
 _,i,s=best
 yield ('+' if s>0 else '-')+L[i],s*A[a:,i]
 for tag,clf in [('arbol',DecisionTreeClassifier(max_leaf_nodes=32,min_samples_leaf=10,random_state=413)),('bosque40',ExtraTreesClassifier(n_estimators=40,n_jobs=2,min_samples_leaf=2,max_features=.65,random_state=413))]:
  clf.fit(A[:a],Y[:a]); yield tag,clf.predict_proba(A[a:])[:,1]
def grid(n):
 return np.unique(np.rint(n*np.r_[np.linspace(0,1,513),np.geomspace(.00001,.1,80),1-np.geomspace(.00001,.1,80)]).astype('i8'))
def resize(cuts,n,m):return sorted(set(round(i*m/n) for i in cuts))
def trial(name,A,L,raw,t):
 y=(raw>=t).astype('i1');a=len(y)//5;b=2*a;n=b-a;m=len(y)-b
 V=y[a:b];T=y[b:];G=grid(n)
 print(name,t,len(y),a,n,m,int(y[:a].sum()),int(V.sum()),int(T.sum()),flush=True)
 options=[]
 for tag,sc in scores(A,L,y,a,b):
  vs=sc[:n];ts=sc[n:];v=V[np.argsort(-vs,kind='stable')]
  options.append((tag,vs,ts,v))
 for fee in (64,8,512):
  pool=[]
  for tag,vs,ts,v in options:
   cost,cuts=plan(v,G,fee)
   assert cost==evaluate(v,cuts)[0]+fee*(len(cuts)-1)
   pool.append((cost,tag,vs,ts,v,cuts))
   w2.writerow([name,t,fee,tag,cost,len(cuts)-1])
  cost,tag,vs,ts,v,cuts=min(pool,key=lambda p:p[0])
  threshold=float(vs[V==1].min()) if V.any() else float('inf')
  naive=ts>=threshold
  order=np.argsort(-ts,kind='stable');test=T[order];C=resize(cuts,n,m)
  K=len(C)-1
  # Fit ordinary equal-width partitions on the validation ranking, independently of test labels.
  eq=min([1,2,4,8,16,32,64,128,256,512],key=lambda k:evaluate(v,np.linspace(0,n,k+1,dtype=int))[0]+k*fee)
  r,rows=evaluate(test,C)
  for i,j,k,h in rows:w3.writerow([name,t,fee,i,j,k,h])
  def price(seq,cut):return evaluate(seq,cut)[0]+fee*(len(cut)-1)
  orig=price(T,[0,m]);one=price(test,[0,m]);eqc=price(test,np.linspace(0,m,eq+1,dtype=int))
  fair=price(test,np.linspace(0,m,K+1,dtype=int))
  row=[name,t,fee,len(y),a,n,m,int(T.sum()),tag,K,r,r+K*fee,orig,one,fair,eq,eqc,int(naive.sum()),int(T[~naive].sum()),threshold]
  w.writerow(row);f.flush()
  if fee==64:
   print(row,flush=True)
   stress=test[::-1].copy()
   # Isolated new exception at the last rank when it was previously negative.
   mod=test.copy();mod[-1]=1
   for mode,z in [('invertir',stress),('ultimo',mod)]:
    zq,zrows=evaluate(z,C)
    w4.writerow([name,t,mode,int(z.sum()),zq,len(zrows),int(test[-1]==0 and mode=='ultimo')])
if __name__=='__main__':
 with open('prueba.csv','w') as f,open('seleccion.csv','w') as g,open('tramos.csv','w') as h,open('estres.csv','w') as j:
  w,w2,w3,w4=[csv.writer(i) for i in (f,g,h,j)]
  w.writerow('data threshold fee total train validation test positive chosen counters queries cost original one equal_K equal_k_opt equal_opt_cost naive_checked naive_missed naive_threshold'.split())
  w2.writerow('data threshold fee ranker validation_cost counters'.split())
  w3.writerow('data threshold fee start end count reads'.split())
  w4.writerow('data threshold case positives queries counters added'.split())
  for name,A,L,raw,ts in datasets():
   for t in ts:trial(name,A,L,raw,t)

