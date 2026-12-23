import sys,numpy as np;sys.path.insert(0,sys.argv[1]);from codec import encode,decode
r=np.random.default_rng(5);x=r.normal(size=(2048,128)).astype('f')
import hashlib
print('bytes normales',[hashlib.sha256(encode(x*.02,b)[1].tobytes()).hexdigest()[:12] for b in(2,3,4)])
y,o=encode(x[:8]*1e4,3);print('norma de grupo >65504: finito',bool(np.isfinite(y).all()),'error rel.',float(((y-x[:8]*1e4)**2).sum()/((x[:8]*1e4)**2).sum()) if np.isfinite(y).all() else None)
