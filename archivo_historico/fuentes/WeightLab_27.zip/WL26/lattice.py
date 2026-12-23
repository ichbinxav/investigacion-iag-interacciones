"""E8 quantization and 8-wide triangular feedback, in lattice units.
CPU implementation for Linux x86-64 with AVX2, FMA, g++ and OpenMP.
OMP_NUM_THREADS controls parallelism, capped at six. Build is automatic.
"""
import ctypes as C
from pathlib import Path
import tempfile
import subprocess
from functools import lru_cache
import numpy as np

@lru_cache(None)
def _load():
    path=Path(__file__).resolve().with_suffix('.cc')
    with tempfile.TemporaryDirectory() as d:
        o=Path(d)/'e8.so'
        if path.with_name('_lat.so').exists():o=path.with_name('_lat.so')
        else:subprocess.run(['g++','-std=c++17','-O3','-march=native','-fPIC','-shared',
                         '-fopenmp',str(path),'-o',str(o)],check=True)
        lib=C.CDLL(str(o))
    p,n=C.c_void_p,C.c_ssize_t
    lib.quantize.argtypes=[p,p,p,n]
    lib.quantize.restype=C.c_int
    lib.recover.argtypes=[p,p,n]
    lib.recover.restype=None
    lib.feedback.argtypes=[p,p,p,p,n,C.c_int]
    lib.feedback.restype=C.c_int
    return lib

def _matrix(x,dtype):
    x=np.ascontiguousarray(x,dtype=dtype)
    if x.ndim!=2 or x.shape[1]%8 or not x.shape[1]:
        raise ValueError('expected matrix of shape [m,8*k] with k positive')
    return x

def quant(x):
    """Each contiguous group of 8 is independent. Output (FP32 point, int16 symbols)."""
    x=_matrix(x,np.float32)
    q=np.empty_like(x)
    s=np.empty(x.shape,np.int16)
    if _load().quantize(x.ctypes.data,q.ctypes.data,s.ctypes.data,x.size//8):
        raise ValueError('nonfinite value or magnitude >32765 in E8 encoder')
    return q,s

def decode(symbols):
    """Last integer uses its low bit for the half-coset label, restoring parity."""
    s=_matrix(symbols,np.int16)
    q=np.empty(s.shape,np.float32)
    _load().recover(s.ctypes.data,q.ctypes.data,s.size//8)
    return q

def feedback(x,T):
    """For each group g in order, adjust x_g by all earlier adjusted residuals
    multiplied by T[earlier,g], then encode. Ignores on- and below-block diagonal.
    Both T and x use FP32. x has width 8,16,...,128. Returns (q,symbols).
    """
    x=_matrix(x,np.float32)
    m,d=x.shape
    T=np.ascontiguousarray(T,dtype=np.float32)
    if T.shape!=(d,d) or d>128:
        raise ValueError('T must be square with the input width <=128')
    q=np.empty_like(x)
    s=np.empty(x.shape,np.int16)
    if _load().feedback(x.ctypes.data,T.ctypes.data,q.ctypes.data,s.ctypes.data,m,d):
        raise ValueError('nonfinite value or magnitude >32765 in E8 feedback')
    return q,s

if __name__=='__main__':
    from itertools import product
    import time
    rng=np.random.default_rng(77)
    x=np.concatenate([rng.normal(size=(1024,8))*4,
                      rng.integers(-12,13,size=(256,8))*.25]).astype('f')
    q,s=quant(x)
    assert np.array_equal(q,decode(s))
    assert np.all(q.sum(1)%2==0) and np.all(q%1==q[:,0:1]%1)
    # Independent exhaustive enumeration of adjacent integer corners in each coset.
    corners=np.array(list(product([0,1],repeat=8)),dtype='f')
    best=np.full(len(x),np.inf)
    for h in [0.,.5]:
        y=np.floor(x[:,None]-h)+corners+h
        score=((x[:,None]-y)**2).sum(2)
        score[y.sum(2)%2!=0]=np.inf
        best=np.minimum(best,score.min(1))
    np.testing.assert_allclose(((q-x)**2).sum(1),best,atol=2e-6)
    for d in [8,16,24,64,96,128]:
        x=rng.normal(size=(65,d)).astype('f')*4
        T=rng.normal(size=(d,d)).astype('f')*.02
        q,s=feedback(x,T)
        assert np.array_equal(q,decode(s))
        u=x.copy()
        for k in range(0,d,8):
            hi=k+8
            z=quant(u[:,k:hi])[0]
            assert np.array_equal(z,q[:,k:hi])
            u[:,hi:]+=(u[:,k:hi]-z)@T[k:hi,hi:]
    x=rng.normal(size=(4096,d)).astype('f')*4
    t=time.perf_counter()
    q,s=feedback(x,T)
    elapsed=time.perf_counter()-t
    assert np.array_equal(q,decode(s))
    print('OK 1280 exhaustive-corner vectors, 6 feedback widths, %.1f Mweights/s'%(x.size/elapsed/1e6))
