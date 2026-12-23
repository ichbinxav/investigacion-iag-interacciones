from inference import *
from model import Model
from scipy.special import softmax
from scipy.optimize import brentq
m=Candidate();s=Model(70,'safe')
# frozen scalar chosen using teacher on development only
ids=np.load('dev.npy')
X=np.load('devStates.npy');Y=s.hidden(ids)
W=np.vstack([w for i,w in m.stream(K)])
R=np.vstack([w for i,w in s.stream(K)])[np.argsort(m.mapping)]
def get(H):
 z=H@W.T;z*=1+m.groups[:,0];z+=m.groups[:,1]
 z-=logsumexp(z,1,keepdims=True)
 z+=(z+9)*m.token[:,0]+m.token[:,1]
 return z
z=np.array(get(X),order='C',dtype='f')
v=0.
for i in range(0,len(ids)*128,128):
 p=softmax(Y[i:i+128]@R.T,axis=1);v+=np.sum(p*z[i:i+128],dtype=float)
def grad(t):
 val=0.
 for i in range(0,len(z),128):
  a=z[i:i+128];val+=np.sum(softmax(np.float32(t)*a,axis=1)*a,dtype=float)
 return (val-v)/len(z)
t=brentq(grad,.7,1.3,xtol=1e-5)
np.array([t],'<f4').tofile('scale.fix');print(grad(1),t,grad(t),flush=True)
