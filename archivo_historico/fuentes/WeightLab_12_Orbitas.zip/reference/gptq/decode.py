"""Decode GPTQ including the group index and zero-point tensors."""
import ctypes as C
import numpy as np
from data import scratch

lib=C.CDLL(str(scratch()/'unpack.so'))
lib.unpack.argtypes=[C.c_void_p]*4+[C.c_int]*3+[C.c_void_p]
lib.unpack.restype=None

def dequant(q,z,s,g):
    rows,cols=len(g),q.shape[1]
    pitch=q.strides[0]//4
    assert q.dtype==z.dtype==g.dtype==np.dtype('<u4') and s.dtype==np.dtype('<f2')
    assert cols%8==rows%128==0 and q.shape==(rows//8,cols)
    assert z.shape==(rows//128,cols//8) and s.shape==(rows//128,cols)
    assert q.strides==(pitch*4,4) and z.strides==(pitch//2,4) and s.strides==(pitch*2,2)
    assert g.strides==(4,) and g.shape==(rows,) and g.max()<len(s)
    assert pitch>=cols and pitch%8==0
    out=np.empty((rows,cols),'f')
    lib.unpack(q.ctypes.data,z.ctypes.data,s.ctypes.data,g.ctypes.data,pitch,rows,cols,out.ctypes.data)
    return out

def check_rows(w,q,z,s,g):
    # The independent symmetric specialization applies only after validating
    # every stored zero point and group index in this checkpoint.
    assert (z==0x77777777).all() and (g==np.arange(len(g))//128).all()
    for i,raw in ((0,q[0::16]%16),(127,q[15::16]//268435456)):
        expected=(raw.astype('f')-8)*s.astype('f')
        np.testing.assert_array_equal(expected,w[i::128])
    return s.size*2

def pack_columns(arr):
    acc=np.zeros((len(arr),arr.shape[1]//8),'<u4')
    for j in range(8):
        acc|=arr[:,j::8].astype('<u4')<<(4*j)
    return acc

def selftest():
    rng=np.random.default_rng(20261220)
    vals=rng.integers(16,size=(384,168),dtype=np.int16)
    zeros=rng.integers(16,size=(3,168),dtype=np.int16)
    scales=rng.uniform(.0001,.15,size=(3,168)).astype('<f2')
    groups=rng.integers(3,size=len(vals),dtype='<u4')
    vals[:8,0]=np.arange(8)
    zeros[0,:8]=np.arange(8,16)
    q=pack_columns(vals.T).T.copy()
    z=pack_columns(zeros)
    assert q[0,0]==0x76543210 and z[0,0]==0xfedcba98
    expected=(vals-zeros[groups]-1).astype('f')*scales[groups].astype('f')
    actual=dequant(q,z,scales,groups)
    np.testing.assert_array_equal(actual,expected)
    np.testing.assert_array_equal(dequant(q[:,16:144],z[:,2:18],scales[:,16:144],groups),
                                  expected[:,16:144])
    z.fill(0x77777777)
    groups[:]=np.arange(len(groups))//128
    check_rows(dequant(q,z,scales,groups),q,z,scales,groups)
    print('Synthetic decoder OK:',actual.size,'weights and a strided slice',flush=True)
if __name__=='__main__':selftest()
