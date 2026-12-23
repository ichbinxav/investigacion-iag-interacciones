import numpy as np,ctypes as ct
from pathlib import Path
lib=ct.CDLL(str(Path(__file__).with_name('libcoords.so')))
p=ct.c_void_p
lib.build.argtypes=[ct.c_int]+[p]*4;lib.build.restype=p
lib.release.argtypes=[p]
lib.ask.argtypes=[p,p,p,ct.c_int];lib.ask.restype=ct.c_int
class Index:
    def __init__(self,W,u):
        if W.dtype!=np.float32 or W.ndim!=2 or W.shape[1]!=512 or len(W)<64 or len(W)%16 or not np.isfinite(W).all() or abs(W).max()>1:raise ValueError('domain')
        if u.dtype!=np.float32 or u.shape!=(512,) or not np.isfinite(u).all() or abs(u).max()>1:raise ValueError('axis')
        # Four families of coordinates, sorted by variance. No text calibration.
        self.perm=np.argsort(-W.var(axis=0,dtype='d'))
        self.W=np.ascontiguousarray(W[:,self.perm]);self.W.flags.writeable=False
        u=np.ascontiguousarray(u[self.perm])
        m=self.W.mean(axis=0,dtype='d').astype('f')
        # Rank order estimated only to choose traversal (not used as certificate).
        a=(self.W-m)@u
        ids=np.ascontiguousarray(np.argsort(-a).astype('i4'))
        self.ptr=lib.build(len(W),*[a.ctypes.data for a in (self.W,u,m,ids)])
        if not self.ptr:raise ValueError('IEEE')
    def __del__(self):
        if getattr(self,'ptr',None):lib.release(self.ptr)
    def ask(self,x,mode=0):
        if x.dtype!=np.float32 or x.shape!=(512,) or not np.isfinite(x).all():raise ValueError('x')
        v=np.ascontiguousarray(x[self.perm]);out=np.zeros(12,'i4')
        if lib.ask(self.ptr,v.ctypes.data,out.ctypes.data,mode):raise ValueError('domain')
        return out
