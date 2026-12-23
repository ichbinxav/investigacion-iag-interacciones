from motor import *
from sklearn.datasets import load_sample_image
import matplotlib as mpl
import numpy as np
from PIL import Image
from functools import lru_cache
def bits(a):return (a[:,:,0]>128).astype(int).flatten().tolist()
train=bits(load_sample_image('china.jpg'))[:8192]
def fit(method):return min(range(1,17),key=lambda b:run(train,method,b))
def pair(method):return min(itertools.product(range(1,17),repeat=2),key=lambda p:run(train,method,policy=p))
bs=[fit(m) for m in ['dorf','first','split']]
pp=[pair(m) for m in ['first','split']]
print(bs,pp)
# Distribution of the first one among the next 16 bits, by last two bits
counts=[[1]*17 for _ in range(4)]
for i in range(2,len(train)-15):
    counts[2*train[i-2]+train[i-1]][next((j for j in range(16) if train[i+j]),16)]+=1
@lru_cache(None)
def tree(ctx,l,r):
    if l==r:return 0,None
    return min((sum(counts[ctx][l:r+1])+tree(ctx,l,k)[0]+tree(ctx,k+1,r)[0],k) for k in range(l,r))
def alphabet(x):
    y=[0,0];c=0
    while len(y)-2<len(x):
        i=len(y)-2;l=0;r=min(16,len(x)-i);ctx=2*y[-2]+y[-1]
        while l<r:
            k=tree(ctx,l,r)[1];c+=1
            if any(x[i+l:i+k+1]):r=k
            else:l=k+1
        y.extend([0]*l+[1]*(l<min(16,len(x)-i)))
    assert y[2:]==x
    return c
def weighted(x):
    out=[]
    for i in range(0,len(x),4):
        s=sum(b<<j for j,b in enumerate(x[i:i+4]))
        out.extend((s>>j)&1 for j in range(min(4,len(x)-i)))
    assert out==x
    return math.ceil(len(x)/4)
for s in range(16):
    for e in [-.49,0,.49]:
        for bad in range(3):
            for stuck in range(16):
                a=[round(s+e)]*3;a[bad]=stuck
                assert sorted(a)[1]==s
with open('resultados.csv','w') as f:
    w=csv.writer(f);w.writerow('image n positives cert dorf first split XXXV split2 alphabet weighted'.split())
    for name,x in [('flower',bits(load_sample_image('flower.jpg'))),('hopper',bits(np.array(Image.open(Path(mpl.get_data_path())/'sample_data/grace_hopper.jpg'))))]:
        row=[name,len(x),sum(x),lower(x)]+[run(x,m,b) for m,b in zip(['dorf','first','split'],bs)]+[run(x,m,policy=p) for m,p in zip(['first','split'],pp)]+[alphabet(x),weighted(x)]
        print(row);w.writerow(row)
