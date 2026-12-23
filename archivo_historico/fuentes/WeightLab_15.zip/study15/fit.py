from start import *
from scipy.special import softmax,logsumexp
from scipy.optimize import minimize
prefix='study15/'
def logits():return np.load(prefix+'oldlogits.npy',mmap_mode='r')
def align(A,B):
 def ctr(C):return C-C.mean(0)-C.mean(1)[:,None]+C.mean()
 a,b=ctr(A),ctr(B)
 return (a*b).sum()/(np.linalg.norm(a)*np.linalg.norm(b)+1e-10)
def targets(T,Q):
 eye=np.eye(M,dtype='f')
 p=softmax(T,1)
 # Fisher curvature of softmax pullback, one regularized least-squares solve per token
 fish=[];margin=[]
 for i in range(M):
  u=p[i];mu=Q@u;err=T[i]-Q[i]
  cov=(Q*u)@Q.T-np.outer(mu,mu)
  grad=Q@(u*(err-u@err))
  fish.append(eye[i]+np.linalg.solve(cov+eye*.5,grad))
  top=np.argpartition(-u,8)[:8];top=top[np.argsort(-u[top])]
  A=Q[:,top[0],None]-Q[:,top[1:]]
  rhs=err[top[0]]-err[top[1:]]
  margin.append(eye[i]+A@np.linalg.solve(A.T@A+np.eye(7)*2,rhs))
 # Direct KL, all vocabulary classes, regularize distance from identity
 def fg(flat):
  C=flat.reshape(M,M).astype('f')
  Z=C@Q
  d=logsumexp(Z,axis=1)
  loss=d.sum()-(p*Z).sum()+.15*((C-eye)**2).sum()
  Z-=d[:,None];np.exp(Z,out=Z);Z-=p
  return float(loss),(Z@Q.T+.3*(C-eye)).ravel().astype(float)
 res=minimize(fg,eye.ravel().astype(float),jac=True,method='L-BFGS-B',options=dict(maxiter=14,maxls=10))
 print('KL fit',res.nit,res.message,flush=True)
 return dict(fisher=np.stack(fish),kl=res.x.reshape(M,M),multi=eye,margin=np.stack(margin),sensitivity=res.x.reshape(M,M))
def kernel(inputs,weights):
 return sum(float(w)*(a@a[:M].T) for w,a in zip(weights,inputs) if w)
def coeff(K,C):
 # Affine kernel ridge with unpenalized intercept
 G=K[:M];ctr=G.mean(0);Z=K-K.mean(1)[:,None]-ctr+ctr.mean()
 return C.mean(0)+Z@np.linalg.solve(Z[:M]+.12*np.eye(M),C-C.mean(0))
def features(x):return fp(unit(x)/np.float32(np.sqrt(D)))
def fit():
 z=logits();T=np.array(z[:M]);Q=np.array(z[240:288])
 inputs=[features(old(i)[1]) for i in range(28)]
 Y=np.sqrt(softmax(T,1));G=Y@Y.T
 S=np.array([align(a[:M]@a[:M].T,G) for a in inputs])
 W=softmax(20*S);print('sensitivity',W,flush=True)
 C=targets(T,Q);par={}
 for k,t in C.items():
  w=W if k=='sensitivity' else np.full(28,1/28,dtype='f')
  par[k]=fp(t);par[k+'W']=w
 np.savez(prefix+'fit.npz',**par)
 # development only: temperature fit to GPTQ distribution, fixed before fresh evaluation
 P=softmax(z[M:240],1);opt={}
 for k in C:
  K=kernel(inputs,par[k+'W']);Z=coeff(K,par[k])[M:].astype('f')@Q
  e=(P*Z).sum(1)
  def obj(s):return float((logsumexp(Z*s,1)-s*e).mean())
  grid=[.25,.5,.75,1.,1.25,1.5]
  losses=[obj(s) for s in grid];opt[k]=grid[np.argmin(losses)]
  print(k,losses,flush=True)
 json.dump(opt,open(prefix+'scales.json','w'))
if __name__=='__main__':fit()
