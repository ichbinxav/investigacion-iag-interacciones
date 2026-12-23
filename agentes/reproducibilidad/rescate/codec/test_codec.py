import numpy as np
from codec import encode,decode
rng=np.random.default_rng(42)
for data in [np.zeros((16,128),'f'),rng.normal(size=(64,128)).astype('f'),rng.laplace(size=(64,128)).astype('f')]:
 for b in (2,3,4):
  for trellis in (0,1):
   y0,o0=encode(data,b,trellis,0);y,o=encode(data,b,trellis,3);z=decode(o,b,trellis);assert o.nbytes==len(data)*(16*b+2);assert np.allclose(y,z,atol=1e-5,rtol=1e-6);assert np.sum((data-y)**2)<=np.sum((data-y0)**2)+1e-5
print('18 configurations: decoder roundtrip, exact byte accounting, non-increasing error')
