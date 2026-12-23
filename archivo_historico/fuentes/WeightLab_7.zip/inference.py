"""Experimental, batch CPU inference. Log probabilities in original token order."""
from frozen import Frozen,K,np,logsumexp
class Candidate(Frozen):
 def __init__(self):
  super().__init__()
  self.groups=np.fromfile('groups.fix','<f2').astype('f').reshape(-1,2).repeat(128,0)
  self.token=np.zeros((50304,2),'f')
  self.token[:48000]=np.fromfile('tokens.fix','i1').reshape(-1,2)/np.array([384.,64.])
 def predict(self,ids,last=True):
  ids=np.asarray(ids,dtype=int)
  h=self.hidden(np.pad(ids,((0,0),(0,1))))
  if last:h=h.reshape(len(ids),-1,512)[:,-1].copy()
  z=np.hstack([h@w.T for i,w in self.stream(K)])
  z=z*(1+self.groups[:,0])+self.groups[:,1]
  z-=logsumexp(z,1,keepdims=True)
  z=z+((z+9)*self.token[:,0]+self.token[:,1])
  return (z-logsumexp(z,1,keepdims=True))[:,self.mapping]
if __name__=='__main__':
 m=Candidate();a=np.load('fresh.npy')[:1]
 r=m.predict(a[:,:-1],False);d=-r[np.arange(128),a[0,1:]]
 print('normalization',abs(np.exp(r).sum(1)-1).max(),'max delta',np.max(abs(d-np.load('freshfinal.npy')[0,0,:128])))
 np.testing.assert_allclose(d,np.load('freshfinal.npy')[0,0,:128],atol=2e-4)
