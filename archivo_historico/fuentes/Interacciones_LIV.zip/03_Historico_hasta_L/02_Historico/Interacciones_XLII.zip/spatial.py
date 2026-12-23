from sklearn.datasets import load_digits
from test42 import sim
import numpy as np
from random import Random
rng=Random(42)
def rect(a,shape,flips):
    q=0;r=2;b=np.zeros_like(a)
    def ask(i,j,h,w):
        nonlocal q,r
        v=int(a[i:i+h,j:j+w].any());c=[0,0]
        while max(c)<=r:
            c[v^(q in flips)]+=1;q+=1
        r-=min(c)
        return int(c[1]>c[0])
    def split(i,j,h,w,known=False):
        if not known and not ask(i,j,h,w):return False
        if h*w==1:b[i,j]=1;return True
        if h>=w:
            u=split(i,j,h//2,w);split(i+h//2,j,h//2,w,not u)
        else:
            u=split(i,j,h,w//2);split(i,j+w//2,h,w//2,not u)
        return True
    h,w=shape
    for i in range(0,8,h):
        for j in range(0,8,w):split(i,j,h,w)
    assert np.array_equal(a,b)
    return q
shapes=[(4,4),(2,8),(8,2),(1,8),(8,1),(2,2),(1,1)]
for sc in ['clean','burst']:
    score=np.zeros(len(shapes));total=np.zeros(len(shapes)+1)
    for a in load_digits().images>8:
        k=score.argmin();v=np.array([rect(a,s,() if sc=='clean' else (0,1)) for s in shapes])
        total+=list(v)+[v[k]];score=.9*score+v
    print(sc,shapes,total)
