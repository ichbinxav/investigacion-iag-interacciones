from experiment import *
X=norm(np.load('ck27.npy'),1,1e-6)
x=X.copy()
for j in range(2,8):
 v=X[j];A=half(v[:M]/np.sqrt(np.float32(D)))
 K=(v/np.sqrt(np.float32(D)))@A.T
 K-=K[:M].mean(0)
 K-=K.mean(1,keepdims=True)
 B=X[0,:M];U=v[:M]
 g=half(np.clip(((U-U.mean(0))*(B-B.mean(0))).sum(0)/(((U-U.mean(0))**2).sum(0)+10),0,1))
 bias=half((B-U*g).mean(0))
 dual=half(np.linalg.solve(K[:M]+np.eye(M,dtype='f')*.5,B-U*g-bias))
 x[j]=v*g+bias+K@dual
 np.savez('fix%d.npz'%j,keys=A.astype('f2'),g=g.astype('f2'),bias=bias.astype('f2'),dual=dual.astype('f2'))
x=x[:,M:]*raw('model.norm.weight',27)
P=x.shape[1];tgt=targets[M:]
factor=np.array([.25,.4,.55,.7,.85,1.,1.15,1.3],dtype='f')
den=np.full((8,len(factor),P),-np.inf)
true=np.full((8,P),np.nan)
mx=np.full((8,P),-np.inf);pred=mx.copy()
for j in range(19):
 wait('H'+str(j))
 a=np.memmap('H'+str(j),'<u2','r').reshape(-1,D)
 for i in range(0,len(a),2048):
  start=j*8192+i;w=bf(a[i:i+2048])
  z=np.concatenate([mm(x[0],w)[None],mm(x[1],quant(w,4))[None],mm(x[2:].reshape(-1,D),quant(w,3)).reshape(6,P,-1)])
  mask=(tgt>=start)&(tgt<start+len(w))
  true[:,mask]=z[:,mask,tgt[mask]-start]
  m=z.max(2);pred=np.where(m>mx,z.argmax(2)+start,pred);mx=np.maximum(mx,m)
  for b,f in enumerate(factor):den[:,b]=np.logaddexp(den[:,b],logsumexp(z*f,2))
 print(j,flush=True)
loss=den-true[:,None,:]*factor[None,:,None]
assert np.isfinite(loss).all()
np.savez('rescued.npz',loss=loss,pred=pred,factor=factor,seq=seq)
