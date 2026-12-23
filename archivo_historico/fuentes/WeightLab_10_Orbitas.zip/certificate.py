"""A posteriori certificate for nonnegative mixtures of observed logits.
No general impossibility result. Every bound after discretization uses integers.
"""
import numpy as np,json,hashlib,sys
from pathlib import Path
from scipy.optimize import minimize
QZ=4096
QP=1<<20
QH=1<<24
QE=1<<44
NS=32
TAGS=['none','acc','local','patch','direct']
def log01_lb(num,den):
 # ln(num/den), den<=num<=2den. Floor each term in the positive series.
 t=(num-den)*QH//(num+den)
 s=0;w=t
 for k in range(1,20,2):
  s+=2*w//k
  w=(w*t//QH)*t//QH
 return s
L2=log01_lb(2,1)
L2_UP=(693148*QH+999999)//1000000
def ent_table(q):
 idx=np.unique(q)
 t=np.zeros(QP+1,np.int64)
 for m in idx:
  m=int(m)
  if not m:continue
  k=(QP//m).bit_length()-1
  t[m]=k*L2+log01_lb(QP,m<<k)
 return t
def lse_ub(s):
 # s/QE >= 1, use log(s/QE)=k log(2)-log(2^k QE/s)
 assert s>=QE
 k=(s-1).bit_length()-(QE.bit_length()-1)
 return k*L2_UP-log01_lb(QE<<k,s)
def upper_table():
 # exp(-i/QZ) <= (1+i/(2^17 QZ))^(-2^17)
 a=QZ*(1<<17)
 def val(i):
  u=(a*QE+a+i-1)//(a+i)
  for _ in range(17):u=(u*u+QE-1)//QE
  return u
 return np.fromiter((val(i) for i in range(48*QZ+1)),dtype=np.int64)
def steps(a,b):
 # Float32 logits as dyadic rationals, cast to FP64. One full unit of safety.
 return np.clip(np.floor((a.astype('d')-b.astype('d'))*QZ)-1,0,48*QZ).astype('i')
class Witness:
 def __init__(self,names,n):
  self.ids=[names.index(k) for k in TAGS]
  self.controls=[k for k in ['nominal','matched'] if k in names]
  self.c=[names.index(k) for k in self.controls]
  self.terms=[];self.st=[];self.mx=[];self.ix=[];self.total=0;self.ypos=np.full(n,-1,'i')
  self.ut=upper_table()
 def add(self,z,sel,lab):
  assert z.shape[2]>NS and np.max(np.abs(z))<10000
  q=z[self.ids[1]].copy()
  q[sel,lab]=-np.inf
  ix=np.argpartition(q,-NS,axis=1)[:,-NS:]
  self.ix.append((ix+self.total).astype('i'));self.ypos[sel]=lab+self.total;self.total+=z.shape[-1]
  self.terms.append(np.stack([np.take_along_axis(z[i],ix,axis=1) for i in self.ids],axis=2))
  s=[];b=[]
  for i in self.c:
   m=z[i].max(1);b.append(m)
   s.append(self.ut[steps(m[:,None],z[i])].sum(1,dtype=np.int64))
  self.st.append(np.array(s));self.mx.append(np.array(b))
 def save(self,target,path):
  y=target[self.ids].T
  n=len(y);c=len(TAGS)
  # Excluding the true token and sampling disjoint vocab chunks avoids double counting.
  gaps=np.zeros((n,len(self.terms)*NS+1,c),dtype=np.int32)
  for j,z in enumerate(self.terms):
   gaps[:,NS*j:NS*(j+1)]=np.floor((z.astype('d')-y[:,None,:])*QZ).astype(np.int32)-1
  assert np.all(self.ypos>=0)
  np.savez(path,selected=np.column_stack(self.ix),label=self.ypos,total=self.total,gaps=gaps,st=np.array(self.st),mx=np.array(self.mx),y=target[self.c],controls=self.controls)
def upper(z):
 table=upper_table()
 mx=z['mx'];s=z['st'];y=z['y']
 m=mx.max(0)
 f=table[steps(m[None],mx)]
 result={}
 for j,tag in enumerate(z['controls']):
  v=[]
  for i in range(m.shape[1]):
   a=sum((int(e)*int(t)+QE-1)//QE for e,t in zip(s[:,j,i],f[:,j,i]))
   b=int(np.ceil((float(m[j,i])-float(y[j,i]))*QZ))+1
   v.append(lse_ub(a)+b*(QH//QZ))
  result[str(tag)]=int(sum(v))
 return result
def probs(w,g):
 l=(g@w)/QZ
 a=l.max(1);p=np.exp(l-a[:,None])
 s=p.sum(1)
 return a+np.log(s),p/s[:,None]
def candidate(g):
 def fn(w):
  l,p=probs(w,g)
  grad=np.einsum('ij,ijk->k',p,g,dtype='d')/(len(g)*QZ)
  return l.mean(),grad
 n=g.shape[-1]
 ans=minimize(fn,np.ones(n)/n,jac=True,method='SLSQP',bounds=[(0.,2.)]*n,constraints=[dict(type='ineq',fun=lambda w:2-w.sum(),jac=lambda w:-np.ones(n))],options={'ftol':1e-10,'maxiter':80})
 print('dual search',ans.success,ans.message,ans.fun,ans.x,flush=True)
 l,p=probs(ans.x,g)
 q=np.floor(QP*p).astype('i')
 k=np.arange(len(g))
 q[k,p.argmax(1)]+=QP-q.sum(1)
 return q,ans.x
def verify(g,q):
 assert g.dtype==np.int32 and abs(g.astype('i8')).max()<82000000
 assert g.shape[0]<=2048 and g.shape[2]==5 and (g[:,-1]==0).all()
 assert q.shape==g.shape[:2] and q.dtype in [np.int32,np.uint32]
 assert (q>=0).all() and (q.sum(1)==QP).all()
 tab=ent_table(q)
 H=int((q*tab[q]).sum())
 d=np.einsum('ij,ijk->k',q,g,dtype='i8')
 L=H+2*min(0,int(d.min()))*(QH//QZ)
 return L,H,[int(k) for k in d]
def run(path,rerun=False):
 f=Path(path);label=f.stem
 with np.load(f) as z:
  g=z['gaps']
  ix=z['selected'];y=z['label']
  assert (ix>=0).all() and (ix<int(z['total'])).all() and np.all(np.diff(np.sort(ix,axis=1),axis=1)>0) and not (ix==y[:,None]).any()
  assert ix.shape[1]+1==g.shape[1] and np.all(g[:,-1,:]==0)
  n=len(g);b=ix.shape[1]//NS;c=len(z['controls'])
  assert b>0 and c>0 and ix.shape==(n,b*NS) and y.shape==(n,) and ((y>=0)&(y<int(z['total']))).all()
  assert z['mx'].shape==z['st'].shape==(b,c,n) and z['y'].shape==(c,n)
  assert (z['st']>=QE).all() and (z['st']<=QE*2048).all()
  assert np.max(abs(z['mx']))<10000 and np.max(abs(z['y']))<10000
  qpath=f.with_name('dual_'+label+'.npz')
  if rerun or not qpath.exists():
   q,w=candidate(g)
   np.savez(qpath,q=q,theta=w)
  with np.load(qpath) as sol:q=sol['q'];w=sol['theta']
  l,h,d=verify(g,q)
  ub=upper(z)
  den=len(g)*QH
  gap={k:(l-QP*u)/(QP*den) for k,u in ub.items()}
  passed={k:bool(50*(l-QP*u)>QP*den) for k,u in ub.items()}
  ans=dict(upper_NLL={k:v/den for k,v in ub.items()},lower_NLL=l/(QP*den),margin_nats=gap,relative_lower={k:float(np.expm1(t)) for k,t in gap.items()},excluded=passed,retained=g.shape[1],upper_int=ub,den_upper=den,lower_int=l,den_lower=den*QP,entropy_int=h,grad_int=d,theta_proxy=w.tolist(),names=TAGS)
  # Mix in a point mass per row, making every directional slope nonnegative.
  m=int(g.min(axis=2).max(axis=1).sum(dtype='i8'))
  A=m*QP;B=max(0,-min(d))
  if B==0:A=1
  if A:
   assert A*min(d)+B*QP*m>=0
   low=A*h; denom=(A+B)*QP*den
   delta={k:(low-(A+B)*QP*u)/denom for k,u in ub.items()}
   ans['cone']=dict(m=m,A=A,B=B,lower_int=low,den_lower=denom,lower_NLL=low/denom,relative_lower={k:float(np.expm1(t)) for k,t in delta.items()},excluded={k:50*(low-(A+B)*QP*u)>denom for k,u in ub.items()})
  print(label,ans,flush=True)
  return ans
def test():
 rng=np.random.default_rng(3584)
 tags=TAGS+['matched','nominal'];n=21;v=260
 a=rng.normal(size=(len(tags),n,v)).astype('f')
 y=rng.integers(0,v,size=n)
 witness=Witness(tags,n)
 for k in range(0,v,65):
  ix=np.where((y>=k)&(y<k+65))[0]
  witness.add(a[:,:,k:k+65],ix,y[ix]-k)
 import tempfile
 with tempfile.TemporaryDirectory() as d:
  f=Path(d)/'toy.npz'
  witness.save(a[:,np.arange(n),y],f)
  res=run(f)
  def loss(x):
   from scipy.special import logsumexp
   x=x.astype('d')
   return (logsumexp(x,axis=1)-x[np.arange(n),y]).mean()
  for k in ['nominal','matched']:assert loss(a[tags.index(k)])<=res['upper_NLL'][k]
  for w in rng.dirichlet(np.ones(5),size=200)*rng.uniform(0,2,size=(200,1)):assert loss(np.einsum('i,ijk->jk',w,a[:5]))>=res['lower_NLL']
  if 'cone' in res:
   for w in rng.dirichlet(np.ones(5),size=200)*rng.uniform(0,20,size=(200,1)):assert loss(np.einsum('i,ijk->jk',w,a[:5]))>=res['cone']['lower_NLL']
 print('toy upper bounds and 200 mixture tests OK')
if __name__=='__main__':
 if '--test' in sys.argv:test()
 else:
  base=Path(sys.argv[1] if len(sys.argv)>1 else '.')
  result={k:run(base/f'witness_{k}.npz') for k in ('main','extra')}
  json.dump(result,open('certificate.json','w'),indent=2)
