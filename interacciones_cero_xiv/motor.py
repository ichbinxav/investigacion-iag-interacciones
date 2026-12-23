from pathlib import Path
import ctypes as ct
import numpy as np
lib=ct.CDLL(str(Path(__file__).with_name('xiv.so')))
lib.build.argtypes=[ct.c_int]+[ct.c_void_p]*4
lib.build.restype=ct.c_void_p
lib.release.argtypes=[ct.c_void_p];lib.release.restype=None
lib.runxi.argtypes=[ct.c_void_p]*3+[ct.c_int];lib.runxi.restype=ct.c_int
class Index:
    def __init__(self,W,u):
        if W.dtype!=np.float32 or W.ndim!=2 or W.shape[1]!=512 or not np.isfinite(W).all():raise ValueError
        if u.shape!=(512,) or u.dtype!=np.float32 or not np.max(abs(u))<=1:raise ValueError
        if len(W)<=64 or len(W)%16 or len(W)>2**30:raise ValueError
        self.perm=np.argsort(-W.std(axis=0,dtype="d")); W=W[:,self.perm];u=u[self.perm]
        self.W=np.array(W,copy=True,order='C')
        self.W.flags.writeable=False
        u=np.ascontiguousarray(u)
        m=W.mean(axis=0,dtype='d').astype('f')
        # Affects traversal order only. Rigorous bounds are built in C++.
        v=W[64:]-m if np.max(abs(W))<1e12 else W[64:].astype("d")-m
        r=v@u
        order=(64+np.argsort(-(r+.09375*np.linalg.norm(v-r[:,None]*u,axis=1)))).astype('i4')
        self.ptr=lib.build(len(W),*[a.ctypes.data for a in (self.W,u,m,order)])
        if not self.ptr:raise RuntimeError('Entorno numérico no admitido')
    def __del__(self):
        if getattr(self,'ptr',None):lib.release(self.ptr)
    def ask(self,x,direct=False):
        if x.dtype!=np.float32 or x.shape!=(512,) or not x.flags.c_contiguous:raise ValueError
        x=x[self.perm]
        out=np.zeros(10,'i4')
        ret=lib.runxi(self.ptr,x.ctypes.data,out.ctypes.data,int(direct))
        if ret:raise ValueError('Revisar datos y modo IEEE',ret)
        return out
