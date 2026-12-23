from code19 import *
from scipy.special import ndtri
from scipy.linalg import hadamard
lib20=C.CDLL('./tc20.so');lib20.tc.argtypes=dll.tc.argtypes+[C.c_int]
def table(b,s):
 x=(np.arange(2<<b)+.5)/(2<<b)
 return (ndtri(x)*s if s>0 else (x-.5)*(-s)).astype('f')
def enc(w,b,s,mode=1):
 assert w.flags.c_contiguous and w.dtype==np.float32
 lut=table(b,s);y=np.empty_like(w);o=np.empty((w.size//128,16*b+2),'u1')
 lib20.tc(w.ctypes.data,y.ctypes.data,w.size,b,sign.ctypes.data,lut.ctypes.data,o.ctypes.data,mode)
 return y,o
def decode(o,b,s):
 c=np.unpackbits(o[:,2:][:,::-1],axis=1,bitorder='little').reshape(len(o),128,b)[:,::-1]@(2**np.arange(b))
 v=c%2;p=np.pad(v,((0,0),(2,0)))
 j=c//2*4+np.array([[0,2],[3,1],[2,0],[1,3]])[2*p[:,:128]+p[:,1:129],v]
 return (table(b,s)[j]@hadamard(128))*o[:,:2].copy().view('f2')/128*sign
if __name__=='__main__':
 w=np.concatenate([raw('model.layers.%d.mlp.up_proj.weight'%l,l,0,128) for l in [0,7,15,27]])
 for b in [3,4]:
  print('old',b,np.mean((tc(w,b)[0]-w)**2)/np.mean(w*w))
  for s in [-5,-5.75,-6.5,1.05,1.2,1.35,1.5,1.65,1.8]:
   y,o=enc(w,b,s);assert np.max(abs(decode(o[:64],b,s)-y.reshape(-1,128)[:64]))<1e-5
   print(b,s,np.mean((y-w)**2)/np.mean(w*w))
