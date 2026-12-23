from universal import ExactRank,integer
import numpy as np,json
from pathlib import Path
rng=np.random.default_rng(20261223)
count=accelerated=0
for n in (3,17,64,65,129,257):
    for kind in range(3):
        W=rng.uniform(-.1,.1,(n,512)).astype('f')
        if kind==1:W[::2]=W[0]
        if kind==2:W[1::2]=-W[::2][:n//2];W[-1]=0
        u=rng.uniform(-.03,.03,512).astype('f')
        obj=ExactRank(W,u)
        for x in (np.zeros(512,'f'),np.full(512,1024,'f'),np.full(512,-1024,'f'),
                  rng.uniform(-1024,1024,512).astype('f'),rng.standard_normal(512).astype('f'),u,-u,W[-1],
                  np.full(512,np.nextafter(np.float32(0),np.float32(1)),'f')):
            assert obj.top3(x)==integer.rank(W,x)
            count+=1
            if obj.index is not None:
                try:obj.index.ask(x);accelerated+=1
                except ValueError:pass
for d in (7,512,513):
    W=rng.standard_normal((17,d)).astype('f')*np.float32(1e30)
    x=rng.standard_normal(d).astype('f')*np.float32(1e30)
    assert ExactRank(W).top3(x)==integer.rank(W,x);count+=1
# Entire families can actually be removed for separated distributions.
W=np.zeros((4096,512),'f');W[:64,0]=1;W[64:,0]=-1
u=np.zeros(512,'f');u[0]=1
m=ExactRank(W,u)
out=m.index.ask(u)
assert out[:3].tolist()==[0,1,2] and out[9]==0
r=dict(exact_comparisons=count,accelerated=accelerated,fallback=count-accelerated,synthetic_families=dict(total=len(W)//64-1,metadata_rows=int(out[9]),full_rows=int(out[7])))
Path('adversarial.json').write_text(json.dumps(r,indent=2));print(r)
