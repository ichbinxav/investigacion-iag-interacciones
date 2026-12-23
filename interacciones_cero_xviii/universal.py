"""Conservative interface for arbitrary finite binary32 matrices."""
from pathlib import Path
import numpy as np,importlib.util
p=Path(__file__).resolve().parents[1]/'interacciones_cero_x'/'exact.py'
s=importlib.util.spec_from_file_location('reference_x',p)
integer=importlib.util.module_from_spec(s);s.loader.exec_module(integer)
class ExactRank:
    def __init__(self,W,u=None,*,accelerate=True,temporal=False):
        if W.dtype!=np.float32 or W.ndim!=2 or len(W)<3 or not np.isfinite(W).all():raise ValueError('finite binary32 W')
        self.w=np.array(W,copy=True,order='C');self.w.flags.writeable=False
        self.index=None
        if not accelerate or W.shape[1]!=512 or len(W)<64 or len(W)%16:return
        try:
            if temporal:from temporal import Index
            else:from planos import Index
            self.index=Index(self.w,np.zeros(512,'f') if u is None else u)
        except (ValueError,OSError,np.linalg.LinAlgError):pass
    def top3(self,x):
        if x.dtype!=np.float32 or x.shape!=(self.w.shape[1],) or not np.isfinite(x).all():raise ValueError('finite binary32 x')
        if self.index is not None:
            try:return self.index.ask(x)[:3].tolist()
            except ValueError:pass
        return integer.rank(self.w,x)

def projective_key(x):
    """Primitive signed integer vector. Positive multiples have the same key."""
    from math import gcd
    from functools import reduce
    v=[]
    for a in x:
        n,d=float(a).as_integer_ratio();v.append(n*((1<<149)//d))
    g=reduce(gcd,v,0)
    return tuple(a//g for a in v) if g else None

class LazyExactRank:
    """No training; exact zero/proportional-query shortcuts before building."""
    def __init__(self,W,u=None,*,build_after=0):
        if W.dtype!=np.float32 or W.ndim!=2 or len(W)<3 or not np.isfinite(W).all():raise ValueError('finite binary32 W')
        if not isinstance(build_after,int) or build_after<0:raise ValueError('threshold')
        self.w=np.array(W,copy=True,order='C');self.w.flags.writeable=False
        self.u=u;self.threshold=build_after;self.index=None;self.paid=0;self.last=None;self.answer=None
    def top3(self,x):
        if x.dtype!=np.float32 or x.shape!=(self.w.shape[1],) or not np.isfinite(x).all():raise ValueError('finite binary32 x')
        k=projective_key(x)
        if k is None:return [0,1,2]
        if k==self.last:return self.answer.copy()
        if self.paid<self.threshold:r=integer.rank(self.w,x);self.paid+=1
        else:
            if self.index is None:self.index=ExactRank(self.w,self.u)
            r=self.index.top3(x)
        self.last=k;self.answer=list(r);return list(r)

def investment_threshold(B,d,c):
    """Rent-or-buy threshold for fixed known costs, never a wall-time promise."""
    import math
    if not (np.isfinite([B,d,c]).all() and B>=0 and d>c>=0):raise ValueError('need B>=0 and d>c>=0')
    return math.floor(B/(d-c))
