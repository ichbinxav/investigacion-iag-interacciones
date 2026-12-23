"""Public interface for threshold flags on fixed-size vectors. All training arrays use original units."""
from universal import Graph,np,pd,folds,datasets
def margin(err):
 ix=np.flatnonzero(err)
 return int(ix[-1]+1-len(ix)) if len(ix) else -1
class Adquisicion:
 def __init__(self,ajuste,calibracion,anclas=None):
  T=np.asarray(ajuste,float);C=np.asarray(calibracion,float)
  if T.ndim!=2 or C.ndim!=2 or T.shape[1]!=C.shape[1] or len(T)<3 or len(C)<1 or T.shape[1]<3:raise ValueError('Dimensiones incorrectas')
  if not (np.isfinite(T).all() and np.isfinite(C).all()):raise ValueError('Faltan datos')
  self.mu=T.mean(0);self.sd=T.std(0);self.sd[self.sd<1e-12]=1
  Z=(T-self.mu)/self.sd;C=(C-self.mu)/self.sd
  a=min(4,max(2,T.shape[1]//5)) if anclas is None else anclas
  if not 1<=a<T.shape[1]:raise ValueError('Cantidad de anclas fuera de rango')
  g=self.g=Graph(Z,C,a,False)
  self.pool=np.setdiff1d(np.arange(g.p),g.a)
  self.k=max(self.error(x) for x in C)
 def initial(self,anchor):
  g=self.g;h=anchor@g.B;h[g.a]=anchor
  seq=self.pool[np.argsort(abs(h[self.pool]-g.th[self.pool])/np.maximum(g.amp[self.pool],1e-12),kind='stable')]
  return h,seq
 def error(self,x):
  h,seq=self.initial(x[self.g.a])
  return margin(((h>=self.g.th)!=(x>=self.g.th))[seq])
 def evaluar(self,leer):
  g=self.g;cache={}
  def query(j):
   if j not in cache:
    z=float(leer(int(j)))
    if not np.isfinite(z):raise ValueError('Se requiere una lectura finita')
    cache[j]=(z-self.mu[j])/self.sd[j]
   return cache[j]
  h,seq=self.initial(np.array([query(j) for j in g.a]))
  lo=-g.amp.copy();hi=g.amp.copy();t=g.th-h;early=None;fallback=False
  while True:
   forced1=lo>=t;forced0=hi<t
   wrong=np.where(t>0,forced1,forced0)[seq]
   ok=np.where(t>0,forced0,forced1)[seq]
   if early is None and np.any(wrong&(np.cumsum(ok)>self.k)):early=len(cache)
   ids=np.flatnonzero(~(forced0|forced1))
   if not len(ids):pred=forced1;break
   j=ids[np.argmin(abs(t[ids]-.5*(lo[ids]+hi[ids]))/np.maximum(hi[ids]-lo[ids],1e-14))]
   v=query(int(j))-h[j]
   if v<lo[j]-1e-10 or v>hi[j]+1e-10:
    pred=np.array([query(i) for i in range(g.p)])>=g.th
    fallback=True;early=None;break
   lo=np.maximum(lo,v-g.d[j]);hi=np.minimum(hi,v+g.d[j]);lo[j]=hi[j]=v
  est=margin((pred!=(h>=g.th))[seq])
  if early is None and est>self.k:early=len(cache)
  return dict(decisiones=pred,indices=list(cache),k=self.k,k_estimado=est,alarma=bool(est>self.k),
              primera_alarma=early,contradiccion=fallback)
if __name__=='__main__':
 from sklearn.model_selection import KFold
 out=[]
 for name,X in datasets():
  for f,(train,test) in enumerate(KFold(5,shuffle=True,random_state=2026).split(X)):
   idx=np.random.default_rng(202600+f).permutation(train);nc=max(24,len(idx)//3)
   m=Adquisicion(X[idx[nc:]],X[idx[:nc]])
   for i in test:
    called=[]
    def read(j):
     assert j not in called
     called.append(j);return X[i,j]
    r=m.evaluar(read)
    x=(X[i]-m.mu)/m.sd;y=x>=m.g.th
    real=m.error(x);a=r['primera_alarma']
    out.append([name,f,i,len(called),sum(y&~r['decisiones']),sum(~y&r['decisiones']),m.k,real,r['k_estimado'],int(real>m.k),int(r['alarma']),int(r['alarma'] and real>m.k),int(a is not None and a<len(called) and real>m.k)])
  print(name,len(out),flush=True)
 f=pd.DataFrame(out,columns='dataset fold sample reads FN FP k real estimado viola alarma detectada temprana'.split())
 g=pd.read_csv('general.csv').query("method=='todos_4' or method=='todos_2'")
 assert len(g)==len(f) and (g[f.columns[:6]].reset_index(drop=True)==f.iloc[:,:6]).all().all()
 f.to_csv('maquina.csv',index=False)
 print(f.groupby(f.dataset.str.split('_').str[0])[['reads','FN','FP','viola','alarma','detectada','temprana']].sum())
