import numpy as np,pandas as pd, sklearn
from sklearn.ensemble import ExtraTreesClassifier
print(np.__version__,pd.__version__,sklearn.__version__)
old=pd.read_csv('economia.csv').set_index('sector')
trial=[];hist=[];pi=[]
def test(method,q):
 c=int(w[q].sum());f=int(w[y&~q].sum());assert len(q)==len(y)
 trial.append([n,method,N,P,c,f,100*(1-c/N)])
 print(trial[-1],flush=True)
for n,row in old.iterrows():
 N=int(row.prueba);P=int(row.eventos)
 if n=='taxi':
  d=pd.concat([pd.read_csv('%02d.parquet.csv'%m).assign(m=m) for m in range(3,11)],ignore_index=True)
  y=d.y.values.astype(bool);w=d.n.values
  def risk(t):return t.s-2*t.dist
  test('subtotal o residuo',((d.s>=70)|(risk(d)<=-20)).values)
  for keys in [['s','dist'],['m','s','dist']]:
   test('oraculo '+str(keys),d.groupby(keys).y.transform('max').values.astype(bool))
 else:
  z=np.load(n+'.npz');j=int(z['split']);x=z['x'];b=z['y'].astype(bool);y=b[j:];w=np.ones(len(y),dtype=int)
  if n in ['electricidad','agricultura','meteorologia','forestal']:
   p=x[:j][b[:j]];t=p.min()-.05*(np.median(x[j//2:j][b[j//2:j]])-p.min());test('XV',x[j:]>=t)
  else:
   a=np.load(n+'_aux.npz')['a']
   if n=='aviacion':
    test('reloj final', (a[j:]>=180)|(x[j:]>=180)|~np.isfinite(a[j:]))
    test("reloj alineado",(x[j:]+(a[j:]-x[j:]+720)%1440-720>=180)|(x[j:]>=180)|~np.isfinite(a[j:]))
   else:
    if n=='acero':test('area con margen 50%',x[j:]>=1.5*x[:j][b[:j]].min())
    for leaf in [2,20,100]:
     k=j//2; model=ExtraTreesClassifier(n_estimators=128,min_samples_leaf=leaf,random_state=515,n_jobs=2).fit(a[:k],b[:k])
     s=model.predict_proba(a[k:])[:,1];cut=s[:j-k][b[k:j]].min()
     test('ET'+str(leaf),s[j-k:]>=cut-1e-12)
     if n=='joyeria':test('ET+quilates'+str(leaf),(s[j-k:]>=cut-1e-12)|(x[j:]>=1.25))
 assert w.sum()==N and w[y].sum()==P
 u=np.repeat(y,w)
 ids=np.flatnonzero(u).astype('uint32')
 dense=np.packbits(u)
 def decode():
  if ids.nbytes<dense.nbytes:
   v=np.zeros(N,bool);v[ids]=True;return v
  return np.unpackbits(dense,count=N).astype(bool)
 v=decode();assert np.array_equal(u,v)
 for _ in range(6):
  ix=np.flatnonzero(v);assert len(ix)==P and u[ix].all()
 hist.append([n,N,P,min(ids.nbytes,dense.nbytes),100*(1-P/N),N+6*P,100*(1-1/6-P/N)])
 if n in ['electricidad','agricultura','meteorologia']:
  h=np.r_[0,np.flatnonzero(u[1:]!=u[:-1])+1]
  assert np.array_equal(np.repeat(u[h],np.diff(np.r_[h,N])),u)
  pi.append([n,N,len(h),P,min(len(h),P),0])
pd.DataFrame(trial,columns='sector metodo N positivos consultas omisiones ahorro_pct'.split()).to_csv('pruebas.csv',index=False)
pd.DataFrame(hist,columns='sector N positivos bytes_indice ahorro_relectura consultas_6 ahorro_6_pct'.split()).to_csv('historico.csv',index=False)
pd.DataFrame(pi,columns='sector N cambios_incluido_inicial positivos minimo errores'.split()).to_csv('digital.csv',index=False)
