"""Directed-rounding certificate for the exact binary64 Z,H tables. No LP or log library used."""
import numpy as np,ctypes as ct,subprocess,json
from fractions import Fraction
from pathlib import Path
src='mass_pkg25_joint.npz';witness='witness7.npz'
# bound log 2 by exact rationals with a geometric tail
x=Fraction(1,3)
b=2*sum(x**i/i for i in range(1,40,2))
assert Fraction(0.693147180559944)<b and b+2*x**41/(41*(1-x*x))<Fraction(0.693147180559947)
subprocess.run('g++ -std=c++17 -O2 -fno-fast-math -frounding-math -ffp-contract=off -fPIC -shared certificate.cc -o certificate.so'.split(),check=True)
f=ct.CDLL('./certificate.so').check;f.argtypes=[ct.c_void_p]*6+[ct.c_int]+[ct.c_void_p]*2
d=np.load(src,allow_pickle=False);r=np.load(witness,allow_pickle=False)
Z,H=d['Z'],d['H'];g,k,t=Z.shape
assert Z.shape==H.shape==(50,8,1536) and Z.dtype==H.dtype==np.dtype('d')
a=r['a'].astype('i');assert a.shape==(g,) and (a>=0).all() and (a<k).all()
assert a.tolist()==json.load(open('head_pkg25_joint.json'))['choices']
mask=np.ones((g,k),bool);I=np.arange(g)
summary=[]
for i in range(int(r['n'])):
 w=r['w'+str(i)];c=r['c'+str(i)];drop=r['d'+str(i)]
 assert w.ndim==1 and w.dtype==np.dtype('d') and w.size>0
 assert c.shape==(len(w),g,k) and drop.dtype==bool and drop.shape==(g,k)
 assert np.all(~drop|mask) and not drop[I,a].any() and drop.any()
 ids=np.where(mask,np.arange(k),a[:,None])
 z,h=[np.ascontiguousarray(x[I[:,None],ids].transpose(2,0,1)) for x in (Z,H)]
 order=np.argsort(z,-1,kind='stable').astype('i')
 seq=np.empty((len(w),t,g*(k-1)),'i')
 for j,X in enumerate(c):
    values=np.maximum(X[I[None,:,None],order],0)
    weights=np.cumsum(values[:,:,::-1],2)[:,:,::-1][:,:,1:].reshape(t,-1)
    seq[j]=np.argsort(-weights,axis=1,kind='stable')
 ds=drop.astype('i')
 out=np.zeros((g,k),'d')
 arrays=[np.ascontiguousarray(y) for y in (z,h,a,order,seq,w,ds,out)]
 assert arrays[-1] is out
 p=[x.ctypes.data for x in arrays]
 rc=f(*p[:6],len(w),*p[6:]);assert rc==0,(i,rc,out[drop].min())
 mask[drop]=False
 summary.append(dict(round=i+1,cuts=len(w),remaining=int(mask.sum()),removed=int(drop.sum()),min_raw_directed_margin=float(out[drop].min())))
 print(summary[-1],flush=True)
assert mask.sum()==g and mask[I,a].all()
print('verified all',g*(k-1),'strict exclusions for the fixed tables',flush=True)
json.dump(summary,open('certificate.json','w'),indent=2)
