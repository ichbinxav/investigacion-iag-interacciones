"""Interacciones LII. Reproduce the Glasgow 1215 retrospective replay."""
import os,sys,io,zipfile,hashlib,time,csv,re
from collections import defaultdict
import numpy as np
import pandas as pd
from scipy.linalg import hadamard
from scipy.io import loadmat
from skimage.restoration import denoise_tv_chambolle
H=hadamard(256).astype(float)
def scale(x):return (x-x.mean())/x.std(ddof=1)
def load(path):
    assert hashlib.sha256(open(path,'rb').read()).hexdigest()=='468fdf0307093d5b3c56dc36933db032f2eba95dcbc89209daa89996cafccffe'
    cache=defaultdict(dict)
    with zipfile.ZipFile(path) as z:
        ref=scale(loadmat(io.BytesIO(z.read(next(a for a in z.namelist() if a.endswith('ground_truth.mat')))))['ground_truth'])
        for name in sorted(z.namelist()):
            if not name.endswith('.csv'):continue
            v=np.loadtxt(io.BytesIO(z.read(name)),delimiter=',')
            assert v.shape==(512,4)
            i=int(re.search('Fluctuation_Set([0-9]+)',name)[1])
            cache[tuple(v[1:3,3])][i]=v[::2,1:3]-v[1::2,1:3]
    assert len(cache)==99
    return {k:np.stack([v[i] for i in range(1,11)]) for k,v in cache.items()},ref
def recon(z,ii):
    output=[]
    for c in range(2):
        v=z[:,:,c]
        img=np.flipud((H[ii].T@v.mean(0)).reshape(16,16,order='F'))
        sigma=np.sqrt(v.var(0,ddof=1).sum()/len(v))
        output.append(scale(denoise_tv_chambolle(img,weight=.65*sigma)))
    return np.stack(output)
def rmse(est,ref):return np.sqrt(((est-ref)**2).mean((1,2)))
def power(train):
    v=np.array([x.mean(0) for x in train]);v[:,0]=0
    S=(v**2/(v**2).sum(axis=1,keepdims=True)).mean((0,2))
    return np.argsort(-S)[:56]
def ratio(z):
    return min((z.var(0,ddof=1)/len(z)).sum(0)/((z.mean(0)**2).sum(0)+1e-10))
def audit(z):
    # Signed variance of noise minus residual energy in the omitted spectrum.
    v=z.var(0,ddof=1)/len(z)
    d=2*v-z.mean(0)**2
    return d.mean(0)/(d.std(0,ddof=1)/np.sqrt(len(d))+1e-12)
def masks(train,m,seed):
    ii=power(train)
    extra=np.random.default_rng(seed).permutation(np.setdiff1d(np.arange(1,256),ii))[:m]
    return ii,extra
