from model import *
def load(tag,name,i):return np.load(f'{tag}{name}{i}.npy')
def apply(name,H):
 x=H[:,-1]
 if name=='base':return x
 if name=='combo':
  c=np.fromfile('combo.patch','<f2',count=2).astype('f')
  return apply('joint',H)*c[0]+np.fromfile('combo.patch','i1',offset=4)*c[1]
 a=np.fromfile(name+'.patch','<f2').astype('f')
 if name=='cross':return x+np.einsum('ijk,j->ik',H,a[:4])+a[4:]
 if name=='geom':return x+((x@a[:512,None])*a[512:1024])+a[1024:]
 if name=='joint':return x+(H*a[:2048].reshape(4,512)).sum(1)+a[2048:]
 if name=='haar':
  z=x.copy()
  for k,t in zip((2,8,32,128),a[:4]):z+=t*np.repeat(x.reshape(len(x),-1,k).mean(2),k,axis=1)
  return z+a[4:]
 if name in ['kl','combo']:return (apply('joint',H) if name=='combo' else x)*a[0]+a[1:]
def save(name,*arr):
 v=np.concatenate([np.ravel(t) for t in arr]).astype('<f2')
 assert np.isfinite(v).all()
 if name=='combo':
  t=np.float16(abs(v[1:]).max()/127)
  open('combo.patch','wb').write(np.array([v[0],t],'<f2').tobytes()+np.rint(v[1:].astype('f')/t).clip(-127,127).astype('i1').tobytes())
 else:v.tofile(name+'.patch')
def fit():
 H=np.vstack([load('v4c','cal',i) for i in range(2)]);Y=np.vstack([load('safe','cal',i) for i in range(2)])
 x=H[:,-1];d=Y-x;D=d-d.mean(0)
 def reg(z,name):
  Z=(z-z.mean(0)).transpose(0,2,1).reshape(-1,4).astype(float)
  a=np.linalg.solve(Z.T@Z+np.eye(4)*100,Z.T@D.ravel())
  save(name,a,d.mean(0)-a@z.mean(0))
 reg(H,'cross')
 reg(np.stack([np.repeat(x.reshape(len(x),-1,k).mean(2),k,axis=1) for k in (2,8,32,128)],1),'haar')
 Z=(H-H.mean(0)).transpose(2,0,1).astype(float)
 G=Z.transpose(0,2,1)@Z
 a=np.linalg.solve(G+(np.trace(G,axis1=1,axis2=2)[:,None,None]*.08+1)*np.eye(4),Z.transpose(0,2,1)@D.T[:,:,None])[:,:,0].T
 save('joint',a,d.mean(0)-(a*H.mean(0)).sum(0))
 X=x-x.mean(0);C=X.T@X+np.eye(512)*100
 m=Model(70,'v4c');F=np.zeros_like(C)
 for _,w in m.stream('embed_out.weight'):F+=w.T@w
 L=np.linalg.cholesky(C);R=np.linalg.cholesky(F+np.eye(512)*.01)
 U,S,V=np.linalg.svd(np.linalg.solve(L,X.T@D@R),full_matrices=False)
 u=np.linalg.solve(L.T,U[:,0]);v=np.linalg.solve(R.T,V[0]*S[0])
 save('geom',u,v,d.mean(0)-(x.mean(0)@u)*v)
 # full-vocabulary distillation: fit temperature and one bias direction
 ref=Model(70,'safe')
 ix=np.arange(0,len(x),4);Y=Y[ix]
 order=np.argsort(m.mapping)
 def weights():
  for i,w in ref.stream('embed_out.weight'):yield i,w
 den=np.full(len(ix),-np.inf)
 for i,w in weights():den=np.logaddexp(den,logsumexp(Y@w.T,1))
 def teacher():
  for i,w in weights():yield i,np.exp(Y@w.T-den[:,None])
 # store probabilities in original order on disk
 T=np.memmap('tmp.prob','f',mode='w+',shape=(50304,len(ix)))
 for i,t in teacher():T[i:i+t.shape[1]]=t.T
 for mode,key in [('base','kl'),('joint','combo')]:
  A=apply(mode,H)[ix];B=(Y-A).mean(0)
  score=np.zeros((9,len(A)));cross=np.zeros_like(score)
  score[:]=-np.inf
  grid=[(t,r) for t in (.92,.97,1.02) for r in (0.,.5,1.)]
  for i,w in m.stream('embed_out.weight'):
   y=A@w.T;b=B@w.T;t=T[order[i:i+len(w)]].T
   for j,(s,r) in enumerate(grid):
    z=s*y+r*b
    score[j]=np.logaddexp(score[j],logsumexp(z,1))
    cross[j]+=(z*t).sum(1)
  loss=(score-cross).mean(1);s,r=grid[loss.argmin()]
  print(key,s,r,loss,flush=True);save(key,s,r*B)
 del T
 os.remove('tmp.prob')
if __name__=='__main__':fit()
