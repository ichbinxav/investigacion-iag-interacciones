"""Find modular lower bounds using LP. The independent replay does not solve any LP."""
from hull import *
from pathlib import Path
tag='pkg25_joint'
a=np.array(json.load(open('head_'+tag+'.json'))['choices'])
d=np.load('mass_'+tag+'.npz');Z,H=d['Z'],d['H']
g,k,t=Z.shape;J=np.arange(g)
mask=np.ones((g,k),bool)
records={}
with threadpool_limits(1):
 for i in range(12):
    ids=np.where(mask,np.arange(k),a[:,None])
    z=Z[J[:,None],ids];h=H[J[:,None],ids]
    r=cuts(z,h,np.ones((g,k)),g,a,rounds=40 if not i else 18,witness=True)
    b=r['dual'];c=np.array(b['coefficients'])
    margin=r['lower']+c-c.min(1,keepdims=True)-r['upper']
    discard=mask&(margin>1e-9);assert not discard[J,a].any()
    weights=np.array(b['mix']);keep=weights>0
    assert b['price']==0
    records['w'+str(i)]=weights[keep]
    records['c'+str(i)]=np.stack(b['centers'])[keep]
    records['d'+str(i)]=discard
    mask[discard]=False
    print(i,int(keep.sum()),int(mask.sum()),margin[discard].min() if discard.any() else 0,flush=True)
    if mask.sum()==g or not discard.any():break
np.savez_compressed('witness7.npz',a=a,n=i+1,**records)
