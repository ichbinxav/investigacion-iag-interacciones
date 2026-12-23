from model import *
for tag in ('safe','v4c','c124'):
 m=Model(70,tag);arr=[]
 for ids in np.array_split(np.load('hold.npy'),9):
  x=m.hidden(ids);y=ids[:,1:].ravel()
  if hasattr(m,'mapping'):y=m.mapping[y]
  den=np.full(len(y),-np.inf);truth=np.zeros_like(den);mx=den.copy();pred=truth.copy()
  for i,w in m.stream('embed_out.weight'):
   z=x@w.T;ix=np.where((y>=i)&(y<i+len(w)))[0];truth[ix]=z[ix,y[ix]-i]
   den=np.logaddexp(den,logsumexp(z,1));hi=z.max(1);pred=np.where(hi>mx,i+z.argmax(1),pred);mx=np.maximum(mx,hi)
  arr.append(np.stack([den-truth,pred==y],1))
 np.save(('improved/' if tag=='c124' else '')+tag+'_hold.npy',np.vstack(arr))
