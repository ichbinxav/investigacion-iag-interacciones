"""WeightLab P(E8) exact reconstruction and certified filtering, no dense W."""
import numpy as np,ctypes as ct,struct,time
from pathlib import Path
lib=ct.CDLL(str(Path(__file__).with_name('libflujo.so')))
p=ct.c_void_p
lib.create.argtypes=[ct.c_int,p];lib.create.restype=p
lib.append.argtypes=[p,ct.c_int,ct.c_int,p,p,p];lib.append.restype=None
lib.finish.argtypes=[p];lib.finish.restype=None
lib.payload.argtypes=[p];lib.payload.restype=ct.c_uint64
lib.release.argtypes=[p]
lib.ask.argtypes=[p,p,p,ct.c_int];lib.ask.restype=ct.c_int
lib.reconstruct.argtypes=[p,ct.c_int,p];lib.reconstruct.restype=None
lib.exceptions_count.argtypes=[p];lib.exceptions_count.restype=ct.c_uint64
class Index:
    def __init__(self,model,mode=6):
        from pack import unframe
        import entropy,lattice
        arr=model.idx['embed_out.weight'];n=sum(sh[0] for _,sh,_,_ in arr)
        if n%16 or n<16:raise ValueError('shape')
        self.ptr=None
        u=None;seen=np.zeros(n,'?');read=0
        for i,sh,o,bn in arr:
            if sh[1]!=512 or i<0 or i+sh[0]>n or seen[i:i+sh[0]].any():raise ValueError('shape')
            model.file.seek(o);b=model.file.read(bn);read+=len(b)
            if b[:1]!=b'P':raise ValueError('not P')
            ub,b=unframe(b[1:]);ab,b=unframe(b)
            axis=np.frombuffer(ub,'<f4').copy()
            if axis.shape!=(512,) or not np.isfinite(axis).all() or abs(axis).max()>1:raise ValueError('axis')
            if u is None:
                u=axis;self.ptr=lib.create(n,u.ctypes.data)
                if not self.ptr:raise ValueError("IEEE")
            elif not np.array_equal(u,axis):raise ValueError('different axes')
            a=np.frombuffer(ab,'<f4').reshape(sh[0],1)
            if b[:1]!=b'E':raise ValueError('not E8')
            b=b[1:];cent=struct.unpack_from('<I',b)[0]
            if cent!=0:raise ValueError('center')
            end=512+sh[0];coeff=np.frombuffer(b,'<f2',end,4).astype('f')
            if not np.all(coeff[:512]==1):raise ValueError('scale')
            row=coeff[-sh[0]:]
            if not np.isfinite(row).all() or np.any(row<0) or np.any(row>1):raise ValueError('row')
            sym=entropy.decode(b[4+2*end:],max_elements=sh[0]*512).reshape(sh)
            lam=lattice.decode(sym);qq=lam*2
            if (qq.min()<-64 or qq.max()>63 or not np.all(qq==np.rint(qq))):raise ValueError('integer range')
            w0=lam*row[:,None]
            # same FP32 matrix product and shape as pack.unpack's P correction
            k=(a-w0@u.reshape(512,1)).reshape(-1)
            if not np.isfinite(k).all() or abs(k).max()>32:raise ValueError('correction')
            q=np.ascontiguousarray(qq,dtype='i1');lib.append(self.ptr,i,sh[0],q.ctypes.data,row.ctypes.data,k.ctypes.data);seen[i:i+sh[0]]=True
        if not seen.all():raise ValueError('missing rows')
        self.n=n;self.read=read;self.mode=mode
        lib.finish(self.ptr);self.payload=int(lib.payload(self.ptr))
        self.exceptions=int(lib.exceptions_count(self.ptr))
    def __del__(self):
        if getattr(self,'ptr',None):lib.release(self.ptr)
    def ask(self,x,mode=None):
        if x.dtype!=np.float32 or x.shape!=(512,) or not np.isfinite(x).all():raise ValueError('x')
        x=np.ascontiguousarray(x);out=np.zeros(14,'i4')
        if lib.ask(self.ptr,x.ctypes.data,out.ctypes.data,self.mode if mode is None else mode):raise ValueError('domain')
        return out
    def reconstruct(self,i):
        if not 0<=i<self.n:raise ValueError('row')
        a=np.empty(512,'f');lib.reconstruct(self.ptr,i,a.ctypes.data);return a
