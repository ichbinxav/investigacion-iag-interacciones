"""Public final interface: exact native ranking + zero/proportional shortcuts.
Call prepare at packaging, open only with verified checkpoint identity.
For other matrices use XVIII's universal.ExactRank (integer fallback).
"""
import numpy as np
from pathlib import Path
from math import gcd
from functools import reduce
from persistente import Index,save_bound,load_bound

def prepare(model,sidecar):
    a=Index(model,1)
    return save_bound(a,sidecar,Path(model.path))

def key(x):
    v=[]
    for a in x:
        n,d=float(a).as_integer_ratio();v.append(n*((1<<149)//d))
    g=reduce(gcd,v,0)
    return tuple(a//g for a in v) if g else None

class Native:
    def __init__(self,path,checkpoint_sha256,*,verify=True,minimum_reads=False):
        self.path=path;self.sha=checkpoint_sha256;self.verify=verify
        self.mode=6 if minimum_reads else 1
        self.index=None;self.last=None;self.answer=None
    def top3(self,x):
        if x.dtype!=np.float32 or x.shape!=(512,) or not np.isfinite(x).all():raise ValueError('finite binary32 x')
        k=key(x)
        if k is None:return [0,1,2]
        if k==self.last:return self.answer.copy()
        if self.index is None:self.index=load_bound(self.path,self.sha,self.mode,verify=self.verify)
        r=self.index.ask(x)[:3].tolist();self.last=k;self.answer=r
        return r.copy()
