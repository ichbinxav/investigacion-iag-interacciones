from body19 import *
from scipy.special import softmax
wait('state19_27.npz')
z=np.load('state19_27.npz')
winner=4+z['cost'].argmin()
X=norm(z['x'],raw('model.norm.weight',27),1e-6)
def chunks():
 for j in range(19):
  a=np.memmap('H'+str(j),'<u2','r').reshape(-1,D)
  for i in range(0,len(a),2048):
   w=bf(a[i:i+2048]);yield j*8192+i,w,tc(w,4)[0]
# end-output distillation of channel gains using KL gradient on calibration
Z=np.empty((2,M,152064),'f')
for start,w,h in chunks():
 Z[0,:,start:start+len(w)]=mm(X[0,:M],w)
 Z[1,:,start:start+len(w)]=mm(X[3,:M],h)
Z=softmax(Z,axis=2)
diff=Z[1]-Z[0];del Z
grad=np.zeros((M,D),'f')
for start,w,h in chunks():
 grad+=diff[:,start:start+len(w)]@h
u=grad*X[3,:M]
g=half(1-.15*np.clip(u.mean(0)/(rms(u)+1e-10)*4,-1,1))
np.save('distill19.npy',g.astype('f2'))
x=X[[0,1,2,3,winner,3,6,7],M:].copy();x[5]*=g
P=x.shape[1];tgt=targets[M:]
factor=np.array([.4,.55,.7,.85,1.,1.15,1.3],dtype='f')
den=np.full((8,len(factor),P),-np.inf)
true=np.full((8,P),np.nan)
mx=np.full((8,P),-np.inf);pred=mx.copy()
for start,w,h in chunks():
 z=np.concatenate([mm(x[0],w)[None],mm(x[1:].reshape(-1,D),h).reshape(7,P,-1)])
 if start>=139264:z[6]=mm(x[6],tc(w,3)[0])
 mask=(tgt>=start)&(tgt<start+len(w))
 true[:,mask]=z[:,mask,tgt[mask]-start]
 m=z.max(2);pred=np.where(m>mx,z.argmax(2)+start,pred);mx=np.maximum(mx,m)
 for b,f in enumerate(factor):den[:,b]=np.logaddexp(den[:,b],logsumexp(z*f,2))
 if start%8192==0:print(start,flush=True)
loss=den-true[:,None,:]*factor[None,:,None]
assert np.isfinite(loss).all()
np.savez('scores19.npz',loss=loss,pred=pred,factor=factor,seq=seq,winner=winner)
