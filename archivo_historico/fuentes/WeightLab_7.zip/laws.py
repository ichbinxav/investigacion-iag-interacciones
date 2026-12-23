from model import *
from scipy.optimize import minimize
from itertools import product
n=int(sys.argv[1]);tag,ref=('mix','ref') if n==1000 else ('m3','safe')
m=Model(n,tag);s=Model(n,ref)
X,D,Y=[np.load(f'{n}{k}.npy') for k in ('plain','dist','teacher')]
B=(Y-X[:512]).mean(0).astype('f2').astype('f')
K='embed_out.weight';order=np.argsort(m.mapping)
def logits(M,H):
 out=np.empty((len(H),50304),'f')
 for i,w in M.stream(K):out[:,i:i+len(w)]=H@w.T
 return out
# KL on 128 evenly spaced calibration positions
ix=np.arange(0,512,4)
p=softmax(logits(s,Y[ix])[:,order],axis=1)
a,b=logits(m,np.vstack([X[ix],D[ix]-X[ix],B[None]]))[:256].reshape(2,128,-1)
c=logits(m,B[None])
def objective(v,grad=True):
 t,u,w=v
 z=a*np.float32(t)+b*np.float32(u)+c*np.float32(w)
 den=logsumexp(z,1)
 val=np.mean(den-(z*p).sum(1),dtype=float)
 if not grad:return val
 d=np.exp(z-den[:,None])-p
 return val,np.array([(d*r).sum(dtype=float) for r in [a,b,c]])/len(p)
v0=[1.,0.,0.]
f0,g=objective(v0);P=softmax(a,1)
def cov(r,t):
 return float(np.mean((P*r*t).sum(1)-(P*r).sum(1)*(P*t).sum(1)))
F=np.array([[cov(r,t) for t in (a,b,c)] for r in (a,b,c)])
v=np.array(v0)-np.linalg.solve(F+np.eye(3)*.0001,g)
v=v.clip([.65,-1,-1],[1.35,1,1])
# exact paired search for two quantized coefficients at fixed scale
grid=[[1.,float(u),float(w)] for u,w in product([-.5,0,.5,1.],repeat=2)]
pairs=[objective(r,False) for r in grid]
r=minimize(objective,v,jac=True,bounds=[(.65,1.35),(-1,1),(-1,1)],method='L-BFGS-B',options={'maxiter':12,'ftol':1e-8})
va=min([-1.,-.5,0.,.5,1.],key=lambda t:objective([1.,t,0],False))
options={'base':v0,'sign':[1.,va,0.],'distributed':[1.,1.,0.],'fisher':v.tolist(),'paired':grid[np.argmin(pairs)],'KL':r.x.tolist()}
print('teacher gradient',g,'curvature',F,flush=True)
for k,o in options.items():print(k,o,objective(o,False)-f0,flush=True)
del p,a,b,c,P
ids=np.vstack([np.load('dev.npy')[:3],np.load('hold.npy')[::4][:8]])
y=m.mapping[ids[:,1:].ravel()]
x=X[512:];d=D[512:]-x
opts=np.array(list(options.values()),dtype='f')
den=np.full((len(opts),len(x)),-np.inf);truth=np.zeros_like(den);mx=den.copy();pred=truth.copy()
for i,w in m.stream(K):
 A=x@w.T;J=d@w.T;C=B@w.T
 sel=np.where((y>=i)&(y<i+len(w)))[0]
 for l,(t,u,v) in enumerate(opts):
  z=A*t+J*u+C*v
  den[l]=np.logaddexp(den[l],logsumexp(z,1));truth[l,sel]=z[sel,y[sel]-i];hi=z.max(1);pred[l]=np.where(hi>mx[l],z.argmax(1)+i,pred[l]);mx[l]=np.maximum(mx[l],hi)
 if i%10240==0:print(i,flush=True)
loss=(den-truth).reshape(len(opts),-1,128).mean(2);acc=(pred==y).reshape(len(opts),-1,128).mean(2)
np.savez(f'{n}res',loss=loss,acc=acc,opts=opts)
best=np.argmin(loss[:,:3].mean(1));print('dev choice',list(options)[best])
for k,row in zip(options,loss): print(k,np.exp(row[:3].mean()),np.exp(row[3:].mean()))
prefix=str(n)
with open(prefix+'.fix','wb') as f:
 f.write(opts[best].tobytes()+B.astype('<f2').tobytes()+np.load(prefix+'distbias.npy').astype('<f2').tobytes())
print('bpw',8*(m.bytes+os.stat(prefix+'.fix').st_size)/m.total,flush=True)
