from frozen import *
m=Frozen()
params=np.fromfile('groups.fix','<f2').astype('f').reshape(-1,2).repeat(128,0)
def run(name,ids):
 H=np.vstack([m.hidden(b) for b in np.array_split(ids,6)])
 y=m.mapping[ids[:,1:].ravel()]
 den=np.full(len(y),-np.inf);truth=np.zeros_like(den);mx=den.copy();pred=truth.copy()
 for i,w in m.stream(K):
  a,b=params[i:i+len(w)].T
  for j in range(0,len(y),1024):
   sl=slice(j,j+1024);z=(H[sl]@w.T)*(1+a)+b;v=y[sl];ix=np.where((v>=i)&(v<i+len(w)))[0]
   truth[j+ix]=z[ix,v[ix]-i];den[sl]=np.logaddexp(den[sl],logsumexp(z,1))
   hi=z.max(1);pred[sl]=np.where(hi>mx[sl],i+z.argmax(1),pred[sl]);mx[sl]=np.maximum(mx[sl],hi)
 np.save(name+'group',np.stack([den-truth,pred==y]));print(name,np.exp((den-truth).mean()),np.mean(pred==y),flush=True)
run('hold',np.load('hold.npy'))
