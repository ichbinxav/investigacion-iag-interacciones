from apply6 import *
m=Chosen();x=Model(70,'c124');P,S,Q=factors('head')
for k in x.idx:
 if k==K:continue
 for (_,sh,o,n),(_,sh2,o2,n2) in zip(x.idx[k],m.idx[k]):
  x.file.seek(o);m.file.seek(o2);assert sh==sh2 and n==n2 and x.file.read(n)==m.file.read(n2)
assert np.array_equal(x.mapping,m.mapping)
ids=np.load('hold.npy')
H=[]
for batch in np.array_split(ids,9):
 H.append(m.hidden(batch));print('body',len(H),flush=True)
X=np.vstack(H);y=m.mapping[ids[:,1:].ravel()]
den=np.full((3,len(X)),-np.inf);truth=np.zeros_like(den);mx=den.copy();pred=truth.copy()
for j,((i,w),(i2,u,a,b,sh)) in enumerate(zip(m.stream(K),blocks(x))):
 assert i==i2
 W=restored(u,a,b,sh);A=W+(Q[i:i+len(w)]*S[j].astype('f'))@P.astype('f').T
 for off in range(0,len(X),512):
  sl=slice(off,off+512);h=X[sl];z=y[sl];ix=np.where((z>=i)&(z<i+len(w)))[0]
  r=h@W.T
  for l,out in enumerate([h@w.T,r+(h@P.astype('f'))@(Q[i:i+len(w)]*S[j].astype('f')).T,r]):
   truth[l,off+ix]=out[ix,z[ix]-i];den[l,sl]=np.logaddexp(den[l,sl],logsumexp(out,1));hi=out.max(1);pred[l,sl]=np.where(hi>mx[l,sl],i+out.argmax(1),pred[l,sl]);mx[l,sl]=np.maximum(mx[l,sl],hi)
 if j%10==0:print('output',j,flush=True)
np.save('holdmetrics',np.stack([den-truth,pred==y]))
print(np.exp((den-truth).mean(1)),(pred==y).mean(1))
