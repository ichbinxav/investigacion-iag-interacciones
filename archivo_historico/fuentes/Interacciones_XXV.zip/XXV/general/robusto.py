from universal import *
def robust(g,read,eps):
 a=g.a;v=np.array([read(int(j)) for j in a])
 h=v@g.B;h[a]=v
 delta=eps*abs(g.B).sum(0);delta[a]=eps
 lo=-g.amp.copy();hi=g.amp.copy();lo[a]=0;hi[a]=0
 obs=np.zeros(g.p,bool);obs[a]=True
 values=np.zeros(g.p);values[a]=v
 broken=False
 while True:
  lower=h+lo-delta;upper=h+hi+delta
  lower[obs]=np.maximum(lower[obs],values[obs]-eps)
  upper[obs]=np.minimum(upper[obs],values[obs]+eps)
  if np.any(lower>upper+1e-10):
   broken=True
   values=np.array([read(i) for i in range(g.p)])
   lower=values-eps;upper=values+eps;break
  ids=np.flatnonzero((lower<g.th)&(upper>=g.th)&~obs)
  if not len(ids):break
  j=ids[np.argmin(abs(g.th[ids]-.5*(lower[ids]+upper[ids]))/np.maximum(upper[ids]-lower[ids],1e-14))]
  values[j]=read(int(j));obs[j]=True
  r=values[j]-h[j];rad=eps+delta[j]
  lo=np.maximum(lo,r-rad-g.d[j]);hi=np.minimum(hi,r+rad+g.d[j])
 return lower>=g.th,(lower<g.th)&(upper>=g.th),broken
def run():
 rows=[]
 for name,X in datasets():
  if not name.startswith('corn'):continue
  for f,Z,C,T,ids,mu,sd in folds(X):
   g=Graph(Z,C,4,False)
   for i,x in zip(ids,T):
    noise=np.random.default_rng(88000+int(i)).standard_normal(len(x))
    true=x>=g.th
    R=x-x[g.a]@g.B;R[g.a]=0
    valid=bool(np.all(abs(R)<=g.amp+1e-10) and np.all(abs(R[:,None]-R)<=g.d+1e-10))
    for lev in [0,.001,.005,.02]:
     u=x+lev*noise
     for policy in ['nominal','intervalo','todo']:
      seen={}
      def read(j):
       if j not in seen:seen[j]=u[j]
       return seen[j]
      pending=np.zeros(len(x),bool);abort=False
      if policy=='nominal':pred,abort=g.inspect(read)
      if policy=='intervalo':pred,pending,abort=robust(g,read,4.5*lev)
      if policy=='todo':pred=np.array([read(j) for j in range(len(x))])>=g.th
      fn=sum(true&~pred&~pending);fp=sum(~true&pred&~pending)
      if valid and policy=='intervalo' and max(abs(noise))<=4.5:assert not (fn+fp)
      rows.append([name,f,i,lev,policy,len(seen),sum(pending),fn,fp,int(abort),int(valid),int(max(abs(noise))>4.5)])
  print(name,len(rows),flush=True)
 f=pd.DataFrame(rows,columns='base fold sample sigma modo lecturas pendientes FN FP completo compatible exceso_ruido'.split())
 f.to_csv('ruido.csv',index=False)
 g=f.groupby(['sigma','modo'])['lecturas pendientes FN FP completo compatible exceso_ruido'.split()].sum().reset_index()
 g.to_csv('ruido_resumen.csv',index=False);print(g.to_string(index=False))
if __name__=='__main__':run()
