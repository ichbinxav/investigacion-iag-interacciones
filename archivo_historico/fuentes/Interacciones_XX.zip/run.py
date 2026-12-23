import pandas as pd,numpy as np,zipfile,itertools as it
from sklearn.ensemble import RandomForestClassifier
from functools import lru_cache
a=pd.read_csv(zipfile.ZipFile('water.zip').open('water-treatment.data'),header=None,na_values='?')
a.index=pd.to_datetime(a[0].str[2:],format='%d/%m/%y')
a=a.sort_index().dropna(subset=[23,24,25,26])
v=a[[23,24,25,26]].values
b=np.column_stack([(v[:,0]<6.5)|(v[:,0]>8.5),v[:,1]>25,v[:,2]>100,v[:,3]>35])
from scipy.optimize import milp,LinearConstraint,Bounds
from scipy.sparse import csr_matrix
j=316
X=a[[1,3,9,10,15,16,22]].values
y=b[j:].ravel();n=len(y)
p=np.tile((b[:j].sum(0)+1)/(j+2),n//4)
rf=RandomForestClassifier(n_estimators=250,min_samples_leaf=8,random_state=20).fit(X[:j],b[:j])
r=np.stack([t[:,1] if t.shape[1]>1 else np.zeros(len(t)) for t in rf.predict_proba(X[j:])],axis=1).ravel()
pred=.5*p+.5*r
rows=[];audit=[];truth=[]
for job,masks,widths in [('15_grupos',range(1,16),[7,14,30,60]),('pares',[3,5,6,9,10,12],[7,14,30,60]),('global',[15],range(7,32)),('diario_y_ventanas',range(1,16),[1,7,14,30,60])]:
 qs=[];meta=[]
 for end in range(1,len(y)//4+1):
  for w in widths:
   if w>end:continue
   for mask in masks:
    q=np.array([4*i+t for i in range(end-w,end) for t in range(4) if mask>>t&1])
    qs.append(q);meta.append([job,end,w,mask])
 A=csr_matrix((np.ones(sum(map(len,qs))),np.concatenate(qs),np.cumsum([0]+list(map(len,qs)))),shape=(len(qs),n))
 actual=A@y>0
 truth.extend([m+[int(f)] for m,f in zip(meta,actual)])
 for city,fees in [('Urbandale',[5,20,20,10]),('Clinton',[15,25,25,15])]:
  c=np.tile(fees,n//4)
  def score(name,seen):
   pos=A@(seen&y)>0;neg=A@(~seen)==0
   assert (pos|neg).all() and np.array_equal(pos,actual)
   rows.append([job,city,name,len(qs),actual.sum(),seen.sum(),c@seen,0,0])
   audit.extend([[job,city,name,i//4+1,i%4,int(y[i])] for i in np.flatnonzero(seen)])
  score('panel',np.ones(n,bool))
  for name,s in [('precio',1/c),('frecuencia',p/c),('RF',pred/c)]:
   seen=np.zeros(n,bool)
   for q in qs:
    if np.any(seen[q]&y[q]):continue
    for i in q[np.argsort(-s[q],kind='stable')]:
     if seen[i]:continue
     seen[i]=1
     if y[i]:break
   score(name,seen)
  for name,s in [('cobertura',p/c),('XX',pred/c)]:
   seen=np.zeros(n,bool);active=np.ones(len(qs),bool)
   while active.any():
    cnt=A.T@active
    i=np.argmax(np.where(seen,-1,cnt*s));assert cnt[i]>0 and not seen[i]
    seen[i]=1
    if y[i]:active[A[:,i].nonzero()[0]]=False
    active &= A@(~seen)>0
   score(name,seen)
  # Minimal queries: every longer window is the union of shortest windows.
  # For all masks, singleton answers determine all other masks.
  core=[q for q,(_,e,w,h) in zip(qs,meta) if w==min(widths) and (len(masks)!=15 or h in [1,2,4,8])]
  for method,prob in [('XX_min',p),('XX_min_RF',pred)]:
   seen=np.zeros(n,bool)
   for q in core:
    if np.any(seen[q]&y[q]):continue
    for i in q[np.argsort(-(prob[q]/c[q]+q*1e-12))]:
     if seen[i]:continue
     seen[i]=1
     if y[i]:break
   score(method,seen)
  mandatory=np.asarray(A[~actual].sum(axis=0)).ravel()>0
  z=milp(c,integrality=np.ones(n),bounds=Bounds(mandatory.astype(float),1),constraints=LinearConstraint(A[actual].multiply(y.astype(float)),1,np.inf),options={'mip_rel_gap':0})
  assert z.success
  score('oraculo',z.x>.5)
d=pd.DataFrame(rows,columns='grupo tarifa metodo decisiones alertas mediciones USD FN FP'.split())
d.to_csv('resultados.csv',index=False)
pd.DataFrame(audit,columns='grupo tarifa metodo muestra parametro positivo'.split()).to_csv('certificados.csv',index=False)
pd.DataFrame(truth,columns='grupo fin ancho mascara alerta'.split()).to_csv('decisiones.csv',index=False)
print(d.pivot(index=['grupo','tarifa','decisiones','alertas'],columns='metodo',values='USD').to_string())
