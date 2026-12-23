"""Cross-fitted gains for local and propagated logit errors, using sample Grams."""
import numpy as np
from scipy import linalg as la
from pathlib import Path
import json,time,sys
def factors(X,G,rank):
 # Unscaled X. For Y with YY'=G form W=UBY without a vocabulary-sized SVD.
 K=X@X.T
 lam=.25*np.trace(K)/len(K)
 vals,P=la.eigh(K,check_finite=False)
 a=vals.clip(0)
 J=(P*np.sqrt(a/(a+lam)))@P.T
 h,F=la.eigh(J@G@J,subset_by_index=[len(X)-rank,len(X)-1],check_finite=False)
 B=(F.T@J)/np.sqrt(h.clip(1e-10))[:,None]
 U=X.T@(P@((P.T@(G@B.T))/(a+lam)[:,None]))
 return U,B
def folds(X,G0,G1,G01,r,t):
 # Six folds; G01=A D', never symmetrize this cross term on its own.
 GR=G0+G1+G01+G01.T
 z=[];m=[]
 for start in range(0,len(X),t):
  o=np.arange(start,start+t)
  i=np.setdiff1d(np.arange(len(X)),o)
  ii=np.ix_(i,i);io=np.ix_(i,o)
  def pred(G,rk):
   u,b=factors(X[i],G[ii],rk)
   return X[o]@u@b
  A=pred(G0,r);D=pred(G1,r);S=pred(GR,2*r)
  E=np.trace(GR[np.ix_(o,o)])
  def dot(P,G,Q):return ((P@G[ii])*Q).sum()
  z.append([E,dot(A,G0,A),dot(A,G01,D),dot(D,G1,D),np.sum(A*(G0+G01)[io].T),np.sum(D*(G01.T+G1)[io].T)])
  m.append([E,dot(S,GR,S),0.,0.,np.sum(S*GR[io].T),0.])
 return np.array(z),np.array(m)
def choose(z):
 grid=np.arange(49)/32
 a,b=np.array(np.meshgrid(grid,grid,indexing='ij')).reshape(2,-1)
 dif=np.stack((a*a,2*a*b,b*b,-2*a,-2*b),axis=1)@z[:,1:].T
 ok=(dif<=0).all(1)
 k=np.argmin(np.where(ok,dif.sum(1),float('inf')))
 return dict(gains=[float(a[k]),float(b[k])],per_fold=(dif[k]/z[:,0]).tolist(),test_count=int(ok.sum()),sum_change=float(dif[k].sum()/z[:,0].sum()))
def balance(u,v):
 g=np.sqrt(np.linalg.norm(v,axis=1).clip(1e-12)/np.linalg.norm(u,axis=0).clip(1e-12))
 a=(u*g).astype('<f2');b=(v/g[:,None]).astype('<f2')
 assert np.isfinite(a).all() and np.isfinite(b).all()
 return a,b
def heads():
 from vocab import src,out,e8,D
 for j in range(19):
  h=np.memmap(src/f'H{j}','<f2','r').reshape(-1,D).astype('f')
  q=e8.recover((out/f'H{j}.e8').read_bytes(),h.shape)
  yield j*8192,h,q
def gram(T,X):
 # accumulate 3 Grams and remove row means so that logits have no arbitrary offsets.
 n=len(X)
 G0,G1,G01=[np.zeros((n,n),'d') for _ in range(3)]
 s0,s1=np.zeros((2,n),'d')
 dT=T-X
 count=0
 for o,W,Q in heads():
  A=X@(W-Q).T;D=dT@W.T
  s0+=A.sum(1,dtype='d');s1+=D.sum(1,dtype='d')
  G0+=A@A.T;G1+=D@D.T;G01+=A@D.T
  count+=len(W)
 for g,s,t in [(G0,s0,s0),(G1,s1,s1),(G01,s0,s1)]:g-=np.outer(s,t)/count
 return G0,G1,G01
def apply(x,f,sl):
 u,v,g=f
 return ((x@u)*g)@v[:,sl]
def load(path):
 with np.load(path) as a:return [a[k].astype('f') for k in ('u','v','gain')]
def train():
 from vocab import out,D,V
 from blocks import M,T,norm
 from package import CAP,modelsize
 with np.load(out/'state.npz') as z:
  assert int(z['l'])==27
  t,x=z['x'][[0,2],:M]
 w=np.load(out/'tiny.npz')['model.norm.weight'].astype('f')
 t,x=norm(t,w,1e-6),norm(x,w,1e-6)
 r=min(32,(CAP-modelsize('acc')-200000)//(4*(D+V)))
 print('rank',r,'x2',flush=True)
 assert r>0
 G0,G1,G01=gram(t,x)
 GR=G0+G1+G01+G01.T
 a=x.astype('d')
 sep,single=folds(a,G0,G1,G01,r,T)
 c=choose(sep);d=choose(single)
 print('gains',c,d,flush=True)
 u0,b0=factors(a,G0,r);u1,b1=factors(a,G1,r);ut,bt=factors(a,GR,2*r)
 # B times centered error, using associativity. Center in FP64.
 v0,v1,vt=(np.empty((k,V),'f') for k in (r,r,2*r))
 for o,W,Q in heads():
  sl=slice(o,o+len(W))
  v0[:,sl]=(b0@a).astype('f')@(W-Q).T
  v1[:,sl]=(b1@(t-x)).astype('f')@W.T
  vt[:,sl]=(bt@t).astype('f')@W.T-(bt@a).astype('f')@Q.T
 for v in [v0,v1,vt]:v-=v.mean(1,keepdims=True,dtype='d')
 for p,u,v,g in [('output.npz',np.c_[u0,u1],np.vstack([v0,v1]),np.repeat(c['gains'],r)),('direct.npz',ut,vt,np.full(2*r,d['gains'][0]))]:
  h,k=balance(u,v)
  np.savez(out/p,u=h,v=k,gain=g.astype('<f4'))
  assert modelsize('acc')+(out/p).stat().st_size<=CAP
 trace=[float(np.trace(g)) for g in (G0,G1,G01,GR)]
 json.dump(dict(rank_per_branch=r,separate=c,direct=d,quadratics=sep.tolist(),direct_quadratics=single.tolist(),traces=trace),open('gains.json','w'),indent=2)
def test():
 rng=np.random.default_rng(20261220)
 n,d,v,t,r=60,19,40,10,5
 X=rng.normal(size=(n,d));A=X@rng.normal(size=(d,v));D=-.7*A+rng.normal(size=(n,v))
 G0,G1,G01=A@A.T,D@D.T,A@D.T
 z,s=folds(X,G0,G1,G01,r,t)
 for coef,direct in [(z,False),(s,True)]:
  c=choose(coef);p,q=c['gains']
  for k,o in enumerate(np.split(np.arange(n),n//t)):
   i=np.setdiff1d(np.arange(n),o)
   def predictor(R,m):
    K=X[i].T@X[i]+.25*np.sum(X[i]**2)/len(i)*np.eye(d)
    L=np.linalg.cholesky(K)
    H=np.linalg.solve(L,X[i].T@R[i])
    U,S,V=np.linalg.svd(H,full_matrices=False)
    return X[o]@np.linalg.solve(L.T,(U[:,:m]*S[:m])@V[:m])
   E=A[o]+D[o]
   R=p*predictor(A+D,2*r) if direct else p*predictor(A,r)+q*predictor(D,r)
   delta=np.sum((E-R)**2)/np.sum(E**2)-1
   assert abs(delta-c['per_fold'][k])<1e-9 and delta<1e-12
  print('test of dual output estimator OK, direct',direct,c)
if __name__=='__main__':
 if '--test' in sys.argv:test()
 else:train()
