import sys,time,numpy as np
sys.path.insert(0,'/private/tmp/claude-501/s/042050857586/scratchpad/cabeza/lib')
from codec import encode,decode
rng=np.random.default_rng(0)
x=(rng.standard_normal(128*2000)*0.03).astype('f')
for b in (2,3,4,5,6):
  for tr in (False,True):
    t0=time.time(); y,o=encode(x,b,tr,3); t1=time.time()
    d=decode(o,b,tr)
    err=np.abs(d.ravel()-y.ravel()).max(); rel=np.linalg.norm(x-y)/np.linalg.norm(x)
    print(f"b={b} trellis={tr} stride={o.shape[1]} bytes={o.nbytes} bpw={o.nbytes*8/x.size:.4f} enc_s={t1-t0:.3f} roundtrip_maxabs={err:.3e} nrmse={rel:.5f}")
