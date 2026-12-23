from apply6 import *
write('joint',1)
m=Chosen();v=Model(70,'v4c')
for k in m.idx:
 if k!=K:assert m.idx[k][0][1]==v.idx[k][0][1]
for name in ['new','test','extra','ext']:
 x=np.load('v4c'+name+'.npy');ids=np.load(name+'.npy');y=m.mapping[ids[:,-1] if name=='ext' else ids[:,1:].ravel()]
 den=np.full(len(y),-np.inf);truth=np.zeros_like(den);mx=den.copy();pred=truth.copy()
 for i,w in m.stream(K):
  for j in range(0,len(y),512):
   sl=slice(j,j+512);a=x[sl]@w.T;z=y[sl];ix=np.where((z>=i)&(z<i+len(w)))[0]
   truth[j+ix]=a[ix,z[ix]-i];den[sl]=np.logaddexp(den[sl],logsumexp(a,1));hi=a.max(1);pred[sl]=np.where(hi>mx[sl],i+a.argmax(1),pred[sl]);mx[sl]=np.maximum(mx[sl],hi)
 d=den-truth;print(name,np.exp(d.mean()),(pred==y).mean(),flush=True)
 np.save('result'+name,d.reshape(len(ids),-1).mean(1))
