"""Dense FP32 GEMV + mathematically bounded candidate refinement."""
import numpy as np,ctypes as ct
from pathlib import Path
lib=ct.CDLL(str(Path(__file__).with_name('libgemv.so')))
p=ct.c_void_p
lib.rank_subset.argtypes=[p,p,p,ct.c_int,p];lib.rank_subset.restype=ct.c_int
class Index:
    def __init__(self,W,u=None):
        if W.dtype!=np.float32 or W.ndim!=2 or W.shape[1]!=512 or not np.isfinite(W).all() or abs(W).max()>1:raise ValueError('domain')
        self.W=np.ascontiguousarray(W);self.W.flags.writeable=False
        self.maxnorm=float(np.sqrt(np.max(np.sum(W.astype('d')**2,axis=1)))*(1+2**-40)+2**-100)
    def ask(self,x):
        if x.dtype!=np.float32 or x.shape!=(512,) or not np.isfinite(x).all() or abs(x).max()>1024:raise ValueError('domain')
        x=np.ascontiguousarray(x)
        s=(self.W@x).astype('d')
        # gamma_1024(binary32) < 2^-13, plus tiny absolute underflow allowance.
        e=float(np.nextafter(self.maxnorm*np.linalg.norm(x.astype('d'))*2**-13*(1+2**-40)+2**-100,np.inf))
        floor=np.nextafter(np.partition(s,-3)[-3]-e,-np.inf)
        ids=np.ascontiguousarray(np.flatnonzero(np.nextafter(s+e,np.inf)>=floor).astype('i4'))
        out=np.zeros(5,'i4')
        if lib.rank_subset(self.W.ctypes.data,x.ctypes.data,ids.ctypes.data,len(ids),out.ctypes.data):raise ValueError('IEEE')
        out[4]=len(ids);return out
