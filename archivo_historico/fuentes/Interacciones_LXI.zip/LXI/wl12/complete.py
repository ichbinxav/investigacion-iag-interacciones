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
def variants(x):
 v=x.reshape(-1,128);lo=v.min(1,keepdims=True);d=np.maximum(np.ptp(v,1,keepdims=True)/15,1e-12)
 z=np.clip((v-lo)/d,0,15);a=np.floor(z);p=z-a
 ix=np.argsort(-p,axis=1,kind='stable')
 ranks=np.empty_like(ix);np.put_along_axis(ranks,ix,np.broadcast_to(np.arange(128),ix.shape),1)
 s=p.sum(1,keepdims=True);k=np.minimum(np.floor(s).astype(int),127)
 return [x,(lo+d*np.rint(z)).reshape(x.shape)]+[(lo+d*(a+(ranks<r))).reshape(x.shape) for r in (np.rint(s),k+((s-k)>1-np.take_along_axis(p,ix,1)[np.arange(len(k)),k[:,0],None]))]
def prepare(x):
 return np.vstack([v if j==0 else variants(v)[j] for j,v in enumerate(np.split(x,4))])
def apply(x,key):
 w=decode(BytesIO(read(key+'.e8')))
 return prepare(x)@w
def stage(x,l):
 with np.load(BytesIO(read(f's{l}.npz'))) as z:tw={k:bf(z[k]) for k in z.files}
 k=f'model.layers.{l}.';a=norm(x,tw[k+'input_layernorm.weight'],1e-6)
 q,h,v=[apply(a,k+'self_attn.'+p+'_proj')+tw[k+'self_attn.'+p+'_proj.bias'] for p in 'qkv']
 y=attention(q,h,v,cfg,len(x)//24,24)
 x=x+apply(y,k+'self_attn.o_proj')
 a=norm(x,tw[k+'post_attention_layernorm.weight'],1e-6)
 u=apply(a,k+'mlp.gate_proj');u*=expit(u);u*=apply(a,k+'mlp.up_proj')
 x=x+apply(u,k+'mlp.down_proj')
 b=x.reshape(-1,24,D);g=np.sqrt(np.mean(b*b,-1,keepdims=True)+np.float32(1.e-6))
 b[:,0]+=g[:,0]*delta[l,0];b[:,1:]+=g[:,1:]*delta[l,1]
 return norm(x,tw['model.norm.weight'],1e-6) if l==27 else x
delta=np.zeros((28,2,D),'f') # F has no optional correction
seq=np.load('../scores20.npz')['seq'][11:17];idx=seq[:,:-1].ravel();target=seq[:,1:].ravel()
x=np.empty((len(idx),D),'f')
for j in np.unique(idx//8192):
 sel=idx//8192==j;x[sel]=e8.recover(read(f'E{j}.e8'),(min(V-8192*j,8192),D))[idx[sel]%8192]
x=np.tile(x,(4,1));t=time.perf_counter()
for l in range(28):
 x=stage(x,l)
 print(l,time.perf_counter()-t,np.sqrt(np.mean((x.reshape(4,-1,D)-x[:len(idx)])**2,(1,2))),flush=True)
den=np.full((4,len(idx)),-np.inf);true=np.zeros_like(den);mx=den.copy();pred=den.copy()
for j in range(19):
 h=e8.recover(read(f'H{j}.e8'),(min(V-8192*j,8192),D))
 z=(x@h.T).reshape(4,len(idx),-1)
 mask=(target>=j*8192)&(target<j*8192+len(h));true[:,mask]=z[:,mask,target[mask]-j*8192]
 den=np.logaddexp(den,logsumexp(z,-1));m=z.max(-1);pred=np.where(m>mx,j*8192+z.argmax(-1),pred);mx=np.maximum(mx,m)
loss=den-true
np.savez('result.npz',loss=loss,target=target,pred=pred)
print('ppl',np.exp(loss.mean(1)),'accuracy',(pred==target).mean(1),'s',time.perf_counter()-t,'rss_kb',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
