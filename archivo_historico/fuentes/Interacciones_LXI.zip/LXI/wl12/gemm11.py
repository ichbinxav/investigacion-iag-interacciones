"""Conventional FP32 BLAS with independent row strips to avoid waiting on other jobs."""
import os,numpy as np
from concurrent.futures import ThreadPoolExecutor
_threads=int(os.environ.get('STRIPS','0'))
if _threads:
 from threadpoolctl import threadpool_limits
 _pool=ThreadPoolExecutor(_threads)
 _pin=threadpool_limits(limits=1,user_api='blas')
def dot(a,b):
 if not _threads:return a@b
 assert a.dtype==b.dtype==np.float32
 if len(a)<512 or len(a)*b.size<10**9:return a@b
 y=np.empty((len(a),b.shape[1]),'f')
 step=512 if len(a)>1536 else 256
 def run(i):
  s=slice(i,i+step)
  np.matmul(a[s],b,out=y[s])
 for unused in _pool.map(run,range(0,len(a),step)):pass
 return y
