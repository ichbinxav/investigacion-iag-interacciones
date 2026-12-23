import os,sys,struct,json,ctypes as ct, pathlib, time,hashlib
import numpy as np
try: import zipnn_core
except ImportError: zipnn_core=None
import zstandard as zstd
# unused in decoding
ROOT=pathlib.Path(__file__).parent
lib=ct.CDLL(str(ROOT/'rans.so'))
P=ct.c_void_p; S=ct.c_size_t
lib.enc.argtypes=[P,P,S,P,P,P];lib.enc.restype=S
lib.dec.argtypes=[P,S,P,S,P,P,P,P];lib.dec.restype=ct.c_int
def p(x):return x.ctypes.data
Z=zstd.ZstdCompressor(level=3); D=zstd.ZstdDecompressor()
def z(x):return Z.compress(x)
def frame(b):return struct.pack('<I',len(b))+b
def unframe(b):n=struct.unpack_from('<I',b)[0];return b[4:4+n],b[4+n:]
def hist(e,c,k):return np.bincount(c.astype(np.int32)*256+e,minlength=k*256).reshape(k,256)
def freq(h):
  f=np.zeros(h.shape,dtype=np.uint16)
  for i,v in enumerate(h):
    if not v.sum():f[i,0]=4096;continue
    ix=np.flatnonzero(v); ideal=v[ix]/v.sum()*(4096-len(ix))
    u=np.floor(ideal).astype(int)+1
    u[np.argsort(ideal-np.floor(ideal))[::-1][:4096-u.sum()]]+=1
    f[i,ix]=u
  return f
def entropy(h):
  from scipy.special import xlogy
  return float((xlogy(h.sum(1),h.sum(1)).sum()-xlogy(h,h).sum())/np.log(2))
def encode(e,c,h):
  f=freq(h); s=(np.cumsum(f,axis=1)-f).astype(np.uint16)
  out=np.empty(2*e.size+16,np.uint8)
  n=lib.enc(p(e),p(c),e.size,p(f),p(s),p(out))
  assert n>0
  return frame(z(f.tobytes()))+out[:n].tobytes()
def decode(b,c,k):
  t,b=unframe(b); f=np.frombuffer(D.decompress(t),np.uint16).reshape(k,256)
  s=(np.cumsum(f,axis=1)-f).astype(np.uint16)
  lut=np.vstack([np.repeat(np.arange(256,dtype=np.uint8),v.astype(int)) for v in f])
  out=np.empty(c.size,np.uint8); inp=np.frombuffer(b,np.uint8)
  assert lib.dec(p(inp),len(inp),p(c),len(c),p(f),p(s),p(lut),p(out))
  return out
