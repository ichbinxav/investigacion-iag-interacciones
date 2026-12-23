"""Contraste en los límites de las celdas y con colas incompletas."""
from variante import Index
import numpy as np,json
from pathlib import Path
rng=np.random.default_rng(42)
u=np.eye(1,512,dtype='f')[0]
r={}
for n in (112,4160):
    w=rng.normal(0,.01,(n,512)).astype('f')
    w[:3,0]=1
    ix=Index(w,u)
    count=skip=0
    for j in range(34):
        t=np.float32(j/128)
        for a in (np.nextafter(t,np.float32(-1)),t,np.nextafter(t,np.float32(1))):
            for h in [1.,0.,-1.]:
                x=u*h;x[1]=a
                y=ix.ask(x)
                assert np.array_equal(y[:3],ix.ask(x,True)[:3])
                count+=1;skip+=int(y[6]==n-64)
    r[n]=dict(tests=count,all_skipped=skip)
print(r);Path('limites_b.json').write_text(json.dumps(r,indent=2))
