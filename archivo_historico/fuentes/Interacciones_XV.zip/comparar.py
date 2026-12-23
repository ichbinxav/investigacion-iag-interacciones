import os
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
import numpy as np,pandas as pd
from sklearn.ensemble import RandomForestClassifier,ExtraTreesClassifier,HistGradientBoostingClassifier,AdaBoostClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis,QuadraticDiscriminantAnalysis
import csv
rows=[]
def group(x,y):
 v,i=np.unique(x,return_inverse=True)
 return v,np.bincount(i),np.bincount(i,weights=y).astype('i8')
def tax(i):
 d=pd.read_csv('%02d.parquet.csv'%i)
 return d
def gt(a):
 d=pd.concat(a);v,i=np.unique(d.s,return_inverse=True)
 return v,np.bincount(i,weights=d.n).astype('i8'),np.bincount(i,weights=d.n*d.y).astype('i8')
def bench(name,train,cal,test,extra=False):
 v,n,p=train;a,b,c=cal;x,w,y=test
 rng=np.random.default_rng(515)
 if n.sum()>16000:
  ids=rng.choice(2*len(n),16000,p=np.r_[n-p,p]/n.sum())
  xx=v[ids%len(n)];yy=(ids>=len(n)).astype(int)
 else:xx=np.repeat(np.tile(v,2),np.r_[n-p,p]);yy=np.repeat([0,1],[sum(n-p),sum(p)])
 mu=xx.mean();sigma=xx.std() or 1
 def scale(u):return ((u-mu)/sigma).reshape(-1,1)
 def record(tag,ask):
  reads=int(w[ask].sum());fn=int(y[~ask].sum());N=int(w.sum())
  rows.append([name,tag,int(n.sum()+b.sum()),N,int(y.sum()),reads,fn,round(100*(1-reads/N),5)])
  if tag=='XV':print(rows[-1],flush=True)
 pos=np.r_[v[p>0],a[c>0]]
 low=pos.min();margin=.05*(np.median(np.repeat(a,c))-low)
 record('XV',x>=low-margin)
 record('CorteSimple',x>=low)
 models=[LogisticRegression(),GaussianNB(),LinearDiscriminantAnalysis(),QuadraticDiscriminantAnalysis(reg_param=.1),KNeighborsClassifier(31),DecisionTreeClassifier(max_depth=6,random_state=515),RandomForestClassifier(n_estimators=30,min_samples_leaf=8,random_state=515),ExtraTreesClassifier(n_estimators=30,min_samples_leaf=8,random_state=515),HistGradientBoostingClassifier(max_iter=50,random_state=515),AdaBoostClassifier(n_estimators=25,random_state=515)]
 for clf in models:
  clf.fit(scale(xx),yy)
  cut=clf.predict_proba(scale(pos))[:,1].min()
  record(type(clf).__name__,clf.predict_proba(scale(x))[:,1]>=cut-1e-12)
def output():
 df=pd.DataFrame(rows,columns='sector modelo previo prueba eventos consultas omitidos ahorro_pct'.split())
 df.to_csv('resultados.csv',index=False)
 print(df.groupby('modelo').agg({'prueba':'sum','consultas':'sum','omitidos':'sum','ahorro_pct':'median'}).to_string())
bench('taxi',gt([tax(1)]),gt([tax(2)]),gt([tax(i) for i in range(3,11)]))
for name in 'electricidad agricultura meteorologia aviacion forestal joyeria acero vino inmobiliario banca'.split():
 d=np.load(name+'.npz');x=d['x'];y=d['y'];j=int(d['split']);i=j//2
 bench(name,group(x[:i],y[:i]),group(x[i:j],y[i:j]),group(x[j:],y[j:]))
output()
