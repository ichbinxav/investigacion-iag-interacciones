"""One-switch bounds for the exact global log normalizer at fixed hidden states."""
import numpy as np,json,sys
def restrict(Z,H,a,verbose=False,cap=None,N=None):
 g,k,t=Z.shape;J=np.arange(g)
 A=Z[J,a];total=A.sum(0)
 D=(Z-A[:,None,:])/total
 P=(H-H[J,a][:,None,:]).mean(-1)
 U=(np.log(total)-H[J,a].sum(0)).mean()
 active=np.ones((g,k),bool);log=[]
 masks=(np.arange(g)[:,None]!=np.arange(g))
 if N is None:N=np.zeros_like(P)
 assert N[J,a].sum() <= (cap if cap else 0)
 for it in range(g*k):
    lo=np.where(active[:,:,None],D,np.inf).min(1)
    hi=np.where(active[:,:,None],D,-np.inf).max(1)
    L=masks.astype(float)@lo;R=masks.astype(float)@hi
    j,s=np.where(active & (np.arange(k)!=a[:,None]) & (N>=N[J,a,None]))
    if len(j)==0:break
    z=D[j,s];l=L[j];r=R[j]
    # log(1 + z/(1+x)). Positive z gives convexity, negative z gives concavity.
    left=np.log1p(z/(1+l));right=np.log1p(z/(1+r))
    sec=(right-left)/np.maximum(r-l,1e-300)
    # Affine lower at x=0 on the positive half; secant on negative.
    c=np.where(z>=0,np.log1p(z),left-l*sec)
    m=np.where(z>=0,-z/(1+z),sec)
    co=(m@D.reshape(g*k,t).T/t).reshape(len(j),g,k)
    co[np.arange(len(j)),j,:]=0
    bound=c.mean(1)-P[j,s]+np.where(active,co,np.inf).min(-1).sum(-1)
    box=np.minimum(left,right).mean(1)-P[j,s]
    best=np.maximum(box,bound)
    rem=best>1e-10
    log.append([int(active.sum()),int(rem.sum()),int((box>1e-10).sum()),float(best[rem].min()) if rem.any() else None])
    if verbose:print(log[-1],flush=True)
    if not rem.any():break
    active[j[rem],s[rem]]=False
 return dict(incumbent=U,trace=log,remaining=[np.flatnonzero(row).tolist() for row in active])
if __name__=='__main__':
 tag=sys.argv[1]
 a=np.array(json.load(open('head_'+tag+'.json'))['choices'])
 r=restrict(**np.load('mass_'+tag+'.npz'),a=a,verbose=True)
 json.dump(r,open('tangent_'+tag+'.json','w'))
