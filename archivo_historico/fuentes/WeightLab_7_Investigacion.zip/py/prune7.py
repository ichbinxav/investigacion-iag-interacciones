"""Restrict a menu with dual reduced costs; recompute envelopes on the restricted faces."""
from hull import *
from pathlib import Path
def run(Z,H,N,cap,choice,rounds=10,verbose=False):
 g,m=N.shape;J=np.arange(g)
 def val(js):return np.mean(np.log(Z[J,js].sum(0))-H[J,js].sum(0))
 js=np.array(choice)
 U=val(js);lower=0.;allowed=np.ones_like(N,dtype=bool);records=[]
 for i in range(rounds):
    # Replacing a forbidden option by that group's incumbent preserves all allowed selections.
    # A true optimum no worse than the incumbent is guaranteed to remain.
    ix=np.where(allowed,np.arange(m),js[:,None])
    z=Z[J[:,None],ix];h=H[J[:,None],ix];n=N[J[:,None],ix]
    opt=cuts(z,h,n,cap,js,rounds=18 if i else 40)
    v=opt['dual']
    if v is None:break
    C=np.asarray(v['coefficients'])+v['price']*n/cap
    margin=C-C.min(1,keepdims=True)
    lower=max(lower,opt['lower'])
    rem=allowed & (opt['lower']+margin>U+1e-9)
    allowed[rem]=False;assert allowed[J,js].all()
    records.append(dict(lb=lower,ub=U,removed=np.argwhere(rem).tolist(),price=v['price'],sizes=allowed.sum(1).tolist(),steps=opt['iterations']))
    if verbose:print(i,U,lower,'remaining',allowed.sum(),flush=True)
    if not rem.any() or allowed.sum()==g:break
 return dict(upper=U,lower=lower,gap=U-lower,history=records)
if __name__=='__main__':
 with threadpool_limits(1):
    for name in sys.argv[1:]:
        data=np.load('menus/1.24.npz');r=json.load(open(name+'_bound.json'))
        out=run(**data,cap=r['cap'],choice=r['choices'],verbose=True)
        json.dump(out,open(name+'_prune.json','w'))
