from dictionary import *
from rates16 import rate
def rms(x):return x/np.sqrt((x*x).mean(-1,keepdims=True)+1e-6)
def h(x):return x.astype('f2').astype('f')
def predict():
 wait('hold27.npy')
 X=rms(np.load('hold27.npy'));E=np.hstack([rms(np.load(f'hold{i}.npy')) for i in range(4)])
 Z=np.hstack([E,X]);A=h(Z/np.float32(np.sqrt(Z.shape[1])))
 z=np.load('gated.npz')
 K=A@z['keys'].astype('f').T
 G=K-K[:216].mean(0)-K.mean(1)[:,None]+K[:216].mean()
 v=X*np.load('gate.npy').astype('f')+z['center'].astype('f')+G@z['dual'].astype('f')
 return v*np.load('norm.npy')
def score(F):
 ix=np.load('cols.npy').astype(int);den=np.full((2,R),-np.inf)
 hit=np.full((2,R,128),-np.inf,dtype='f');mx=den.copy();pred=mx.copy()
 for j in range(19):
  wait('H'+str(j))
  a=np.memmap('H'+str(j),'<u2','r').reshape(-1,D)
  for i in range(0,len(a),2048):
   start=j*8192+i;w=bf(a[i:i+2048]);b=quant(w,3)
   Z=F@b.T
   V=np.stack([Z,Z+F[:,ix]@(w[:,ix]-b[:,ix]).T])
   mask=(Q>=start)&(Q<start+len(w))
   r,c=np.where(mask);hit[:,r,c]=V[:,r,Q[r,c]-start]
   den=np.logaddexp(den,logsumexp(V,2))
   pred=np.where(V.max(2)>mx,V.argmax(2)+start,pred);mx=np.maximum(mx,V.max(2))
  print(j,flush=True)
 assert np.isfinite(hit).all()
 np.savez('head17.npz',probs=np.exp(hit-den[:,:,None]),mx=np.exp(mx-den),pred=pred)
if __name__=='__main__':score(predict())
