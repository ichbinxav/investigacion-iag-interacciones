"""Verifica el índice incluyendo los descartes frente a enteros independientes."""
import numpy as np,heapq,json
from motor import Index
from pathlib import Path
rng=np.random.default_rng(42)
def integer(x):
    p,d=float(x).as_integer_ratio()
    return p<<(150-d.bit_length())
def exact(W,x):
    v=[integer(a) for a in x]
    def key(i):return sum(integer(a)*b for a,b in zip(W[i],v)),-i
    return heapq.nlargest(3,range(len(W)),key=key)
def random_finite(shape):
    a=rng.integers(0,2**32,shape,dtype='u4')
    a[a&0x7f800000==0x7f800000]=1
    return a.view('f')
N=160;D=512;M=np.finfo('f').max;s=np.float32(1e-45)
def cases():
    for _ in range(20):
        w=random_finite((N,D));x=random_finite(D)
        yield w,x
        yield w,np.full(D,s,'f')
        yield np.clip(w,-1,1),x
    for _ in range(30):
        W=rng.normal(size=(N,D)).astype('f')
        x=rng.normal(size=D).astype('f')
        W[:64]*=20
        yield W,x
        W[70:80]=W[0]
        x=W[0].copy()
        W[75,0]=np.nextafter(W[0,0],np.copysign(np.float32(np.inf),x[0]))
        yield W,x
    for sign in [1,-1]:
        w=np.zeros((N,D),'f');w[:,0]=M;w[:,1]=-M
        w[135:138,2]=sign*s
        x=np.zeros(D,'f');x[:2]=M;x[2]=s
        yield w,x
        yield np.full_like(w,M),np.full(D,sign*M,'f')
        yield w,np.zeros_like(x)
stats=dict(tests=0,comparisons_exact=0,rows=0,block_skips=0,full=0)
for i,(W,x) in enumerate(cases()):
    d=rng.uniform(-1,1,D).astype('f') if i%2 else np.zeros(D,'f')
    p=Index(W,d)
    ref=exact(W,x)
    for count in (1,7,8):
        X=np.stack([x if j%2==0 else -x for j in range(count)])
        a,c=p.ask(X)
        assert all(list(row[:3])==ref for row in a[::2])
        if count==7:neg=exact(W,-x)
        if count>1:assert all(list(row[:3])==neg for row in a[1::2])
        stats['tests']+=count;stats['rows']+=count*N
        stats['comparisons_exact']+=int(a[:,3].sum())
        stats['block_skips']+=int((N-64)*count-c[2]);stats['full']+=int(c[0])
print(stats);Path('adversarial.json').write_text(json.dumps(stats,indent=2))
