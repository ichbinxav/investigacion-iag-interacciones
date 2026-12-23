"""Synthetic differential acquisition. Seven weights, 47 adaptive rows + 9 fresh checks."""
import os
for label in ['MKL','OPENBLAS','OMP']: os.environ[label+'_NUM_THREADS']='1'
import numpy as np
from math import comb
def upper_risk(m=9,q=7):
    return sum(comb(m,j)*(q-1)**j for j in range(5))/q**m

def proposal(read,rng,groups=19,budget=47):
    A=[];y=[];used=0;sup=[]
    def take(w):
        nonlocal used
        assert np.all((w>=0)&(w<=1)&(np.round(w*6)==w*6))
        while used<budget:
            val=read(w,used);used+=1
            if abs(val)>980:continue
            A.append(w.copy());y.append(val);return val
        raise RuntimeError('exhausted')
    def split(j,T=None,eps=1):
        w=np.zeros(256)
        if T is None:
            w[j]=1
            T=take(w)
        if abs(T)<=eps:return
        if len(j)==1:
            if abs(T)>40:sup.extend(j)
            return
        if 80-eps<=abs(T)<=120+eps:
            g=np.rint(np.linspace(0,6,len(j)))/6
            w[j]=g;M=take(w)
            ix=np.argmin(abs(M-g*T))
            if abs(M-g[ix]*T)<=1+eps*g[ix]:
                sup.append(j[ix]);return
        l,r=np.array_split(j,2)
        w*=0;w[l]=1;t=take(w)
        split(l,t,1);split(r,T-t,eps+1)
    def group(j):
        a,b=np.array_split(j,2)
        w=np.zeros(256);w[a]=1;w[b]=.5
        t=take(w)
        if abs(t)<=1:return
        if 39<=abs(t)<=61 or 79<=abs(t)<=121:
            c,scale=(a,1) if abs(t)>=79 else (b,.5)
            w*=0;g=np.rint(np.linspace(0,6,len(c)))/6;w[c]=g
            # second part can expose collisions with opposite subgroup
            w[b if scale==1 else a]=1
            m=take(w);idx=np.argmin(abs(m-g*t/scale))
            if abs(m-g[idx]*t/scale)<=1+g[idx]/scale:
                sup.append(c[idx]);return
        w*=0;w[b]=1;u=take(w)
        split(a,t-u/2,1.5);split(b,u,1)
    try:
        for j in np.array_split(np.arange(256),groups):group(j)
    except RuntimeError as err:assert str(err)=='exhausted'
    pre=used
    while used<budget:
        try:take(rng.integers(0,2,256))
        except RuntimeError as err:assert str(err)=='exhausted'
    v=np.zeros(256)
    if len(sup):
        B=np.array(A)[:,sup]
        v[sup]=np.linalg.lstsq(B,y,rcond=None)[0]
        v[sup]=np.sign(v[sup])*np.clip(abs(v[sup]),80,120)
    return v,pre

def accept(pred,B,z):
    return bool(np.max(np.abs(B@pred-z))<=5.6)
