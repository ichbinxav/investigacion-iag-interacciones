"""Generate two independent E8 streams per stripe and measure calibration responses."""
from env12 import *
from fit11 import raw,rates,pack
from gemm11 import dot
from concurrent.futures import ThreadPoolExecutor
cfg=json.load(open('config.json'))
# 64 rows from the gradient batch, chosen before scoring.
sample_idx=np.sort(np.random.default_rng(20261221).choice(256,size=64,replace=False))
held_idx=M+np.arange(0,128,2)
select=np.r_[sample_idx,held_idx]
jobs=int(os.environ.get('JOBS12','4'))
def center(k,l):
 p=k.rsplit('.',1)[1]
 # The base window is wide enough to allow reversal of priority across roles.
 v={'k_proj':4.08,'v_proj':4.35,'o_proj':3.97,'q_proj':3.89,'down_proj':3.53,'gate_proj':3.41,'up_proj':3.36}[p]
 return v+(.42 if l<4 else .26 if l>=24 else .07 if l<8 else -.04)
def group_stats(encoded,block,which,X,axis):
 m,d=block.shape
 v=e8.recover(encoded,(m,d))
 err=v-block
 # Loss proxy on the output of this stripe alone, no labels.
 response=X@err.T
 low=response[:64]
 valid=response[64:]
 sub=axis.T@low
 def power(t):return float(np.square(t).sum(dtype='d'))
 score=[len(encoded),power(err),power(low),power(valid),power(sub)]
 scale=max(float(abs(low).max())/10000.,1.e-14)
 return score+[scale],(low/scale).astype('<f2')
def encode(k,l,x,w):
 f=BANK/(k+'.pair');a0=A/(k+'.npz');fd=A/(k+'.err')
 if f.exists() and a0.exists() and fd.exists():return
 start=time.monotonic()
 m,d=w.shape
 act=np.einsum('ij,ij->j',x[:M],x[:M])/M
 po=np.einsum('ij,ij->j',w,w)/m
 imp=np.sqrt((.84*act+.16*np.mean(act))*po).clip(1.e-14)
 order=np.argsort(-imp,kind='stable').reshape(-1,512)
 vals=np.sqrt(np.mean(imp[order]**2,axis=1))
 r=center(k,l)
 lo=rates(vals,r-.47);hi=rates(vals,r+.47)
 def group(arg):
  ix,b,c=arg
  xs=x[:M,ix].copy()
  block=np.ascontiguousarray(w.T[ix].T)
  plan=e8.factor(xs,.40 if 'down_' in k else .13)
  pair=pack(block,plan,b,c)
  small=np.ascontiguousarray(x[select][:,ix])
  U=np.linalg.eigh(small[:64]@small[:64].T)[1][:,-8:]
  errors=[group_stats(z,block,u,small,U) for u,z in enumerate(pair)]
  if len(pair[0])>len(pair[1]):pair=pair[::-1];errors=errors[::-1]
  assert all(np.isfinite(v).all() for _,v in errors)
  return pair,errors
 with ThreadPoolExecutor(jobs if m<10000 else min(3,jobs)) as pool,open(str(f)+'.part','wb') as file,open(str(fd)+'.part','wb') as ef:
  file.write(struct.pack('<II',d,m)+order.astype('<u2').tobytes())
  allstats=[]
  for (a,b),rr in pool.map(group,zip(order,lo,hi,strict=True)):
   file.write(struct.pack('<II',len(a),len(b)));file.write(a);file.write(b)
   for stats,v in rr:ef.write(v.tobytes())
   allstats.append([st for st,_ in rr])
 arr=np.array(allstats)
 assert np.isfinite(arr).all() and fd.with_suffix('.err.part').stat().st_size==2*64*m*len(order)*2
 np.savez(a0,stats=arr,m=m,d=d,prior=vals,rates=np.stack([lo,hi],axis=1))
 os.replace(str(fd)+'.part',fd);os.replace(str(f)+'.part',f)
 print('MATRIX',k,np.round(arr[:,:,0].sum(0)*8/(m*d),4),round(time.monotonic()-start,2),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
def forward(x,l):
 prefix=f'model.layers.{l}.'
 for *_,p in spans(l):arrive(p)
 small={}
 for key in info:
  if (key.startswith(prefix) or l==27 and key=='model.norm.weight') and len(info[key][3])==1:
   small[key]=raw(key,l)
 np.savez(out/f's{l}.npz',**small)
 def vec(name):return bf(small[prefix+name])
 def linear(k,a):
  name=prefix+k
  w=bf(raw(name+'.weight',l))
  encode(name,l,a,w)
  y=dot(a,w.T)
  if name+'.bias' in small:y+=vec(k+'.bias')
  return y
 a=norm(x,vec('input_layernorm.weight'),1e-6)
 q,h,v=[linear('self_attn.'+p+'_proj',a) for p in 'qkv']
 y=np.concatenate([attention(q[:M],h[:M],v[:M],cfg,M//T,T),attention(q[M:],h[M:],v[M:],cfg,4,32)])
 del a,q,h,v
 x+=linear('self_attn.o_proj',y)
 a=norm(x,vec('post_attention_layernorm.weight'),1e-6)
 g=linear('mlp.gate_proj',a)
 g*=expit(g);g*=linear('mlp.up_proj',a)
 x+=linear('mlp.down_proj',g)
 return x
def start():
 u=np.r_[ids[:6,:-1].ravel(),np.load('hold12.npy')[:,:-1].ravel()]
 z=np.zeros((len(u),D),'f')
 for j in np.unique(u//8192):
  p=f'E{j}';arrive(p);sel=(u//8192==j)
  z[sel]=bf(np.memmap(src/p,'<u2','r').reshape(-1,D)[u[sel]%8192])
 return z
def build():
 last=max([-1]+[i for i in range(29) if (A/f'x{i}.npy').exists()])
 if last<0:
  x=start();np.save(A/'x0.npy',x);last=0
 else:x=np.load(A/f'x{last}.npy')
 for l in range(last,28):
  t=time.monotonic()
  x=forward(x,l)
  assert np.isfinite(x).all()
  np.save(A/'next.npy',x); (A/'next.npy').replace(A/f'x{l+1}.npy')
  print('BLOCK',l,round(time.monotonic()-t,2),float(np.mean(x*x)),flush=True)
if __name__=='__main__':build()
