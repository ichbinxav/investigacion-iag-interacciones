"""Interacciones XXIV. Verification of every reported positive is mandatory."""
import numpy as np,pandas as pd,zipfile
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.impute import SimpleImputer
def inv(t):
 a=np.asarray(t,dtype=int)
 return int((a.cumsum()*(1-a)).sum())
def certificate(y,b):
 d=inv(y)
 assert d<=b
 return (y==1)|(np.arange(1,len(y)+1)>=(len(y)-sum(y))-(b-d))
def scan(n,b,ask):
 z=d=0
 pred=np.zeros(n,dtype='i1')
 for i in range(n-1,-1,-1):
  a=ask(i);pred[i]=a
  if a:d+=z
  else:z+=1
  if d>b:
   for j in range(i):pred[j]=ask(j)
   return pred,n,True
  if z+d>b:return pred,n-i,False
 return pred,n,False
def load():
 w=np.load('electricidad.npz')
 yield 'potencia',w['x'],w['y'].astype(int),4096
 with zipfile.ZipFile('steel.zip') as f:a=np.loadtxt(f.open('Faults.NNA'))
 yield 'manchas',a[:,:27],a[:,30].astype(int),32
 yield 'suciedad',a[:,:27],a[:,31].astype(int),32
 with zipfile.ZipFile('secom.zip') as f:
  x=np.loadtxt(f.open('secom.data'));y=np.loadtxt(f.open('secom_labels.data'),usecols=0)
 yield 'secom',x,(y==1).astype(int),32
def run():
 rows=[]; info=[]; saved={}
 for name,x,y,n in load():
  ix=np.random.default_rng(24).permutation(len(y))
  trn=0 if x.ndim==1 else (len(y)*2)//5
  tr,te=ix[:trn],ix[trn:]
  if trn:
   imp=SimpleImputer(strategy='median')
   f=ExtraTreesClassifier(n_estimators=200,random_state=24,n_jobs=2,class_weight='balanced')
   f.fit(imp.fit_transform(x[tr]),y[tr])
   score=f.predict_proba(imp.transform(x[te]))[:,1]
  else:score=x[te]
  used=(len(te)//n)*n
  vals=score[:used].reshape(-1,n)
  ids=np.take_along_axis(te[:used].reshape(-1,n),np.argsort(vals,axis=1,kind='stable'),axis=1)
  saved[name+'_id']=ids;saved[name+'_y']=y[ids].astype('i1')
  cal=[inv(y[a]) for a in ids[:19]]
  b=max(cal)
  info.append([name,len(y),int(y.sum()),trn,19*n,len(te)-used,len(ids)-19,n,b,sum(y[ids[19:]].ravel()),','.join(map(str,cal))])
  print(info[-1],flush=True)
  for j,nn in enumerate(ids[19:]):
   t=y[nn];d=inv(t);p=int(t.sum())
   for rule,budget in [('estricto',0),('calibrado',b),('doble_mas_uno',2*b+1),('retrospectivo',d),('completo',n*n//4)]:
    got=[]
    def label(k):got.append(k);return int(t[k])
    pred,q,reject=scan(n,budget,label)
    assert len(set(got))==q==len(got)
    fn=int(sum(pred!=t))
    opt=-1;over=-1
    if budget>=d:
     assert not fn and not reject
     opt=int(certificate(t,budget).sum());over=q-opt
     first=int(np.argmax(t))+1 if p else n+1
     assert q==n+1-max(1,min(first,n-p-(budget-d))) and opt<=q<=min(n,p+budget+1)
    if rule=='completo':assert q==n and fn==0
    rows.append([name,j,rule,n,p,d,budget,q,fn,int(reject),int(d<=budget),opt,over])
 np.savez_compressed('lotes.npz',**saved)
 pd.DataFrame(info,columns='fuente registros positivos entrenamiento calibracion sobrantes lotes n b positivos_prueba d_calibracion'.split()).to_csv('diseno.csv',index=False)
 f=pd.DataFrame(rows,columns='fuente lote regla n p d b consultas omitidos rechazo valido minimo exceso'.split())
 f.to_csv('lotes.csv',index=False)
 out=[]
 for (name,k),v in f.groupby(['fuente','regla'],sort=False):
  ok=v[v.valido==1]
  out.append([name,k,len(v),v.n.sum(),v.p.sum(),v.consultas.sum(),v.omitidos.sum(),(v.omitidos>0).sum(),len(v)-len(ok),v.rechazo.sum(),ok.consultas.sum(),ok.minimo.sum(),(ok.exceso==0).sum(),len(ok),v.d.max(),v.d.sum()])
 g=pd.DataFrame(out,columns='fuente regla lotes registros raros consultas omitidos lotes_con_omisiones fuera rechazados consultas_validos minimo_validos optimos validos d_max d_total'.split())
 g.to_csv('resumen.csv',index=False)
 print(g.to_string(index=False))
if __name__=='__main__':run()
