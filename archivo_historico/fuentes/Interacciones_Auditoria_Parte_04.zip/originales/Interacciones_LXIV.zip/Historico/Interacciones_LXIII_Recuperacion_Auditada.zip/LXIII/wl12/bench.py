import ctypes as C,time,numpy as np
lib=C.CDLL('./gemm.so');lib.mm.argtypes=[C.c_void_p]*3+[C.c_int]*4
lib.mm.restype=None
def mm(x,w,nt=4):
 a=np.ascontiguousarray(x,dtype='f');b=np.ascontiguousarray(w,dtype='f')
 m,k=a.shape;n,d=b.shape;assert k==d and k%512==0 and n%32==0 and m%8==0
 y=np.empty((m,n),'f');lib.mm(a.ctypes.data,b.ctypes.data,y.ctypes.data,m,n,k,nt)
 return y
if __name__=='__main__':
 R=np.random.default_rng(42)
 a=R.normal(size=(1024,3584)).astype('f');w=R.normal(size=(1024,3584)).astype('f')
 for nt in [2,4,6]:
    t=time.perf_counter();b=mm(a,w,nt);s=time.perf_counter()-t
    print(s,2*1024**2*3584/s/1e9,np.std(b-a@w.T),flush=True)
 t=time.perf_counter();a@w.T;print('sgemm',time.perf_counter()-t)
