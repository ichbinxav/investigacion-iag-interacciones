import os
for v in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[v]='2'
import numpy as np,time,itertools,json
from sklearn.linear_model import Ridge
def params(F):
 d=np.ptp(F,axis=(1,2))
 l=np.ptp(F,axis=2).max(1);r=np.ptp(F,axis=1).max(1)
 return d,d-np.minimum(l,r),l<=r
def solve(F,t):
 d,a,left=params(F);b=d-a;need=d.sum()-t
 c=np.flatnonzero(a>=b);h=np.flatnonzero(a<b)
 v=np.stack((a[c],b[c]),1).ravel()
 order=np.argsort(-v,kind='stable');P=np.r_[0,v[order].cumsum()]
 h=h[np.argsort(-d[h])];Q=np.r_[0,d[h].cumsum()]
 H=np.empty(2*len(h)+1,dtype='i8');H[::2]=Q
 if len(h):
  H[1::2]=np.maximum(Q[:-1]+np.maximum.accumulate(a[h][::-1])[::-1],Q[1:]+np.maximum.accumulate(-b[h]))
 ix=np.searchsorted(P,need-H)
 costs=ix+np.arange(len(H));costs[ix==len(P)]=2*len(F)+1
 j=costs.argmin();q=j//2;u=np.zeros(len(d),dtype=int)
 u[c]=np.bincount(order[:ix[j]]//2,minlength=len(c))
 u[h[:q]]=2
 if j%2:
  z=q+np.argmax(a[h[q:]])
  if H[j]==Q[q]+a[h[z]]:u[h[z]]=1
  else:u[h[q]]=2;u[h[np.argmin(b[h[:q+1]])]]=1
 assert u.sum()==costs[j] and np.where(u==2,0,np.where(u==1,b,d)).sum()<=t
 return u,left
def reach(F,u,left):
 lo=F.min((1,2));hi=F.max((1,2))
 return np.where(u==2,0,np.where(u==1,params(F)[0]-params(F)[1],hi-lo)).sum()
def test():
 rng=np.random.default_rng(16)
 for i in range(500):
  n=1+i%6;F=rng.integers(-20,21,(n,2,2));d,a,_=params(F)
  t=rng.integers(0,d.sum()+1);u,l=solve(F,t)
  best=min(sum(s) for s in itertools.product(range(3),repeat=n) if sum((d[k],d[k]-a[k],0)[j] for k,j in enumerate(s))<=t)
  assert u.sum()==best
 print('500 OK')
 for n in (500,50000,500000,1000000):
  F=rng.integers(-100,101,(n,2,2));t=np.ptp(F,axis=(1,2)).sum()//5
  start=time.perf_counter();u,l=solve(F,t);elapsed=time.perf_counter()-start
  print('synthetic',2*n,int(u.sum()),round(elapsed,4),int(reach(F,u,l)),int(t))
def real():
 X=np.loadtxt('temperaturas.csv',skiprows=1,usecols=range(1,9),delimiter=',',dtype=int)/1000
 m=15788;T=np.arange(143,len(X)-6);train=T+6<m;test=T>=m-1
 Z=(X>np.median(X[:m],0)).astype('int8')
 W=Z[T[:,None]-np.arange(144)].reshape(len(T),-1,2)
 y=X[T+6,0]
 B=np.column_stack([W[:,:,0],W[:,:,1],W[:,:,0]*W[:,:,1]])
 model=Ridge(100).fit(B[train],y[train])
 x,y1,z=np.round(model.coef_.reshape(3,-1)*1e6).astype('i8')
 F=np.stack((0*x,y1,x,x+y1+z),1).reshape(-1,2,2)
 np.savez_compressed('modelo.npz',F=F,intercept=model.intercept_,medians=np.median(X[:m],0))
 W=W[test];y=y[test];A=np.arange(len(F));full=F[A,W[:,:,0],W[:,:,1]]
 pred=full.sum(1)/1e6+model.intercept_
 print('test',len(y),'signs',sum(z>0),sum(z<0),'full MAE',np.mean(abs(pred-y)),'persistence',np.mean(abs(X[T[test],0]-y)))
 for err in (0,.25,.5,1,2,4,8):
  u,l=solve(F,int(err*2e6));np.savetxt('seleccion_'+str(err)+'.csv',np.c_[u,l],fmt='%d',delimiter=',',header='cantidad,primera_si_una')
  G=np.where((u==2)[:,None,None],2*F,np.where((u==1)[:,None,None],np.where(l[:,None,None],F.sum(2,keepdims=True),F.sum(1,keepdims=True)),(F.max((1,2))+F.min((1,2)))[:,None,None]))
  red=G[A,W[:,:,0],W[:,:,1]].sum(1)/2e6+model.intercept_
  bound=reach(F,u,l)/2e6
  assert abs(red-pred).max()<=bound+1e-10
  print('err,k,bound,maxdiff,MAE',err,u.sum(),bound,abs(red-pred).max(),abs(red-y).mean())
if __name__=='__main__':test();real()
