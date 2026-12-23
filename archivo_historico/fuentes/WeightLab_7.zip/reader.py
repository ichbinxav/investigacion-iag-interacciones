"""One next-token distribution per input sequence. Pass a rectangular integer array."""
from adaptive import *
class Reader(Sealed):
 def next_token(self,ids,adaptive=True):
  if not adaptive:return super().predict(ids,True)
  ids=np.asarray(ids,dtype=int)
  h=self.hidden(np.pad(ids,((0,0),(0,1)))).reshape(len(ids),-1,512)[:,-1].copy()
  z=base(self,h,np.vstack([w for i,w in self.stream(K)]))
  t=features(z)@np.fromfile('adaptive.fix','<f4')
  z=z.astype(float)*t[:,None]
  return (z-logsumexp(z,1,keepdims=True))[:,self.mapping]
if __name__=='__main__':
 a=Reader();ids=np.load('audit.npy')[:2,:32]
 for mode in [True,False]:
  p=a.next_token(ids,mode)
  print(mode,p.shape,np.exp(p).sum(1));assert np.allclose(np.exp(p).sum(1),1)
