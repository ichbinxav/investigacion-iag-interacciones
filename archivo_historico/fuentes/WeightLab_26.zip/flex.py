"""Local GPTQ implementation for CPU. Group/block size 128, natural input order.
Reference algorithm Frantar et al., ICLR 2023 https://arxiv.org/abs/2210.17323 .
Uses affine quantization with optional least squares clipping search and FP16 scales.
Compile flex.cpp as indicated on its first line. Set OPENBLAS_NUM_THREADS=2.
"""
import ctypes as ctypes
import os
from pathlib import Path
import numpy as np
from scipy.linalg.lapack import spotrf, strtri

lib=ctypes.CDLL(str(Path(__file__).with_name('_flex.so')))
P,I=ctypes.c_void_p,ctypes.c_int
lib.flex_block.argtypes=[P,I,I,P,P,P,P,P,I,I,I]
lib.flex_block.restype=None

def factor(H,damp=0.01):
    """R upper triangular with R.T @ R == inv(H + damping I).
    Reverse Cholesky computes H = U @ U.T, then R = inv(U).
    """
    a=np.array(H[::-1,::-1],dtype=np.float32,order='F',copy=True)
    m=np.diag(a).mean()
    if not np.isfinite(m) or m<=0:raise ValueError('Hessian trace must be positive')
    a.ravel(order='F')[::len(a)+1]+=m*damp
    a,info=spotrf(a,lower=1,overwrite_a=True,clean=1)
    if info:raise ValueError(f'Hessian not positive definite after damping ({info})')
    a,info=strtri(a,lower=1,overwrite_c=True)
    if info:raise ValueError(f'Cholesky factor singular ({info})')
    return np.ascontiguousarray(a[::-1,::-1])

def quant(W,H,levels=6,damp=0.01,clip=True,threads=2,R=None):
    """Return uint8 codes, FP16 scales, uint8 zero points. Input W unchanged.
    Optional R=factor(H,damp) can be cached across row chunks or bit budgets.
    """
    rows,cols=W.shape
    if levels not in range(2,257) or cols%128 or H.shape!=(cols,cols) or threads<1:
        raise ValueError('Expected 2 to 256 levels, multiples of 128, compatible H and threads>0')
    if R is None:R=factor(H,damp)
    if R.shape!=H.shape or R.dtype!=np.float32 or not R.flags.c_contiguous:raise ValueError('Invalid factor')
    w=np.array(W,dtype=np.float32,order='C',copy=True)
    e=np.empty((rows,128),'f')
    q=np.empty(w.shape,np.uint8)
    s=np.empty((rows,cols//128),np.float16)
    z=np.empty(s.shape,np.uint8)
    for j in range(0,cols,128):
        lib.flex_block(w.ctypes.data+4*j,rows,cols,R.ctypes.data+4*j*(cols+1),e.ctypes.data,
                       q.ctypes.data+j,s.ctypes.data+2*(j//128),z.ctypes.data+j//128,levels,int(clip),threads)
        if j+128<cols:w[:,j+128:]-=e@R[j:j+128,j+128:]
    if not np.all(np.isfinite(s)) or not np.all(s>0):raise ArithmeticError('Unrepresentable scale')
    return q,s,z

def dequant(q,s,z):
    return ((q.reshape(*s.shape,128).astype('f')-z[...,None])*s[...,None]).reshape(q.shape)

if __name__=='__main__':
    from time import perf_counter
    rng=np.random.default_rng(42)
    for rows,cols in [(13,256),(3072,768),(768,3072)]:
        X=rng.standard_normal((1024,cols),dtype='f')
        H=X.T@X
        W=rng.standard_normal((rows,cols),dtype='f')*.02
        start=perf_counter();R=factor(H);fac=perf_counter()-start
        if cols==256:
            assert np.allclose((R.T@R)@(H+np.eye(cols)*np.diag(H).mean()*.01),np.eye(cols),atol=2e-5)
        for levels in (5,6,7):
            start=perf_counter();q,s,z=quant(W,H,levels,R=R);elapsed=perf_counter()-start
            assert np.all(q<(levels))
            qW=dequant(q,s,z)
            if cols==256:
                plain=dequant(*quant(W,np.eye(cols),levels))
                print('relative activation SSE',np.sum(((W-qW)@X.T)**2)/np.sum(((W-plain)@X.T)**2))
            print(rows,cols,levels,'factor',round(fac,3),'quant',round(elapsed,3),'M/s',round(W.size*1e-6/(elapsed+fac),1))
