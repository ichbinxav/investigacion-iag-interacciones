from scipy.special import softmax
from sealed import *
from model import Model
def features(z):
 p=np.exp(z);H=-(z*p).sum(1)
 # intercept, entropy, peak, probability assigned outside 4096 most frequent by internal ordering, surprisal spread
 return np.stack([np.ones(len(z)),(H-5.)/3.,p.max(1)*2-0.5,p[:,4096:].sum(1)*3-0.5,(((z+H[:,None])**2*p).sum(1)-8)/8],1)
def base(m,X,W):
 z=X@W.T;z*=1+m.groups[:,0];z+=m.groups[:,1]
 z-=logsumexp(z,1,keepdims=True)
 z+=(z+9)*m.token[:,0]+m.token[:,1]
 z-=logsumexp(z,1,keepdims=True)
 return z
def train():
 m=Sealed();s=Model(70,'safe')
 Y=s.hidden(np.load('dev.npy'));X=np.load('devStates.npy')
 R=np.vstack([w for i,w in s.stream(K)])[np.argsort(m.mapping)]
 W=np.vstack([w for i,w in m.stream(K)])
 Z=np.empty((len(X),50304),'f');U=np.empty((len(X),5));target=np.empty(len(X))
 for j in range(0,len(X),64):
  sl=slice(j,j+64);Z[sl]=base(m,X[sl],W);U[sl]=features(Z[sl])
 del W
 for j in range(0,len(X),128):
  sl=slice(j,j+128);p=softmax(Y[sl]@R.T,axis=1);target[sl]=(p*Z[sl]).sum(1)
 center=np.r_[np.fromfile('scale.fix','<f4'),np.zeros(4)]
 t=center.copy()
 for step in range(5):
  G=[];F=[]
  for j in range(0,len(X),128):
   sl=slice(j,j+128);z=Z[sl];p=softmax(z*(U[sl]@t).astype('f')[:,None],axis=1)
   a=(p*z).sum(1);G.extend(a-target[sl]);F.extend((p*(z-a[:,None])**2).sum(1))
  reg=np.diag([0,200,200,200,200])
  t-=np.linalg.solve(U.T@(U*np.array(F)[:,None])+reg,U.T@G+reg@(t-center))
 print('coefficients',t,flush=True)
 t.astype('<f4').tofile('adaptive.fix')
if __name__=='__main__':train()
