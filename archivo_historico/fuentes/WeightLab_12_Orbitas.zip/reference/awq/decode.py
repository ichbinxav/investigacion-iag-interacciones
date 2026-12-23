"""Decode AWQ in FP32, including the zero point. No ExLlama conversion."""
import ctypes as C
from pathlib import Path
import numpy as np
from data import scratch

lib=C.CDLL(str(scratch()/'unpack.so'))
lib.unpack.argtypes=[C.c_void_p]*3+[C.c_int]*3+[C.c_void_p]
lib.unpack.restype=None

def dequant(q,z,s):
    rows,words=q.shape
    cols=words*8
    stride=q.strides[0]*2
    assert q.dtype==z.dtype==np.dtype('<u4') and s.dtype==np.dtype('<f2')
    assert rows%128==0 and z.shape==(rows//128,words) and s.shape==(rows//128,cols)
    assert q.strides==z.strides==(stride//2,4) and s.strides==(stride*2,2)
    assert stride>=cols
    out=np.empty((rows,cols),'f')
    lib.unpack(q.ctypes.data,z.ctypes.data,s.ctypes.data,stride,rows,cols,out.ctypes.data)
    return out

def numpy_codes(a):
    # Independent NumPy interpretation of AutoAWQ dequantize_gemm.
    # Extraction uses the signed I32 words, a shift, then a four-bit mask.
    shifts=np.arange(0,32,4,dtype='<i4')
    nibbles=(a.view('<i4')[...,None]>>shifts)&15
    return nibbles[...,[0,4,1,5,2,6,3,7]].reshape(len(a),-1)

def check_rows(w,q,z,s):
    # Check first and last input in EACH group for EVERY output.
    z0=numpy_codes(z)
    for i in [0,127]:
        delta=numpy_codes(q[i::128])-z0
        reference=delta.astype('f')*s.astype('f')
        np.testing.assert_array_equal(reference,w[i::128])
    return s.size*2

def pack_reference(arr):
    acc=np.zeros((len(arr),arr.shape[1]//8),'<u4')
    for i,j in enumerate([0,2,4,6,1,3,5,7]):
        acc|=arr[:,j::8].astype('<u4')<<(4*i)
    return acc

def selftest():
    rng=np.random.default_rng(20261220)
    vals=rng.integers(16,size=(384,168),dtype=np.int16)
    zeros=rng.integers(16,size=(3,168),dtype=np.int16)
    scales=rng.uniform(.0001,.15,size=(3,168)).astype('<f2')
    vals[0,:8]=np.arange(8)
    zeros[0,:8]=np.arange(8,16)
    q=pack_reference(vals)
    z=pack_reference(zeros)
    assert q[0,0]==0x75316420 and z[0,0]==0xfdb9eca8
    expected=(vals-zeros.repeat(128,0)).astype('f')*scales.astype('f').repeat(128,0)
    actual=dequant(q,z,scales)
    np.testing.assert_array_equal(actual,expected)
    check_rows(actual,q,z,scales)
    np.testing.assert_array_equal(dequant(q[128:,2:18],z[1:,2:18],scales[1:,16:144]),
                                  expected[128:,16:144])
    print('Synthetic decoder OK:',actual.size,'weights and a strided slice',flush=True)
if __name__=='__main__':selftest()
