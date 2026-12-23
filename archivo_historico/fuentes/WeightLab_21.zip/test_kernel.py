import ctypes as C,time,numpy as np,json
from scipy.linalg import hadamard
def codec(lib,w,b):
 dll=C.CDLL(lib);fn=dll.tc;fn.argtypes=[C.c_void_p]*2+[C.c_int]*2+[C.c_void_p]*3;fn.restype=None
 sign=np.random.default_rng(19).choice([-1,1],128).astype('f')
 lut=((np.arange(2<<b,dtype='f')+.5)-(1<<b))/(3.15 if b==3 else 5.7)
 out=np.empty((w.size//128,16*b+2),'u1');y=np.empty_like(w)
 t=time.perf_counter();fn(w.ctypes.data,y.ctypes.data,w.size,b,sign.ctypes.data,lut.ctypes.data,out.ctypes.data);elapsed=time.perf_counter()-t
 codes=np.unpackbits(out[:,2:][:,::-1],axis=1,bitorder='little').reshape(len(out),128,b)[:,::-1]@(2**np.arange(b))
 s=codes%2;p=np.pad(s,((0,0),(1,0)))[:,:128]
 j=codes//2*4+np.array([[0,3],[2,1]])[p,s]
 a=(j+.5-(1<<b))/(3.15 if b==3 else 5.7)
 decoded=(a@hadamard(128))*out[:,:2].copy().view('f2')/128*sign
 diff=float(np.max(abs(decoded-y.reshape(-1,128))))
 assert diff<1e-5,diff
 return {'mse':float(np.sum((y-w)**2)/np.sum(w*w)),'bytes':out.nbytes,'decode_max_abs':diff,'encode_seconds':elapsed}
if __name__=='__main__':
 import sys
 rng=np.random.default_rng(221);w=rng.normal(size=(8192,128)).astype('f')
 out={}
 for b in (3,4):
  old=codec(sys.argv[1],w,b);new=codec(sys.argv[2],w,b)
  assert new['bytes']==old['bytes'] and new['mse']<old['mse']
  out[str(b)]={'old':old,'new':new,'relative_mse_reduction_pct':100*(1-new['mse']/old['mse'])}
 print(json.dumps(out,indent=2))
