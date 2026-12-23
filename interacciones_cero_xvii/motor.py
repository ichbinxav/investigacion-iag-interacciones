"""Intervalos para la factorización lineal, sin suponer ortogonalidad exacta."""
import numpy as np
from pathlib import Path
import ctypes as ct
lib=ct.CDLL(str(Path(__file__).with_name('libmotor.so')))
p=ct.c_void_p
lib.rank.argtypes=[ct.c_int]+[p]*2+[p]*4+[p]*2+[p]*3;lib.rank.restype=ct.c_int
# Ruido numérico cubierto: para suma de 512 productos dobles de FP32,
# gamma_(2*512) < 2^-42; para productos exactos gamma_512 < 2^-43. Se usan cotas más grandes y redondeo hacia fuera.
def up(a):return np.nextafter(a,np.inf)
def norm(a):
    # error relativo de suma de cuadrados y raíz de 512 términos, muy por debajo de 2^-40
    return up(np.linalg.norm(a,axis=-1)*(1+2**-40)+2**-1022)
class Index:
    def __init__(self,W,u):
        if not (W.dtype==np.float32 and W.ndim==2 and W.shape[1]==512 and 3<=len(W)<=2**30):raise ValueError("fuera del dominio acelerado")
        if not (u.dtype==np.float32 and u.shape==(512,) and np.isfinite(u).all()):raise ValueError("fuera del dominio acelerado")
        if not lib.environment():raise ValueError("entorno IEEE")
        # Narrow certified accelerated domain. Fallback for other data is in XI.
        if not (np.isfinite(W).all() and np.max(abs(W))<=1 and np.max(abs(u))<=1):raise ValueError("fuera del dominio acelerado")
        self.W=np.array(W,copy=True,order="C");self.W.flags.writeable=False
        self.u=np.array(u,copy=True,order="C")
        Wd=W.astype('d');ud=u.astype('d');m=Wd.mean(0).astype('f')
        self.m=m
        # Choose a and C freely: the certificate uses their actual stored values.
        a=((Wd-m)@ud).astype('f')
        R=Wd-m-a[:,None].astype('d')*ud
        # deterministic spectral decomposition of weights only
        B=np.linalg.eigh(R.T@R)[1][:,::-1].astype('f')
        self.B=np.ascontiguousarray(B.T,dtype="d")
        self.ud=ud;self.md=m.astype("d")
        C=np.ascontiguousarray((R@B.astype('d')).astype('f'))
        if not (abs(C).max()<=4 and abs(a).max()<=32 and abs(B).max()<=2):raise ValueError("fuera del dominio acelerado")
        # For this bounded domain, absolute component error <= 2^-30 covers
        # reconstruction dot, common-term subtraction and conversion to binary64.
        E=R-C.astype('d')@B.astype('d').T
        self.rem=up(norm(E)+2**-30*32)
        if not (self.rem.max()<=1):raise ValueError("fuera del dominio acelerado")
        self.a=a.astype('d');self.hi=Wd@ud
        # This projection may be approximate; global absolute error <= 2^-30.
        self.hi=up(self.hi+2**-30)
        self.lo=np.nextafter(Wd@ud-2**-30,-np.inf)
        self.maxa=float(up(np.max(abs(a.astype('d')))))
        self.codes=[];self.scales=[];self.errs=[];self.radii=[];self.sums=[]
        for start,end in ((0,256),(256,384),(384,512)):
            t=C[:,start:end].astype('d')
            scale=np.maximum(np.max(abs(t),axis=1)/127,2**-120).astype('f').astype('d')
            q=np.rint(t/scale[:,None]).clip(-127,127).astype('i1')
            self.codes.append(np.ascontiguousarray(q));self.scales.append(scale)
            self.errs.append(up(norm(t-q*scale[:,None])+2**-40))
            self.radii.append(norm(t))
            self.sums.append(np.sum(q,axis=1,dtype='i4')*128)
        self.meta=np.ascontiguousarray(np.column_stack([self.hi,self.lo,self.rem,self.a,*self.scales,*self.errs,*self.radii,*self.sums]))
        self.ids=np.ascontiguousarray(np.argsort(-self.hi).astype('i4'))
        self.meta=self.meta[self.ids].copy();self.codes=[a[self.ids].copy() for a in self.codes]
        # Envelope of consecutive families: use max of upper, min of lower,
        # max of residual and each block norm. Does not read member codes.
        self.families=np.ascontiguousarray([
            [g[:,0].max(),g[:,1].min(),g[:,2].max(),*g[:,10:13].max(axis=0)]
            for j in range(64,len(W),64) for g in [self.meta[j:j+64]]],dtype='d')
    def ask(self,x):
        if not lib.environment():raise ValueError("entorno IEEE")
        if not (x.dtype==np.float32 and x.shape==(512,) and np.isfinite(x).all() and np.max(abs(x))<=1024):raise ValueError("fuera del dominio acelerado")
        x=np.ascontiguousarray(x)
        v=x.astype('d');h=float(np.float32(v@self.ud))
        # h is arbitrary chosen pivot, not required exact.
        v=v-h*self.ud
        # Bound component error of v <= 2^-30 in domain |h|<=1024
        if not (abs(h)<=1024):raise ValueError("fuera del dominio acelerado")
        y=self.B@v
        # bound of every y error including v rounding, <= 2^-18 by L1
        ynorm=[];scale=[];err=[];zz=[]
        for l,r in ((0,256),(256,384),(384,512)):
            a=y[l:r];s=max(max(abs(a))/127,2**-120)
            z=np.rint(a/s).clip(-127,127).astype('i2')
            zz.append((z+128).astype('u1'));scale.append(s)
            err.append(float(up(norm(a-z*s)+2**-17*16)))
            ynorm.append(float(up(norm(a)+2**-17*16)))
        vnorm=float(up(norm(v)+2**-30*32))
        off=float(v@self.md+self.maxa*(abs(v@self.ud)+2**-18)+2**-18)
        pars=np.array([h,off,vnorm,*scale,*err,*ynorm],'d')
        z=np.concatenate(zz);out=np.zeros(10,'i4')
        args=[x,self.W,*self.codes,self.meta,z,pars,self.ids,self.families,out]
        if lib.rank(len(self.W),*[a.ctypes.data for a in args]):raise ValueError('entorno IEEE')
        return out
