import ctypes as C,time,numpy as np
lib=C.CDLL('./stream.so');lib.mm.argtypes=[C.c_void_p]*3+[C.c_int]*4
lib.mm.restype=None
lib.pack.argtypes=[C.c_void_p,C.c_void_p,C.c_int]
lib.pack.restype=None
def pack(w):
 assert w.flags.c_contiguous and w.dtype==np.float32 and w.size%32==0
 b=np.empty_like(w,dtype=np.uint16)
 lib.pack(w.ctypes.data,b.ctypes.data,b.size)
 return b
def mm(x,w,nt=3):
 a=np.ascontiguousarray(x,dtype='f');b=w if w.dtype==np.uint16 else pack(w)
 m,k=a.shape;d,n=b.shape;assert k==d and k%512==0 and n%32==0 and m%8==0
 y=np.empty((m,n),'f');lib.mm(a.ctypes.data,b.ctypes.data,y.ctypes.data,m,n,k,nt)
 return y
if __name__=='__main__':
 R=np.random.default_rng(42)
 a=R.normal(size=(1024,3584)).astype('f');w=R.normal(size=(3584,3584)).astype('f')
 for nt in [2,3,4,6]:
    t=time.perf_counter();b=mm(a,w,nt);s=time.perf_counter()-t
    print(s,2*1024*3584**2/s/1e9,np.std(b[:10]-a[:10]@w),flush=True)
