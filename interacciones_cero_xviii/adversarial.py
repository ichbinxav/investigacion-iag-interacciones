import numpy as np,json,importlib.util
from pathlib import Path
from planos import Index
from temporal import Index as Temporal
from gemv import Index as Gemv
p=Path(__file__).resolve().parents[1]/'interacciones_cero_x'/'exact.py'
s=importlib.util.spec_from_file_location('reference_x',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
rng=np.random.default_rng(20261223)
count=0;rotated=0;gemv=0;temporal=0
for n in (64,80,144,256):
    for typ in range(3):
        W=rng.uniform(-.1,.1,(n,512)).astype('f')
        if typ==1:W[::2]=W[0]
        if typ==2:W[1::2]=-W[::2];W[-1]=0
        u=rng.uniform(-.01,.01,512).astype('f')
        a=Index(W,u);b=Temporal(W,u);c=Gemv(W)
        for x in (np.zeros(512,'f'),np.full(512,1024,'f'),np.full(512,-1024,'f'),
                  rng.uniform(-1024,1024,512).astype('f'),rng.standard_normal(512).astype('f'),
                  u,-u,W[-1],np.full(512,np.nextafter(np.float32(0),np.float32(1)),'f')):
            ref=m.rank(W,x)
            for mode in (0,1):
                assert a.ask(x,mode)[:3].tolist()==ref;count+=1
            assert b.ask(x)[:3].tolist()==ref;temporal+=1
            assert c.ask(x)[:3].tolist()==ref;gemv+=1
        # rotation domain test with ordinary states (no restriction at boundary)
        d=Index(W,u,rotate=True)
        for x in (np.zeros(512,'f'),rng.standard_normal(512).astype('f'),W[-1]):
            assert d.ask(x)[:3].tolist()==m.rank(W,x);rotated+=1
# Families can be rejected without a single member inspection.
W=np.zeros((4096,512),'f');W[:64,0]=1;W[64:,0]=-1
u=np.zeros(512,'f');u[0]=1
a=Index(W,u);out=a.ask(u);assert out[:3].tolist()==[0,1,2] and out[8]==0
# Real proof of cross-query transport, not a learned predictor.
W[64:,0]=.5;W[64:,2]=1;W[64::2,2]=-1
x=u.copy();x[3]=1
b=Temporal(W,u);one=b.ask(x);two=b.ask(x)
assert one[:3].tolist()==two[:3].tolist()==[0,1,2] and two[11]>0
# A change of sign must invalidate the transport and still return exact result.
assert b.ask(-x)[:3].tolist()==m.rank(W,-x)
r=dict(planos=count,rotated=rotated,gemv=gemv,temporal=temporal,synthetic_families=dict(total=63,metadata_rows=int(out[8]),full_rows=int(out[6])),synthetic_reuse=dict(first=one.tolist(),second=two.tolist()))
Path('adversarial.json').write_text(json.dumps(r,indent=2));print(r)
from universal import LazyExactRank,investment_threshold
small=rng.uniform(-1,1,(23,7)).astype('f')
lazy=LazyExactRank(small);x=np.arange(7,dtype='f')
assert lazy.top3(np.zeros(7,'f'))==[0,1,2] and lazy.index is None
assert lazy.top3(x)==m.rank(small,x) and lazy.top3(2*x)==m.rank(small,x)
assert lazy.top3(-x)==m.rank(small,-x)
assert investment_threshold(10,4,2)==5
r['lazy_proportional_and_threshold']=True
Path('adversarial.json').write_text(json.dumps(r,indent=2))
