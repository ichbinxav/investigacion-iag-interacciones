from codec import *
def sparse(w,k):
 # One signed extremum per group. Least squares magnitude shared across one row.
 g=w.reshape(len(w),-1,k)
 j=np.argmax(abs(g),2);v=np.take_along_axis(g,j[...,None],axis=-1)[...,0]
 a=abs(v).mean(1).astype('<f2')
 ids=(j+k*(v<0)).astype(np.uint8)
 n=k.bit_length()
 s=np.packbits(((ids.ravel()[:,None]>>np.arange(n,dtype='uint8'))&1)).tobytes()
 return b'T'+bytes([k])+a.tobytes()+s
def dense(sh,b):
 k=b[0];n=k.bit_length();a=np.frombuffer(b,dtype='<f2',count=sh[0],offset=1).astype('f')
 idx=np.unpackbits(np.frombuffer(b[1+2*sh[0]:],np.uint8))[:np.prod(sh)//k*n].reshape(-1,n)@(1<<np.arange(n,dtype=np.int32))
 ids=idx.reshape(sh[0],-1)
 out=np.zeros((*ids.shape,k),'f')
 np.put_along_axis(out,(ids%k)[...,None],(np.where(ids<k,1.,-1.)*a[:,None])[...,None],axis=-1)
 return out.reshape(sh)
