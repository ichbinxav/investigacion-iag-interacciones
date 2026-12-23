from codec import *
from model import metrics
from scipy.special import softmax
dev=np.load('s/dev.npy')[:4];test=np.load('s/test.npy')[:16]
src=Reader('s','comp')
X=forward(src,np.vstack([dev,test]))
d=X.shape[1];L=dev.shape[1];H=X[:len(dev)*L].reshape(len(dev),L,d)[:,:-1].reshape(-1,d)
y=dev[:,1:].ravel()
def step(source,X,y):
 # stable moments and convex Newton proposal
 N=len(y);M=np.full(N,-np.inf);S=np.zeros((3,N));truth=np.zeros(N)
 for i in range(0,source.cfg['vocab_size'],8192):
  w=source.emb(slice(i,i+8192));z=X@w.T;ix=np.where((y>=i)&(y<i+len(w)))[0];truth[ix]=z[ix,y[ix]-i]
  u=np.maximum(M,z.max(1));S*=np.exp(M-u)
  a=np.exp(z-u[:,None]);S[0]+=a.sum(1);S[1]+=(a*z).sum(1);S[2]+=(a*z*z).sum(1);M=u
 g=np.mean(S[1]/S[0]-truth);F=np.mean(S[2]/S[0]-(S[1]/S[0])**2)
 return g,F
g,f=step(src,H,y);t=np.float32(np.clip(1-g/f,.5,1.5))
print('slope curvature scale',g,f,t,flush=True)
np.array([t]).tofile('scale.bin')
for k,t0 in [('base',1),('fisher',t)]:
 r=metrics(src,test,X[len(dev)*L:]*t0);print(k,r['ppl'],r['acc'],flush=True);json.dump(r,open(k+'.json','w'))
s=Reader('s','fb');r=metrics(s,test,forward(s,test))
print('fb',r['ppl'],r['acc'],flush=True);json.dump(r,open('fb.json','w'))
