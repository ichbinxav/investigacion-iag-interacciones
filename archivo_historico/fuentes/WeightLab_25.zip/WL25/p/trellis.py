import ctypes as C, pathlib, numpy as np
from scipy.special import ndtri
from scipy.linalg import hadamard
ROOT=pathlib.Path(__file__).resolve().parent.parent
lib=C.CDLL(str(ROOT/'libwl22.so'));P=C.c_void_p;I=C.c_int
lib.encode22.argtypes=[P,P,I,I,P,P,P,I,I];lib.scalar22.argtypes=[P,P,I,I,P,I]
SIGN=np.random.default_rng(19).choice([-1,1],128).astype('f');H=hadamard(128).astype('f');COSET=np.array([[0,2],[3,1],[2,0],[1,3]])
def table(b):return (ndtri((np.arange(2<<b)+.5)/(2<<b))*1.35).astype('f')
def encode(x,b,trellis=True,refine=3):
 x=np.ascontiguousarray(x,dtype='f');assert x.size%128==0 and b in (2,3,4) and np.isfinite(x).all();y=np.empty_like(x);o=np.empty((x.size//128,16*b+2),'u1')
 if trellis:
  lut=table(b);lib.encode22(x.ctypes.data,y.ctypes.data,x.size,b,SIGN.ctypes.data,lut.ctypes.data,o.ctypes.data,refine,1)
 else:lib.scalar22(x.ctypes.data,y.ctypes.data,x.size,b,o.ctypes.data,refine)
 return y,o
def decode(o,b,trellis=True):
 o=np.ascontiguousarray(o);s=o[:,:2].copy().view('<f2').astype('f');c=np.unpackbits(o[:,2:],axis=1,bitorder='little').reshape(-1,128,b)@(2**np.arange(b));
 if not trellis:return (c-(2**b-1)/2)*s
 v=c&1;p=np.pad(v,((0,0),(2,0)));j=(c//2)*4+COSET[p[:,:128]*2+p[:,1:129],v];return ((table(b)[j]*s)@H)*SIGN/128
