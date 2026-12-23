import numpy as np
from scipy.linalg import cho_factor,cho_solve,eigh,qr
def factor(X,Y,nc,nd,rmax,l):
 # ridge reduced rank. Normalize coordinates using calibration only.
 # select strength on separate development windows, never test.
 A=X.reshape(-1,X.shape[-1]);B=Y.reshape(A.shape)
 ac=A[:nc];bc=B[:nc]
 mu=ac.mean(0);sd=np.sqrt(((ac-mu)**2).mean(0)).clip(.001)
 tar=np.sqrt((bc**2).mean(0)).clip(.001)
 err=(bc-ac)/tar
 shift=err.mean(0);err-=shift
 c=(ac-mu)/sd
 d=(A[nc:nc+nd]-mu)/sd
 goal=(B[nc:nc+nd]-A[nc:nc+nd])/tar
 best=(float((goal**2).mean()),None,0,0.)
 if rmax==0:return A.reshape(X.shape),best
 H=c.T@c;XY=c.T@err
 rg=np.random.default_rng(815+l)
 # randomized projection of ridge fitted values; exact LS in chosen subspace
 for ridge in [1.0]:
  h=H.copy();h.flat[::len(h)+1]+=ridge*nc
  fac=cho_factor(h,lower=True,check_finite=False)
  R=cho_solve(fac,XY,check_finite=False)
  s=rg.standard_normal((R.shape[1],min(rmax+24,R.shape[1])),dtype='f')
  Q=qr((c@R)@s,mode='economic',check_finite=False)[0]
  # SVD of sketched fitted matrix
  Z=Q.T@(c@R);_,U=eigh(Z@Z.T,subset_by_index=[len(Z)-rmax,len(Z)-1]);V=(U[:,::-1].T@Z);V/=np.linalg.norm(V,axis=1,keepdims=True).clip(1e-8)
  del R,h,Q
  for r in sorted(set([min(32,rmax),min(64,rmax),rmax])):
   v=V[:r];u=cho_solve(fac,XY@v.T,check_finite=False)
   # Fold normalization into stored factors.
   u=(u/sd[:,None]).astype('f2');v=(v*tar[None,:]).astype('f2')
   b=(shift*tar-(mu@u.astype('f'))@v.astype('f')).astype('f2')
   dv=(A[nc:nc+nd]@u.astype('f')@v.astype('f')+b.astype('f'))/tar
   for alpha in [.25,.5,.75,1.]:
    q=float(((goal-alpha*dv)**2).mean())
    if q<best[0]:best=(q,(u,v,b),r,alpha)
 if best[1] is None:return A.reshape(X.shape),best
 u,v,b=best[1];alpha=np.float32(best[3])
 v=(v.astype('f')*alpha).astype('f2');b=(b.astype('f')*alpha).astype('f2')
 best=(best[0],(u,v,b),best[2],best[3])
 return (A+A@u.astype('f')@v.astype('f')+b.astype('f')).reshape(X.shape),best
