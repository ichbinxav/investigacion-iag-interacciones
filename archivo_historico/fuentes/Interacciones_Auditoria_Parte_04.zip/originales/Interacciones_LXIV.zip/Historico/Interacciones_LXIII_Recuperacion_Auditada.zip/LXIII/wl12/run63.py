"""Read private seven-volume WeightLab 12 F without extracting the weights."""
from reader11 import *
from scipy.special import logsumexp
from zipfile import ZipFile
from io import BytesIO
import hashlib,time,resource
root=Path(os.environ.get('PARTS','/tmp/lxi12'))
files={}
for i in range(1,8):
 p=root/f'p{i}.zip'
 if not p.exists():p=Path('/home/agent/lxi12')/p.name
 z=ZipFile(p)
 for k in z.namelist():
    if k.startswith('model12/') and not k.endswith('/'):
        assert k not in files;files[k]=z
hashes={v:h for h,v in (line.split() for line in open('WEIGHTS.sha256'))}
assert set(files)==set(hashes)
def read(k):
 p='model12/'+k;v=files[p].read(p);assert hashlib.sha256(v).hexdigest()==hashes[p]
 return v
cfg=json.loads(read('config.json'))
from fast63 import mm,pack
import sys
tag=sys.argv[1] if len(sys.argv)>1 else ''
plan=json.load(open('../'+tag+'plan.json'))
ix=[];branches=[]
for name,pre,leaves in plan:
 b=len(ix);ix+=pre+leaves;branches.append((name,b,len(pre),len(leaves)))
ix+= [0]*(-len(ix)%8);idx=np.array(ix)
t=time.perf_counter();cpu=time.process_time()
def tree(q,k,v,l):
 y=np.zeros_like(q)
 for name,b,p,n in branches:
  Q,K,VV=[u[b:b+p+n] for u in (q,k,v)]
  y[b:b+p]=attention(Q[:p],K[:p],VV[:p],cfg,1,p)
  if not n:continue
  freq=cfg['rope_theta']**(-np.arange(0,128,2,dtype='f')/128)
  arg=np.minimum(np.arange(p+n,dtype='f'),p)[:,None,None]*freq
  c=np.cos(arg);s=np.sin(arg)
  def rot(u,j):
   a,d=np.split(u.reshape(len(u),-1,128),2,-1)
   return np.concatenate([a*c[j:]-d*s[j:],a*s[j:]+d*c[j:]],-1)
  r=rot(Q[p:],p);h=rot(K,0);v1=VV.reshape(-1,4,128)
  out=y[b+p:b+p+n].reshape(n,28,128)
  for j in range(28):
   g=j//7;z=np.empty((n,p+1),'f');z[:,:p]=r[:,j]@h[:p,g].T;z[:,p]=(r[:,j]*h[p:,g]).sum(1)
   z*=128**-.5;z-=z.max(1,keepdims=True);np.exp(z,out=z);z/=z.sum(1,keepdims=True)
   out[:,j]=z[:,:p]@v1[:p,g]+z[:,p:]*v1[p:,g]
  if l in [0,27]:
   for i in [0,n-1]:
    a=attention(*[np.vstack([u[:p],u[p+i]]) for u in [Q,K,VV]],cfg,1,p+1)[-1]
    err=np.max(abs(a-y[b+p+i]));print('check',name,l,i,err,flush=True);assert err<.005
 return y
def stage(x,l):
 with np.load(BytesIO(read(f's{l}.npz'))) as z:tw={k:bf(z[k]) for k in z.files}
 k=f'model.layers.{l}.'
 def w(key):return decode(BytesIO(read(k+key+'_proj.e8')))
 a=norm(x,tw[k+'input_layernorm.weight'],1e-6)
 q,h,v=[mm(a,w('self_attn.'+p),4)+tw[k+'self_attn.'+p+'_proj.bias'] for p in 'qkv']
 del a
 y=tree(q,h,v,l);del q,h,v
 x+=mm(y,w('self_attn.o'),4);del y
 a=norm(x,tw[k+'post_attention_layernorm.weight'],1e-6)
 gate,up,down=[pack(w('mlp.'+p)) for p in ['gate','up','down']]
 for i in range(0,len(a),800):
  z=a[i:i+800];u=mm(z,gate,4)
  u*=expit(u);u*=mm(z,up,4)
  x[i:i+800]+=mm(u,down,4)
  del u
 return norm(x,tw['model.norm.weight'],1e-6) if l==27 else x
resume=int(os.getenv('RESUME',0))
if resume:x=np.load('/tmp/'+tag+'x63.npy')
else:
 x=np.empty((len(idx),D),'f')
 for j in np.unique(idx//8192):
  sel=idx//8192==j;x[sel]=e8.recover(read(f'E{j}.e8'),(min(V-8192*j,8192),D))[idx[sel]%8192]
print('init',cfg['model_type'],x.shape,time.perf_counter()-t,flush=True)
for l in range(resume,28):
 x=stage(x,l)
 if l%4==3:np.save('/tmp/'+tag+'x63.npy',x)
 print(l,time.perf_counter()-t,time.process_time()-cpu,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
H=np.vstack([e8.recover(read(f'H{j}.e8'),(8192,D))[[10,12] if not j else [9693-8192]] for j in [0,1]])
H=np.vstack([H,e8.recover(read('H0.e8'),(8192,D))[2152]])
np.savez('../'+tag+'logits.npz',**{name:(x[b+p:b+p+n]@H[:2].T if n else x[b+p-1:b+p]@H[2:].T) for name,b,p,n in branches})
print('done',time.perf_counter()-t,time.process_time()-cpu)
