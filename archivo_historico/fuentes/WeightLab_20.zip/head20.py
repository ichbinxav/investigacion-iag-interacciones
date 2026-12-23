from body20 import *
from scipy.special import logsumexp
def chunks():
 for j in range(19):
  a=np.memmap('H'+str(j),'<u2','r').reshape(-1,D)
  for i in range(0,len(a),2048):yield j*8192+i,bf(a[i:i+2048])
def gains(x,y):
 # joint ridge regression on frozen residual increments
 h=np.stack([np.load(f'update20_{l}.npy',mmap_mode='r')[:M].astype('f').ravel() for l in range(28)])
 s=np.sqrt(np.mean(y[:M]**2,axis=1)+1e-10)
 h.reshape(28,M,D)[:]/=s[None,:,None]
 e=((y[:M]-x[:M])/s[:,None]).ravel()
 G=h@h.T
 d=np.linalg.solve(G+np.diag(.5*G.diagonal()+1e-7),h@e)
 d=half(d.clip(-.12,.12))
 out=x.copy()
 for l,g in enumerate(d):out+=np.load(f'update20_{l}.npy').astype('f')*g
 np.save('gains20.npy',d.astype('f2'))
 return out
def kl(a,b):
 return (np.exp(a)*(a-b)).sum()/len(a)
def stats(z):
 return z-logsumexp(z,axis=1,keepdims=True)
def candidate(w,s,alpha=1.):
 return enc(np.ascontiguousarray(w*s/np.float32(alpha)),4,1.35)[0]*np.float32(alpha)/s
def run():
 wait('st20_27.npy')
 x=np.load('st20_27.npy')
 teacher=np.load('teacher20.npy')
 a=raw('model.norm.weight',27)
 base=norm(teacher,a,1e-6)
 last=np.load('/tmp/cal20_27.npy',mmap_mode='r')
 u=np.zeros(D)
 for j in range(0,len(last),1024):
  t=norm(last[j:j+1024],a,1e-6)
  u+=np.einsum('ij,ij->j',t,t)
 ss=scale(np.sqrt(u/len(last)).astype('f'))
 short=scale(rms(base[:M]));np.savez('heads20.npz',full=ss,short=short)
 X=norm(np.stack([x[0],x[1],x[2],x[2],x[2],gains(x[2],teacher),x[2]]),a,1e-6)
 Z=np.empty((2,M,152064),'f')
 for i,w in chunks():
  Z[0,:,i:i+len(w)]=mm(base[:M],w)
  Z[1,:,i:i+len(w)]=mm(X[4,:M],candidate(w,ss))
 teacherP=stats(Z[0]);old=stats(Z[1]);before=kl(teacherP,old)
 P=len(targets)-M;tgt=targets[M:]
 F=np.array([.4,.55,.7,.85,1.,1.15,1.3],dtype='f')
 den=np.full((7,len(F),P),-np.inf);true=np.full((7,P),np.nan)
 mx=np.full((7,P),-np.inf);pred=mx.copy()
 choice=np.zeros(152064,'u1');bound=0
 for start,w in chunks():
  sl=slice(start,start+len(w));b=tc20(w,4);q=candidate(w,ss)
  best=q.copy();cost=np.zeros(len(w));p=np.exp(teacherP[:,sl]);r=np.exp(old[:,sl])
  for code,alpha in enumerate([.91,1.10],1):
   alt=candidate(w,ss,alpha);diff=mm(X[4,:M],alt)-Z[1,:,sl]
   score=(r*np.expm1(diff)-p*diff).sum(0)
   take=score<cost;cost[take]=score[take];best[take]=alt[take];choice[sl][take]=code
  bound+=cost.sum()/M
  Z[1,:,sl]=mm(X[4,:M],best)
  z=np.concatenate([mm(X[:3,M:].reshape(-1,D),b).reshape(3,P,-1),mm(X[3,M:],candidate(w,short))[None],mm(X[4:6,M:].reshape(-1,D),q).reshape(2,P,-1),mm(X[6,M:],best)[None]])
  mask=(tgt>=start)&(tgt<start+len(w));true[:,mask]=z[:,mask,tgt[mask]-start]
  m=z.max(2);pred=np.where(m>mx,z.argmax(2)+start,pred);mx=np.maximum(mx,m)
  for j,f in enumerate(F):den[:,j]=np.logaddexp(den[:,j],logsumexp(z*f,2))
  if start%8192==0:print(start,flush=True)
 loss=den-true[:,None,:]*F[None,:,None]
 after=kl(teacherP,stats(Z[1]))
 print('KL before/after/difference/bound',before,after,after-before,bound,np.bincount(choice),flush=True)
 assert np.isfinite(loss).all() and after-before<=bound+1e-4
 np.savez('scores20.npz',loss=loss,pred=pred,factor=F,seq=seq,choice=choice,before=before,after=after,bound=bound)
if __name__=='__main__':run()
