from ejecutar import *
rows=[]
for name,f,Z,C,T,ids in tasks():
 if not name.startswith("corn"):break
 v=pd.read_csv('modelos.csv').query("base==@name and fold==@f").iloc[0]
 m=Modelo(Z,C,np.fromstring(v.anclas,sep=' ',dtype=int),v.clase)
 for i,x in zip(ids,T):
  y=x>=m.th;noise=np.random.default_rng(88000+int(i)).standard_normal(len(x))
  for sd in [0,.001,.005,.02]:
   z=x+sd*noise
   for mode in ['directo','prudente']:
    w,indices,status,p=m.inspect(z.__getitem__,eps=4.5*sd if mode=='prudente' else 0)
    rows.append([name,i,mode,sd,len(indices),sum(p),sum((w!=y)&~p),sum((z>=m.th)!=y)])
  w,indices,status,p=m.inspect(x.__getitem__)
  free=np.setdiff1d(np.arange(len(x)),indices)
  if len(free) and (w==y).all():
   j=free[-1];z=x.copy();z[j]=m.th[j]+(-.01 if y[j] else .01)
   w2,ix2,_,_=m.inspect(z.__getitem__);assert ix2==indices and w2[j]!=(z[j]>=m.th[j])
   rows.append([name,i,'aislada',0,len(indices),0,1,0])
f=pd.DataFrame(rows,columns='base id metodo sigma lecturas pendientes errores errores_completa'.split())
f.to_csv('estres.csv',index=False)
print(f.groupby(['metodo','sigma'])[['lecturas','pendientes','errores','errores_completa']].sum())
