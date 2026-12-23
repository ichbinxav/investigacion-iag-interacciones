from experiment import *
dll=C.CDLL('./tc19.so')
dll.tc.argtypes=[C.c_void_p]*2+[C.c_int]*2+[C.c_void_p]*3
sign=np.random.default_rng(19).choice([-1,1],128).astype('f')
def tc(w,b):
 y=np.empty_like(w);assert w.flags.c_contiguous and w.dtype==np.float32
 lut=((np.arange(2<<b,dtype='f')+.5)-(1<<b))/(3.15 if b==3 else 5.7)
 out=np.empty((w.size//128,16*b+2),'u1')
 dll.tc(w.ctypes.data,y.ctypes.data,w.size,b,sign.ctypes.data,lut.ctypes.data,out.ctypes.data)
 return y,out
def unpack(o,b):
 from scipy.linalg import hadamard
 codes=np.unpackbits(o[:,2:][:,::-1],axis=1,bitorder='little').reshape(len(o),128,b)[:,::-1]@(2**np.arange(b))
 s=codes%2;p=np.pad(s,((0,0),(1,0)))[:,:128]
 j=codes//2*4+np.array([[0,3],[2,1]])[p,s]
 a=(j+.5-(1<<b))/(3.15 if b==3 else 5.7)
 return (a@hadamard(128))*o[:,:2].copy().view('f2')/128*sign
if __name__=='__main__':
 w=raw('model.layers.0.mlp.up_proj.weight',0,0,2048)
 for b in [3,4]:
  t=time.time();y,o=tc(w,b)
  print(b,time.time()-t,np.mean((y-w)**2)/np.mean(w*w),np.max(abs(unpack(o[:256],b)-y.reshape(-1,128)[:256])))
