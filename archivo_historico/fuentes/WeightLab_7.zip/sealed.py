from inference import *
class Sealed(Candidate):
 def predict(self,ids,last=True):
  z=super().predict(ids,last).astype(float)
  z*=np.fromfile('scale.fix','<f4')[0]
  return z-logsumexp(z,1,keepdims=True)
if __name__=='__main__':
 m=Sealed();ids=np.load('blind.npy')[:1]
 r=m.predict(ids[:,:-1],False)
 d=-r[np.arange(128),ids[0,1:]]
 target=np.load('locked_blind.npz')['loss'][1,:128]
 print(abs(np.exp(r).sum(1)-1).max(),np.max(np.abs(d-target)))
 assert np.allclose(d,target,atol=.0002)
