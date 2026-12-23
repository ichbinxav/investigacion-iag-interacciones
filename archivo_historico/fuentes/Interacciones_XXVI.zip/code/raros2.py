from cascada import *
out=[]
for name,f,Z,C,T,ids in tasks():
 import time
 for _ in range(250):
  if len(pd.read_csv('modelos.csv').query("base==@name and fold==@f")):break
  time.sleep(1)
 v=pd.read_csv('modelos.csv').query("base==@name and fold==@f").iloc[0]
 m=Cascada(Z,C,np.fromstring(v.anclas,sep=' ',dtype=int),v.clase,2)
 for i,x in zip(ids,T):
  for level in [.9,.99]:
   m.th=np.quantile(Z,level,axis=0)
   y=x>=m.th
   w,n,_,_=m.inspect(x.__getitem__)
   out.append([name,f,i,level,len(x),n,sum(y),sum(y&~w),sum(w&~y)])
 print(name,f,flush=True)
d=pd.DataFrame(out,columns='base fold sample quantile_level n lecturas positivos FN FP'.split())
d.to_csv('raros2.csv',index=False)
print(d.groupby([d.base.str.split('_').str[0],'quantile_level'])[['n','lecturas','positivos','FN','FP']].sum())
