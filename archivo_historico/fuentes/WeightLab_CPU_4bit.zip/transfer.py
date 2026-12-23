import ctypes as ct,numpy as np,sys
ct.CDLL('./glue.so',mode=ct.RTLD_GLOBAL)
gg=ct.CDLL('./gg.so').gg;gg.argtypes=[ct.c_int]+[ct.c_void_p]*3;gg.restype=ct.c_float
p=lambda x:x.ctypes.data
l=int(sys.argv[1])
W=np.load(f'w{l}.npy');X=np.load(f'cal{l}.npy')
for m in (0,2):
 b=np.empty((2048,16,18),'u1');assert gg(m,p(b),p(W),None)==4.5
 a=b[:,:,2:];idx=np.concatenate([a&15,a>>4],2)
 book=np.arange(-8,8) if not m else [-127,-104,-83,-65,-49,-35,-22,-10,1,13,25,38,53,69,89,113]
 scales=b[:,:,:2].view('<f2')[:,:,0]
 vals=np.array(book,'f')[idx]*scales[:,:,None]
 versions=[b.copy(),b.copy(),b.copy()]
 for i in range(0,2048,64):
  r=slice(i,i+64)
  z=(X.reshape(-1,16,32).transpose(1,0,2)@vals[r].transpose(1,2,0)).transpose(2,1,0).copy()
  G=z.transpose(0,2,1)@z
  d=z.transpose(0,2,1)@((X@W[r].T).T-z.sum(2))[:,:,None]
  for j,reg in enumerate([1e-7,.0025]):
   H=G+np.eye(16)*np.trace(G,axis1=1,axis2=2)[:,None,None]*reg
   u=np.linalg.solve(H,d)[:,:,0]
   versions[j+1][r,:,:2].view('<f2')[:,:,0]=scales[r]*(1+u)
 for tag in ['hold','alice']:
  x=np.load(f'{tag}{l}.npy');ref=x@W.T;out=np.empty_like(ref);e=[]
  for buf in versions:
   for j,v in enumerate(x):gg(m,p(buf),p(v),p(out[j]))
   e.append(100*np.linalg.norm(out-ref)/np.linalg.norm(ref))
  print(l,m,tag,*e,flush=True)
