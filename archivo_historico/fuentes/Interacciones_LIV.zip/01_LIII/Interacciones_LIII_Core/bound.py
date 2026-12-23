"""One-sided residual budgets. A controller sees pilot count and audit data only."""
import numpy as np
from scipy.stats import beta
from math import comb
def certify(s,m,n,eps,alpha,*,update=True,f=0):
    """s=array with final axis equal to audit size. First m coefficients protected.
       An arbitrary number of objects can be batched. alpha PER OBJECT per look."""
    s=np.asarray(s,float)
    r=s.shape[-1];d=n-m
    if not (0<alpha<1 and 0<=m<n and 0<=eps and 0<=2*f<r<d):raise ValueError()
    if f and update:raise ValueError('damaged audit rows may not be fused')
    if not np.isfinite(s).all():raise ValueError('invalid data')
    t=r-2*f
    # r-f smallest observed, at least t uncorrupted. Union over all t subsets.
    b=beta.ppf(alpha/comb(r,t),t/2,(d-t)/2)
    if not (0<b<1):raise ArithmeticError('abstain')
    norm=np.linalg.norm(np.sort(abs(s),axis=-1)[...,:r-f] if f else s,axis=-1)
    scale=(1-b)/b if update else 1/b
    return np.sqrt(((m+(r if update else 0))*eps**2+scale*(norm+np.sqrt(t)*eps)**2)/n)
def first_ok(uppers,stages,n,r,tol):
    ok=uppers<=tol
    j=np.where(ok.any(1),ok.argmax(1),len(stages))
    return j,np.append(stages,n)[j]+r*np.minimum(j+1,len(stages))
