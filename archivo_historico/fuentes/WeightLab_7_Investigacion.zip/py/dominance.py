"""Finite equal-byte rate menu. Eliminate a choice only using a contextwise worst-case bound."""
import numpy as np, json,sys,itertools
def robust(Z,H,a,verbose=False):
 g,k,t=Z.shape;idx=np.arange(g)
 def f(v):return (np.log(Z[idx,v].sum(0))-H[idx,v].sum(0)).mean()
 U=f(a);allowed=np.ones((g,k),bool)
 # equal A and H are interchangeable
 for j in range(g):
    for s in range(k):
        if s!=a[j] and np.array_equal(Z[j,s],Z[j,a[j]]) and np.array_equal(H[j,s],H[j,a[j]]):allowed[j,s]=False
 details=[];excluded=0
 for it in range(g*k):
    lo=np.where(allowed[:,:,None],Z,np.inf).min(1)
    hi=np.where(allowed[:,:,None],Z,-np.inf).max(1)
    # sum other minima/maxima directly to avoid cancellation
    base=Z[idx,a]
    L=np.array([lo[idx!=i].sum(0) for i in idx])+base
    R=np.array([hi[idx!=i].sum(0) for i in idx])+base
    delta=Z-base[:,None,:]
    gap=(np.log1p(delta/np.where(delta>=0,R[:,None,:],L[:,None,:]))-H+H[idx,a][:,None,:]).mean(-1)
    rem=allowed&(gap>1e-10)
    lower=U+np.where(allowed,gap,np.inf).min(1).sum()
    assert not rem[idx,a].any()
    details.append(dict(count=int(allowed.sum()),removed=int(rem.sum()),lower=lower,upper=U,
      min_elim=float(gap[rem].min()) if rem.any() else None))
    allowed[rem]=False;excluded+=rem.sum()
    if verbose:print(details[-1],flush=True)
    if not rem.any():break
 remaining=[np.flatnonzero(row).tolist() for row in allowed]
 num=1
 for v in remaining:num*=len(v)
 r=dict(details=details,remaining=remaining,n=num,lower=lower,incumbent=U)
 if num<100000:
    var=[i for i in idx if len(remaining[i])>1];best=U;choice=a.copy()
    for c in itertools.product(*(remaining[i] for i in var)):
        j=a.copy()
        for i,v in zip(var,c):j[i]=v
        x=f(j)
        if x<best:best=x;choice=j
    r.update(optimum=best,choices=choice.tolist(),regret=U-best)
 return r
if __name__=='__main__':
 tag=sys.argv[1]
 a=np.array(json.load(open('head_'+tag+'.json'))['choices'])
 r=robust(**np.load('mass_'+tag+'.npz'),a=a,verbose=True)
 print(r['n'],r.get('optimum'),r.get('regret'),flush=True)
 json.dump(r,open('dom_'+tag+'.json','w'))
