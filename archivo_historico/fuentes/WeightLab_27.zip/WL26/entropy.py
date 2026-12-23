"""Static byte-rANS, 4 states, one empirical distribution per column.

Little endian header <4sBBQ: RA41, probability precision (14 or 16), columns,
rows. For each column a uint16 is either span followed by int16 minimum and
span-1 uint16 frequencies, or (0x8000 | count) followed by ascending pairs of
int16 symbol, uint16 frequency. Last frequency is implicit in both cases.
Then the reversed byte stream and four little endian uint32 states. Empty
arrays have only the header. Independent external integrity checks advised.
"""
import ctypes as C
from functools import lru_cache
import os,struct,subprocess,tempfile
from pathlib import Path
import numpy as np

@lru_cache(None)
def _load():
    path=Path(__file__).resolve().with_suffix('.cc')
    with tempfile.TemporaryDirectory() as d:
        target=str(Path(d)/'rans.so')
        if path.with_name('_ent.so').exists():target=str(path.with_name('_ent.so'))
        else:subprocess.run([os.environ.get('CXX','c++'),'-O3','-std=c++17','-shared','-fPIC',str(path),'-o',target],check=True)
        lib=C.CDLL(target)
    ptr,u,z=C.c_void_p,C.c_uint32,C.c_uint64
    lib.rans_encode.argtypes=[ptr,z,u,C.POINTER(ptr),C.POINTER(z)]
    lib.rans_encode.restype=ptr
    lib.rans_free.argtypes=[ptr]
    lib.rans_free.restype=None
    lib.rans_decode.argtypes=[C.c_char_p,z,ptr,z,u]
    lib.rans_decode.restype=C.c_int
    return lib

def encode(a):
    """Compress native int16 matrix [n,c], 1<=c<=64 and |a|<=10000."""
    a=np.asarray(a)
    if a.ndim!=2 or a.dtype!=np.int16 or not 1<=a.shape[1]<=64:
        raise ValueError('expected int16 array (n,c), 1 <= c <= 64')
    a=np.require(a,requirements=['C','A'])
    lib=_load()
    p=C.c_void_p();size=C.c_uint64()
    h=lib.rans_encode(a.ctypes.data,*a.shape,C.byref(p),C.byref(size))
    if not h: raise ValueError('encoding failed, check |a| <= 10000 and memory')
    try:return C.string_at(p,size.value)
    finally:lib.rans_free(h)

def decode(b,*,max_elements=1<<30):
    """Return original int16 matrix. Caller may set a tighter allocation cap."""
    b=bytes(b)
    if len(b)<14:raise ValueError('truncated rANS header')
    magic,bits,c,n=struct.unpack_from('<4sBBQ',b)
    if magic!=b'RA41' or bits not in (14,16) or not 1<=c<=64 or n*c>max_elements:
        raise ValueError('invalid rANS header or size')
    out=np.empty((n,c),dtype=np.int16)
    if not _load().rans_decode(b,len(b),out.ctypes.data,n,c):raise ValueError('invalid rANS stream')
    return out

if __name__=='__main__':
    from time import perf_counter
    rng=np.random.default_rng(42)
    for c in (1,2,3,8,16,64):
        for n in (0,1,2,3,19,512):
            for x in [np.zeros((n,c),np.int16),rng.choice(np.array([-10000,-1,50,10000],np.int16),(n,c)),rng.integers(-32,33,(n,c),dtype=np.int16)]:
                raw=encode(x)
                assert np.array_equal(x,decode(raw))
                for bad in (raw[:-1],raw+b'0',b'bad'):
                    try:decode(bad)
                    except ValueError:pass
                    else:raise AssertionError
    for x in [np.arange(-10000,10001,dtype=np.int16)[:,None],np.zeros((500000,1),np.int16),np.rint(rng.normal(0,3.8,(250000,8))).astype(np.int16)]:
        t=perf_counter();b=encode(x);s=perf_counter();r=decode(b);u=perf_counter()
        assert np.array_equal(x,r)
        print(x.shape,len(b),round(len(b)*8/x.size,4),'bits/value',round(x.size/(s-t)/1e6,1),round(x.size/(u-s)/1e6,1),'M/s')
    print('rANS round trips and malformed stream checks passed')
