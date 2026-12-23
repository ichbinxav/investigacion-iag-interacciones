"""Re-batching the SAME minutes. Shared cap on arbitrary exceptions is a counterfactual."""
from excepciones import *
def process(x,y,N,b,method,seed):
 v=np.arange(len(y)) if seed<0 else np.random.default_rng(seed).permutation(len(y))
 v=v[:len(v)//N*N].reshape(-1,N)
 ids=np.take_along_axis(v,np.argsort(x[v],axis=1,kind='stable'),axis=1)
 a=y[ids][:,::-1]
 zz=(1-a).cumsum(axis=1)
 pen=np.where(a,zz,0)
 k=int(pen[:19].max())
 for t,u in [('calibrado',k),('margen',k+1),('fijo1',1)]:
  pred=(pen[19:]<=u)&(a[19:]==1)
  lost=(a[19:]==1)&~pred
  q=np.minimum(N,pred.sum(1)+u+1)
  yield [method,seed,N,t,u,a[19:].size,int(a[19:].sum()),int(q.sum()),int(lost.sum()),int(lost.any(1).sum()),int(pen[19:].max())]
def shared():
 d=np.load('lotes.npz')
 x=np.load('electricidad.npz')['x'];out=[]
 for name in ['potencia','manchas','suciedad','secom']:
  t=d[name+'_y']
  k=max(counts(row,0)[2] for row in t[:19])
  t=t[19:];n=t.shape[1];m=t.size
  ids=d[name+'_id'][19:]
  base=[measure(n,row.__getitem__,k,0) for row in t]
  q=sum(v[0] for v in base);p=sum(v[1] for v in base)
  mask=np.arange(n)[None,:]<n-np.array([v[0] for v in base])[:,None]
  # tail labels revealed only for the in-order simulated inspection or ex post validation
  tail=t[mask]
  if name=='potencia':ranking=np.argsort(-x[ids[mask]],kind='stable')
  else:ranking=np.argsort(-np.broadcast_to(np.arange(n),t.shape)[mask],kind='stable')
  for e in [1,2]:
   if len(tail):
    ix=np.flatnonzero(tail[ranking])
    read=int(ix[e-1])+1 if len(ix)>=e else len(tail)
   else:read=0
   w=int(tail.sum())
   opt=m if w<e else (q+w if w==e else -1)
   out.append([name,k,e,m,q,w,q+read,opt,max(0,w-e)])
 pd.DataFrame(out,columns='fuente k e n inicial fuera consultas minimo omitidos'.split()).to_csv('riesgo_compartido.csv',index=False)
if __name__=='__main__':
 a=np.load('electricidad.npz');x=a['x'];y=a['y'].astype('i1')
 rows=[]
 for seed in [-1,24]+list(range(25,45)):
  rows.extend(process(x,y,4096,None,'tiempo' if seed<0 else 'permutado',seed))
 f=pd.DataFrame(rows,columns='orden semilla n regla k total p consultas omitidos lotes_fallo desplazamiento'.split())
 f.to_csv('cambio_orden.csv',index=False)
 print(f.head(6).to_string(index=False))
 print(f[f.orden=='permutado'].groupby('regla').omitidos.agg(['min','max','sum']))
 shared()
