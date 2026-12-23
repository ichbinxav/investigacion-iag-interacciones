from universal import *
from scipy.linalg import qr
class Modelo:
 def __init__(self,Z,C,a,kind):
  self.a=a;self.kind=kind;self.p=Z.shape[1];self.th=np.quantile(Z,.9,axis=0)
  T=self.features(Z[:,a])
  H=np.linalg.solve(T.T@T+.01*np.eye(T.shape[1]),T.T)
  self.B=H@Z
  R=(Z-T@self.B)/np.maximum(1e-10,1-np.diag(T@H))[:,None];R[:,a]=0
  E=C-self.features(C[:,a])@self.B;E[:,a]=0
  amp=np.maximum(1e-6,np.max(abs(R),axis=0));amp[a]=0
  score=np.max(abs(E)/np.maximum(amp,1e-6),axis=1)
  d=squareform(pdist(R.T,'chebyshev'))
  d=np.maximum(d,1e-6);np.fill_diagonal(d,0)
  if kind=='tree':
   D=minimum_spanning_tree(d).tocoo();i,j=D.row,D.col
   score=np.maximum(score,np.max(abs(E[:,i]-E[:,j])/d[i,j],axis=1))
   d=shortest_path(D,directed=False)
  elif kind=='box':d=amp[:,None]+amp[None,:];np.fill_diagonal(d,0)
  else:
   den=d.copy();np.fill_diagonal(den,1)
   for i,r in enumerate(E):score[i]=max(score[i],np.max(abs(r[:,None]-r)/den))
  self.q=float(max(score));self.d=self.q*d;self.amp=self.q*amp
 def features(self,A):
  if self.kind!='poly':return A
  i,j=np.triu_indices(len(self.a))
  return np.concatenate([A,A[...,i]*A[...,j]],axis=-1)
 def pred(self,v):
  h=self.features(v)@self.B;h[self.a]=v;return h
 def inspect(self,read,policy='near',eps=0.,audit=0,rng=None):
  obs={}
  def query(j):
   if j not in obs:obs[j]=read(int(j))
   return obs[j]
  a=self.a;v=np.array([query(j) for j in a]);h=self.pred(v)
  err=abs(self.B).T@np.full(len(self.B),eps)
  if self.kind=='poly' and eps:
   i,j=np.triu_indices(len(a));err+=abs(self.B[len(a):]).T@(eps*(abs(v[i])+abs(v[j])+eps-1))
  err[a]=eps
  lo=-self.amp.copy();hi=self.amp.copy();known=np.zeros(self.p,bool);known[a]=1
  val=np.zeros(self.p);val[a]=v
  status='normal'
  while True:
   l=h+lo-err;u=h+hi+err
   l[known]=np.maximum(l[known],val[known]-eps);u[known]=np.minimum(u[known],val[known]+eps)
   if (l>u+1e-9).any():
    status='contradiccion';val=np.array([query(i) for i in range(self.p)]);l=val-eps;u=val+eps;break
   ix=np.flatnonzero((l<self.th)&(u>=self.th)&~known)
   if not len(ix):break
   score=abs((l[ix]+u[ix])/2-self.th[ix])/np.maximum(1e-14,u[ix]-l[ix])
   j=ix[np.argmin(score)]
   if policy=='gain' and len(ix)>1:
    c=ix[np.argsort(score)[:16]]
    r=np.clip(0,lo[c],hi[c])[:,None];D=self.d[np.ix_(c,ix)]
    gain=((h[ix]+r-D>=self.th[ix])|(h[ix]+r+D<self.th[ix])).sum(1)
    j=c[np.argmax(gain)]
   val[j]=query(j);known[j]=True;r=val[j]-h[j];rad=eps+err[j]
   lo=np.maximum(lo,r-rad-self.d[j]);hi=np.minimum(hi,r+rad+self.d[j])
  pred=l>=self.th
  if audit and status=='normal':
   unseen=np.flatnonzero(~known)
   for j in rng.choice(unseen,min(audit,len(unseen)),replace=False):
    if (query(j)>=self.th[j])!=pred[j]:
     status='auditoria';pred=np.array([query(i) for i in range(self.p)])>=self.th;break
  return pred,list(obs),status,(l<self.th)&(u>=self.th)
def menu(Z):
 p=Z.shape[1];q=qr(Z,pivoting=True,mode='economic')[2]
 for n in [2,3,4,6,8]:
  if n>=p:continue
  for design,a in [('uniform',np.linspace(0,p-1,n,dtype=int)),('qr',q[:n])]:
   for kind in ['graph','poly','box','tree']:
    yield kind,design,a
def select(Z):
 # Proxy within fit only. C and test untouched. Rank by ambiguities after leave-one-out.
 opts=[];th=np.quantile(Z,.9,axis=0)
 for kind,design,a in menu(Z):
  T=Z[:,a]
  if kind=='poly':
   i,j=np.triu_indices(len(a));T=np.c_[T,T[:,i]*T[:,j]]
  H=np.linalg.solve(T.T@T+.01*np.eye(T.shape[1]),T.T)
  R=(Z-T@H@Z)/np.maximum(1e-10,1-np.diag(T@H))[:,None];R[:,a]=0
  A=np.max(abs(R),0);x=Z-R
  amb=abs(x-th)<=A;amb[:,a]=False
  count=amb.sum(1).astype(float)
  if kind!='box':
   # estimate extra reads by measuring ambiguous points on held-out fit residuals
   for i in np.flatnonzero(count):
    ix=np.flatnonzero(amb[i])
    if len(ix)>120:continue
    D=squareform(pdist(R[:,ix].T,'chebyshev'))
    if kind=='tree':D=shortest_path(minimum_spanning_tree(np.maximum(D,1e-6)),directed=False)
    L=-A[ix];U=A[ix];t=th[ix]-x[i,ix];k=0
    while k<len(ix):
     valid=np.flatnonzero((L<t)&(U>=t))
     if not len(valid):break
     j=valid[np.argmin(abs(t[valid]-(L[valid]+U[valid])/2)/np.maximum(U[valid]-L[valid],1e-14))]
     r=R[i,ix[j]];L=np.maximum(L,r-D[j]);U=np.minimum(U,r+D[j]);k+=1
    count[i]=k
  opts.append((len(a)+count.mean(),kind,design,a))
 return min(opts,key=lambda x:x[0]),opts
