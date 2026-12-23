from prepare17 import *
from scipy.optimize import minimize
from scipy.special import logsumexp
L=16384
R=len(ids)*24
targets=ids[:,1:].ravel()
soft=np.load('soft.npz');top=soft['top'];P=soft['p'].astype(float)
Q=np.zeros((R,128),'i');Q[:216]=top;Q[216:,0]=targets[216:]
def unit(x):
 return x/np.linalg.norm(x,axis=1,keepdims=True).clip(1e-8)
def keys(l,kind):
 X=np.load('feat%d.npy'%l).astype('f')
 X=unit(X-X[:L].mean(0))
 if kind=='fp':return X[:L],X[L:]
 a=np.abs(X[:L]).max(1,keepdims=True).clip(1e-8)
 b=np.round(X[:L]/a*127).astype('i1')
 return unit(b.astype('f')),X[L:]
def get(l,kind='int8',n=L):
 A,F=keys(l,kind)
 out=[];features=[]
 for j in range(0,R,48):
  c=F[j:j+48]@A[:n].T
  idx=np.argpartition(-c,64,axis=1)[:,:64]
  sim=np.take_along_axis(c,idx,1)
  wt=softmax(sim*24,axis=1);labels=Y[idx]
  pr=(wt[:,:,None]*(labels[:,:,None]==Q[j:j+48,None,:])).sum(1)
  # input statistics depend only on neighbours, never on the queried answer
  conf=(wt*(labels==labels[np.arange(len(wt)),wt.argmax(1)][:,None])).sum(1)
  feat=np.stack([sim.max(1),sim.mean(1),wt.max(1),conf,-(wt*np.log(wt+1e-12)).sum(1)],1)
  out.append(pr);features.append(feat)
 return np.vstack(out),np.vstack(features)
def create_dict(layers):
 DIC={'y':Y.astype('u4')}
 for l in layers:
  X=np.load(f'feat{l}.npy')[:L].astype('f');mu=X.mean(0)
  V=X-mu;B=np.round(127*V/np.abs(V).max(1,keepdims=True).clip(1e-8)).astype('i1')
  DIC[str(l)]=B;DIC['mu'+str(l)]=mu
 np.savez('dict17.npz',**DIC)
def gate(A,X,nonlinear):
 # teacher-supervised mixture of retrieval and the model
 X=X.astype(float);mu=X[:216].mean(0);sd=X[:216].std(0).clip(.01)
 X=(X-mu)/sd
 rng=np.random.default_rng(42)
 if nonlinear:
  W=rng.normal(size=(X.shape[1],40))/np.sqrt(X.shape[1]);X=np.tanh(X@W)
 else:W=np.zeros((0,));X=np.zeros((R,0))
 X=np.column_stack([np.ones(R),X])
 def obj(u):
  a=softmax(X[:216]@u.reshape(X.shape[1],-1),axis=1)
  mix=(a[:,:,None]*A[:216]).sum(1).clip(1e-30)
  val=-(P*np.log(mix)).sum()/len(P)
  da=-(A[:216]*(P/mix)[:,None,:]).sum(2)
  g=X[:216].T@(a*(da-(da*a).sum(1,keepdims=True)))/len(P)
  return val+.002*(u@u),g.ravel()+.004*u
 r=minimize(obj,np.zeros(X.shape[1]*A.shape[1]),method='L-BFGS-B',jac=True,options=dict(maxiter=120))
 print('gate',nonlinear,r.fun,r.nit,r.success,flush=True)
 a=softmax(X@r.x.reshape(X.shape[1],-1),axis=1)
 np.savez('gate%d.npz'%nonlinear,mu=mu,sd=sd,W=W,theta=r.x)
 return (A*a[:,:,None]).sum(1),a
if __name__=='__main__':
 for l in [0,1,3,7,13,20,27]:
  wait('done%d'%l)
  A,X=get(l)
  p=((A[216:,0]+1e-12)>1e-10)
  print(l,'coverage dev',float(p[:48].mean()),'similarity dev',float(X[216:264,0].mean()),flush=True)
  np.savez(f'probe{l}.npz',A=A,X=X)
