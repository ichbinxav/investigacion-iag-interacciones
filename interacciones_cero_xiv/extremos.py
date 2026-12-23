from motor import Index
import numpy as np,json
from pathlib import Path
rng=np.random.default_rng(42)
u=np.eye(1,512,dtype='f')[0]
n=4160
w=rng.normal(0,.01,(n,512)).astype('f')
w[:3,0]=1
ix=Index(w,u)
count=skip=0
def neighbors(k):
    t=np.float32(k/32)
    return t,np.nextafter(t,np.float32(-1)),np.nextafter(t,np.float32(1))
for j in range(9):
    for k in range(9):
        for a in neighbors(j):
            for b in neighbors(k):
                x=u.copy();x[ix.perm[1]]=a;x[ix.perm[257]]=b
                assert ix.perm[0]==0
                y=ix.ask(x)
                assert np.array_equal(y[:3],ix.ask(x,True)[:3])
                count+=1;skip+=int(y[6]==n-64)
assert skip>0
result=dict(tests=count,all_skipped=skip)
print(result);Path('extremos.json').write_text(json.dumps(result,indent=2))
