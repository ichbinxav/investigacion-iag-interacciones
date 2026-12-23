import os,sys
sys.path.insert(0,'previo')
from ejecutar import *
from banco import minimo,verify
def inspect(n,read,order,anchors,mode):
 cache={}
 def ask(i):
  if i not in cache:cache[i]=read(int(i))
  return cache[i]
 for j in anchors:ask(j)
 for start in range(n-15):
  if any(cache.get(i,False) for i in range(start,start+16)):continue
  for i in order(start,cache):
   if ask(i):break
 return cache
os.chdir('previo')
models=pd.read_csv('modelos.csv')
rows=[]
for name,f,Z,C,T,ids in tasks():
 if Z.shape[1]<16:continue
 v=models.query("base==@name and fold==@f").iloc[0]
 m=Modelo(Z,C,np.fromstring(v.anclas,sep=' ',dtype=int),v.clase)
 for i,x in zip(ids,T):
  y=(x>=m.th).astype(int);n=len(y)
  masks=[]
  for mode in range(3):
   memo={}
   def read(j):
    memo[j]=x[j];return int(memo[j]>=m.th[j])
   def order(start,c):
    a=np.arange(start+15,start-1,-1)
    if mode==0:return a
    if mode==1:return a[::-1]
    h=m.pred(np.array([memo[j] for j in m.a]))
    score=(h-m.th)/np.maximum(m.amp,1e-10)
    return a[np.argsort(-score[a],kind='stable')]
   obs=inspect(n,read,order,m.a if mode==2 else [],mode)
   assert set(memo)==set(obs)
   masks.append(obs)
  lost=[verify(y,o,1) for o in masks]
  rows.append([name,f,i,n,y.sum(),len(minimo(y,1)),*map(len,masks),*lost])
 print(name,f,flush=True)
df=pd.DataFrame(rows,columns='base fold sample n pos certificado reciente antiguo guiado ocultos_R ocultos_A ocultos_G'.split())
df.to_csv('../integrado.csv',index=False)
print(df.groupby(df.base.str.split('_').str[0]).sum(numeric_only=True).to_string())
