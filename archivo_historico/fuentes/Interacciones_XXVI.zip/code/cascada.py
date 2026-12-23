from ejecutar import *
class Cascada:
 def __init__(self,Z,C,a,kind,start=4):
  n=Z.shape[1];b=np.linspace(0,n-1,min(start,max(2,n//5)),dtype=int)
  self.g=Modelo(Z,C,b,'graph');self.th=self.g.th
  self.h=Modelo(Z,C,a,kind)
 def inspect(self,read):
  cache={};active=[];g=self.g;second=False
  def get(i):
   if i not in cache:cache[i]=read(int(i))
   return cache[i]
  def add(m):
   h=m.pred(np.array([get(i) for i in m.a]))
   active.append((m,h,h-m.amp,h+m.amp,set()))
  add(g)
  while True:
   for m,h,L,U,seen in active:
    for j in cache.keys()-seen:
     np.maximum(L,h+cache[j]-h[j]-m.d[j],out=L)
     np.minimum(U,h+cache[j]-h[j]+m.d[j],out=U);seen.add(j)
   l=np.maximum.reduce([s[2] for s in active]);u=np.minimum.reduce([s[3] for s in active])
   if (l>u+1e-9).any():return np.array([get(i) for i in range(g.p)])>=self.th,len(cache),second,True
   l[list(cache)]=u[list(cache)]=list(cache.values())
   ix=np.flatnonzero((l<self.th)&(u>=self.th))
   if not len(ix):return l>=self.th,len(cache),second,False
   if not second and len(ix)>max(1,len(set(self.h.a)-cache.keys())):
    second=True;add(self.h);continue
   j=ix[np.argmin(abs((l[ix]+u[ix])/2-self.th[ix])/(u[ix]-l[ix]))];get(j)
def run():
 rows=[]
 for name,f,Z,C,T,ids in tasks():
  import time
  for attempt in range(120):
   if len(pd.read_csv("modelos.csv").query("base==@name and fold==@f")):break
   time.sleep(1)
  models=pd.read_csv('modelos.csv')
  v=models.query("base==@name and fold==@f").iloc[0]
  a=np.fromstring(v.anclas,sep=' ',dtype=int)
  for start in ([2,4] if Z.shape[1]>=20 else [2]):
   m=Cascada(Z,C,a,v.clase,start)
   for i,x in zip(ids,T):
    w,c,s,b=m.inspect(x.__getitem__);y=x>=m.th
    rows.append([name,f,i,start,len(x),c,sum(y&~w),sum(w&~y),int(s),int(b)])
  pd.DataFrame(rows,columns="base fold sample inicio n lecturas FN FP ampliado completo".split()).to_csv("cascada.csv",index=False)
  print(name,f,flush=True)
 f=pd.DataFrame(rows,columns='base fold sample inicio n lecturas FN FP ampliado completo'.split())
 f.to_csv('cascada.csv',index=False)
 print(f.groupby([f.base.str.split('_').str[0],'inicio'])[['n','lecturas','FN','FP','ampliado','completo']].sum())
if __name__=='__main__':run()
