from apply6 import *
a=np.load('ext.npy')
for m in [Model(70,'c124'),Chosen('negative')]:
 x=np.vstack([m.hidden(b).reshape(len(b),32,512)[:,-1].copy() for b in np.array_split(a,8)])
 y=m.mapping[a[:,-1]];den=np.full(len(y),-np.inf);truth=np.zeros(len(y));mx=den.copy();pred=truth.copy()
 for i,w in m.stream(K):
  z=x@w.T;ix=np.where((y>=i)&(y<i+len(w)))[0]
  truth[ix]=z[ix,y[ix]-i];den=np.logaddexp(den,logsumexp(z,1))
  hi=z.max(1);pred=np.where(hi>mx,i+z.argmax(1),pred);mx=np.maximum(mx,hi)
 print(m.mode,np.exp((den-truth).mean()),np.sum(pred==y),flush=True)
