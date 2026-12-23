from direct import *
import struct
old=s.m.get
def encode(i,n):
 h,z=raw(i);ix=np.load('swap%d.npy'%i)[:n];flat=z.ravel();flat[ix],flat[ix+1]=flat[ix+1],flat[ix]
 b=rans.encode(z.reshape(-1,1))
 assert np.array_equal(rans.decode(b).ravel(),flat)
 return h+b
def evaluate(ids,n):
 delta={}
 def get(k):
  if not n or not k.endswith('mlp.down_proj.weight'):return old(k)
  i=int(k.split('.')[2]);b=encode(i,n);_,size,shape=s.m.parts[k];delta[i]=len(b)-size
  return codec.recover(b,shape)
 s.m.get=get
 r=evaluate_many(s,ids,[('swap'+str(n),cs,1.)],1)['swap'+str(n)]
 size=s.size+os.path.getsize('q_trust.npz')+sum(delta.values())
 r.update(bytes=size,bpw=size*8/s.n)
 assert r['bpw']<=2.5
 return r
from scipy.sparse import csr_matrix
def batchdev(ids):
 ns=[0,8,64,512,1024];B=len(ids);x=np.tile(s.embed(ids),(len(ns),1,1))
 import inspect,textwrap
 src=textwrap.dedent(inspect.getsource(Qwen.block)).replace('return x1+u@wd.T','return tweak(x1+u@wd.T,u,i)')
 def tweak(y,a,i):
  h,z=raw(i);m,d=z.shape;sc=np.frombuffer(h,'<f2',offset=4).astype('f')
  for j,n in enumerate(ns[1:],1):
   ix=np.load('swap%d.npy'%i)[:n];r,t=divmod(ix,d)
   dz=(z[r,t+1]-z[r,t])*sc[-m:][r]
   mat=csr_matrix((np.r_[dz/sc[t],-dz/sc[t+1]],(np.r_[r,r],np.r_[t,t+1])),shape=(m,d))
   sl=slice(j*B,(j+1)*B)
   y[sl]+=(mat@a[sl].reshape(-1,d).T).T.reshape(y[sl].shape)
  return y
 import qcore
 space=dict(vars(qcore),tweak=tweak);exec(src,space)
 for i in range(s.L):x=apply(space['block'](s,x,i),cs[i])
 loss,acc=objective(s,s.final(x)[0],np.tile(ids,(len(ns),1)))
 return {n:dict(ppl=float(np.exp(v.mean())),loss=v.mean(1).tolist()) for n,v in zip(ns,np.split(loss,len(ns)))}
dev=np.load('cal7.npy')[4:,:65]
scores=batchdev(dev);print(scores,flush=True)
choice=min(list(scores)[1:],key=lambda n:scores[n]['ppl'])
print('best nonzero',choice,flush=True)
json.dump(scores,open('dev10.json','w'))
test=np.load('test7.npy')[::3]
out=[evaluate(a,choice) for a in np.array_split(test,2)]
loss=np.concatenate([a['loss'] for a in out]);ppl=np.exp(loss.mean())
print('test',ppl,flush=True)
json.dump(dict(choice=choice,parts=out,ppl=ppl),open('test10.json','w'))
