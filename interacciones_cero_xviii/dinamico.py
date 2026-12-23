import numpy as np,ctypes as ct
from pathlib import Path
lib=ct.CDLL(str(Path(__file__).with_name('libdinamico.so')))
p=ct.c_void_p
lib.build.argtypes=[ct.c_int]+[p]*5+[ct.c_int];lib.build.restype=p
lib.release.argtypes=[p]
lib.ask.argtypes=[p,p,p,p,ct.c_int,ct.c_double,ct.c_double];lib.ask.restype=ct.c_int
class Index:
    def __init__(self,W,u,rotate=True,bits=8):
        if W.dtype!=np.float32 or W.ndim!=2 or W.shape[1]!=512 or len(W)<64 or len(W)%16 or not np.isfinite(W).all() or abs(W).max()>1:raise ValueError('domain')
        if u.dtype!=np.float32 or u.shape!=(512,) or not np.isfinite(u).all() or abs(u).max()>1:raise ValueError('axis')
        self.original=np.array(W,copy=True,order='C');self.original.flags.writeable=False
        self.rotate=rotate
        if rotate:
            # Algebraic basis of W only; no fit on states.
            m=W.mean(axis=0,dtype='d').astype('f')
            R=W-m;R-=np.outer(R@u,u)
            eig=np.linalg.eigh(R.T@R)[1][:,::-1].astype('f')
            self.B=np.ascontiguousarray(eig,dtype='d')
            if not np.isfinite(self.B).all() or np.max(np.sum(self.B*self.B,axis=1))>2:raise ValueError('basis row norm')
            self.delta=float(np.linalg.norm(self.B@self.B.T-np.eye(512),'fro')*(1+2**-40)+2**-29)
            if self.delta>.001:raise ValueError("basis defect")
            self.wmax=float(np.sqrt(np.max(np.sum(W.astype('d')**2,axis=1)))*(1+2**-40))
            self.W=np.ascontiguousarray((W.astype('d')@self.B).astype('f'))
            self.factor=2.**max(0,int(np.ceil(np.log2(max(1.,float(abs(self.W).max()))))))
            self.W/=np.float32(self.factor)
            u=np.ascontiguousarray((u.astype('d')@self.B).astype('f'))
            self.Bt=np.ascontiguousarray(self.B.T)
            # all per-coordinate transforms are sums of binary32 products;
            # FP32 conversion + binary64 dot error covered by 2^-23 * norm.
            self.rot_error=self.wmax*(self.delta+2**-17)
        else:
            self.perm=np.argsort(-W.var(axis=0,dtype='d'))
            self.W=np.ascontiguousarray(W[:,self.perm])
            u=np.ascontiguousarray(u[self.perm])
        if abs(self.W).max()>1 or abs(u).max()>1:raise ValueError(('rotated domain',abs(self.W).max(),abs(u).max()))
        self.W.flags.writeable=False
        m=self.W.mean(axis=0,dtype='d').astype('f')
        a=(self.W-m)@u
        ids=np.argsort(-a).astype('i4')
        # Preserve high projection first, group neighbouring coefficients in
        # windows of 256; ordering changes only efficiency.
        for j in range(64,len(ids),256):
            v=ids[j:j+256];v[:]=v[np.argsort(self.W[v,0])]
        self.axis=u
        self.ptr=lib.build(len(W),*[a.ctypes.data for a in (self.W,u,m,ids,self.original)],bits)
        if not self.ptr:raise ValueError('IEEE')
    def __del__(self):
        if getattr(self,'ptr',None):lib.release(self.ptr)
    def ask(self,x,mode=0):
        if x.dtype!=np.float32 or x.shape!=(512,) or not np.isfinite(x).all():raise ValueError('x')
        raw=np.ascontiguousarray(x)
        if self.rotate:
            v=np.ascontiguousarray((self.Bt@x.astype('d')).astype('f'))
            extra=float(np.nextafter((self.rot_error*np.linalg.norm(x.astype('d'))*(1+2**-40)+2**-100)/self.factor,np.inf))
        else:
            v=np.ascontiguousarray(x[self.perm]);extra=0.;self.factor=1.
        out=np.zeros(17,'i4')
        if lib.ask(self.ptr,v.ctypes.data,raw.ctypes.data,out.ctypes.data,mode,extra,self.factor):raise ValueError(('domain',abs(v).max(),self.factor,float(v@self.axis)))
        return out
