# Same estimator. Restrict BLAS inside the small bands, keep multithreaded GEMMs.
import blocks as b
from blocks import *
from threadpoolctl import threadpool_limits
from concurrent.futures import ThreadPoolExecutor
def fastencode(k,x,w,p):
 d,m=w.shape
 rms=np.sqrt((x*x).mean(0)).clip(1e-8)
 power=np.einsum('ij,ij->i',w,w)/m
 imp=np.sqrt((.75*rms**2+.25*np.mean(rms**2))*power)
 order=np.argsort(-imp,kind='stable').reshape(-1,512)
 r=rates(np.sqrt(np.mean(imp[order]**2,axis=1)),rate(k))
 parts=[struct.pack('<II',d,m),order.astype('<u2').tobytes()]
 def quantize(arg):
  ix,cost=arg
  xs=x[:,ix].copy()
  plan=e8.factor(xs,.65 if 'down_proj' in k else .24)
  raw,it=e8.matrix(w[ix].T.copy(),plan,int(cost*m*512/8))
  return raw,it
 tries=0
 with threadpool_limits(limits=1,user_api='blas'):
  with ThreadPoolExecutor(2 if m>10000 else 4) as pool:
   for raw,it in pool.map(quantize,zip(order,r)):
    tries+=it
    parts.extend([struct.pack('<I',len(raw)),raw])
 atomic(p,b''.join(parts))
 return tries
if __name__=='__main__':
 b.encode=fastencode
 b.train("--clean" in sys.argv)
