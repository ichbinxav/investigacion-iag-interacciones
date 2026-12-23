from body16 import *
gem=C.CDLL('./gemm.so');gem.mm.argtypes=[C.c_void_p]*3+[C.c_int]*4
def mm(a,b,t=7):
 m,k=a.shape;n=b.shape[0]
 assert k==b.shape[1] and m%8==0 and n%32==0 and k%32==0
 a=np.ascontiguousarray(a,'f');b=np.ascontiguousarray(b,'f')
 c=np.empty((m,n),'f');gem.mm(a.ctypes.data,b.ctypes.data,c.ctypes.data,m,n,k,t)
 return c
if __name__=='__main__':
 a=np.random.default_rng(42).standard_normal((4096,3584),dtype='f')
 for t in (7,4):
  s=time.time();c=mm(a,a[:2048],t);print(t,time.time()-s,flush=True)
  def bf2(x):
   v=x.view('u4');return ((v+32767+((v>>16)&1))&np.uint32(0xffff0000)).view('f')
  print(abs(bf2(a[:32])@bf2(a[:16]).T-c[:32,:16]).max())
