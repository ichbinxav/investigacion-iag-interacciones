import numpy as np,ctypes as ct
from pathlib import Path
lib=ct.CDLL(str(Path(__file__).with_name('libmotor.so')))
p=ct.c_void_p
lib.build.argtypes=[ct.c_int]+[p]*5;lib.build.restype=p
lib.release.argtypes=[p]
lib.ask.argtypes=[p,p,p,p,ct.c_int,ct.c_double,ct.c_double];lib.ask.restype=ct.c_int
class Index:
    def __init__(self,W,u,mode=6,center=None):
        if W.dtype!=np.float32 or W.ndim!=2 or W.shape[1]!=512 or len(W)<64 or len(W)%16 or not np.isfinite(W).all() or abs(W).max()>1:raise ValueError('domain')
        if u.dtype!=np.float32 or u.shape!=(512,) or not np.isfinite(u).all() or abs(u).max()>1:raise ValueError('axis')
        self.original=np.array(W,copy=True,order='C');self.original.flags.writeable=False
        u=np.ascontiguousarray(u)
        m=self.original.mean(axis=0,dtype='d').astype('f') if center is None else np.ascontiguousarray(center,dtype='f')
        if m.shape!=(512,) or not np.isfinite(m).all() or abs(m).max()>1:raise ValueError('center')
        a=self.original@u-m@u;ids=np.argsort(-a).astype('i4')
        self.ptr=lib.build(len(W),*[a.ctypes.data for a in (self.original,u,m,ids,self.original)])
        if not self.ptr:raise ValueError('IEEE')
        self.mode=mode
    def __del__(self):
        if getattr(self,'ptr',None):lib.release(self.ptr)
    def ask(self,x,mode=None):
        if x.dtype!=np.float32 or x.shape!=(512,) or not np.isfinite(x).all():raise ValueError('x')
        raw=np.ascontiguousarray(x);out=np.zeros(14,'i4')
        if lib.ask(self.ptr,raw.ctypes.data,raw.ctypes.data,out.ctypes.data,self.mode if mode is None else mode,0.,1.):raise ValueError('domain')
        return out
