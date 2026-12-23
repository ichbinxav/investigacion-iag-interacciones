from common import *
from scipy.linalg import cholesky,solve_triangular
from threadpoolctl import threadpool_limits
from concurrent.futures import ThreadPoolExecutor
import lattice, entropy
from gemm11 import dot
cfg=json.load(open('config.json'))
from buffer12 import read_segment
def raw(k,l):
 i,a,b,shape=info[k]
 ary=np.empty((b-a)//2,'<u2');pos=0
 for f,u,r,p in spans(l):
  if i!=f or a>=r or b<=u:continue
  t=max(a,u);n=(min(r,b)-t)//2
  ary[pos:pos+n]=read_segment(p,t-u,n)
  pos+=n
 assert pos==ary.size
 return ary.reshape(shape)
def rates(s,r):
 log=np.log2(s.clip(1e-20))
 a,b=-80.,80.
 for _ in range(32):
  t=(a+b)*.5
  if np.mean(np.clip(t+log,1.63,6.6))<r:a=t
  else:b=t
 return np.clip(a+log,1.63,6.6)
# Block wire format compatible with e8.recover. Target entropy only steers
# the step. Actual decisions use measured lengths of alternate encodings.
def pack(w,plan,lo,hi):
 m,d=w.shape
 sc=plan[0]
 base=w*sc
 rms=np.sqrt(np.einsum('ij,ij->i',base,base)[:,None]/d).clip(1e-7)
 pilot=base[::max(1,m//112)]/rms[::max(1,m//112)]
 pre=struct.pack('<I',0)+sc.astype('<f2').tobytes()
 def code(r):
  goal=r-8*(len(pre)+2*m+88)/w.size
  g=2**(goal-2.057)
  for _ in range(2):
   sy=lattice.quant(pilot*g)[1]
   cnt=np.bincount(sy.reshape(-1).astype('i')+32768)
   pr=cnt[cnt>0]/sy.size
   g*=2**(goal+(pr*np.log2(pr)).sum()-.027)
  row=(rms/g).clip(1e-7).astype('<f2')
  q=np.empty_like(base);s=np.empty(base.shape,"i2")
  for i in range(0,m,2048):
   sl=slice(i,i+2048)
   q[sl],s[sl]=e8.points(base[sl]/row[sl].astype("f"),plan)
  # balance row norm, bounded at 5 percent
  fac=np.sqrt((rms*rms)/(np.einsum('ij,ij->i',q,q)[:,None]/d+1e-30))
  row=fac.clip(.95*row.astype('f'),1.05*row.astype('f')).astype('<f2')
  assert np.all(row>0)
  return pre+row.tobytes()+entropy.encode(s.reshape(-1,1))
 return code(lo),code(hi)
def level(k,l):
 # Additional protection of the first four and last blocks.
 a=3.10 if 'self_attn' in k else 2.35 if 'down_' in k else 2.08
 return a+(.49 if l<4 or l==27 else 0)
def encode(k,l,x,w):
 f=out/(k+'.pair')
 if f.exists():return
 m,d=w.shape
 act=np.einsum('ij,ij->j',x[:M],x[:M])/M
 power=np.einsum('ij,ij->j',w,w)/m
 imp=np.sqrt((.79*act+.21*np.mean(act))*power)
 order=np.argsort(-imp,kind='stable').reshape(-1,512)
 vals=np.sqrt(np.mean(imp[order]**2,axis=1))
 r=level(k,l)
 lo=rates(vals,r);hi=rates(vals,r+1.88)
 def group(arg):
  ix,a,b=arg
  xs=x[:M,ix].copy()
  plan=e8.factor(xs,.54 if 'down_' in k else .18)
  return pack(np.ascontiguousarray(w.T[ix].T),plan,a,b)
 with threadpool_limits(limits=1,user_api='blas'):
  with ThreadPoolExecutor(workers if m<10000 else 2) as pool,open(str(f)+'.part','wb') as file:
   file.write(struct.pack('<II',d,m)+order.astype('<u2').tobytes())
   sz=np.zeros(2,dtype='i8')
   for a,b in pool.map(group,zip(order,lo,hi)):
    assert len(a)<=len(b) and (len(a)<len(b) or a==b)
    file.write(struct.pack('<II',len(a),len(b)));file.write(a);file.write(b)
    sz+=[len(a),len(b)]
 os.replace(str(f)+'.part',f)
 print(k,sz*8/(d*m),round(time.monotonic()-tick,2),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
def forward(x,l):
 prefix=f'model.layers.{l}.'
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
 y=attention(q,h,v,cfg,len(a)//T,T)
 del a,q,h,v
 x+=linear('self_attn.o_proj',y)
 a=norm(x,vec('post_attention_layernorm.weight'),1e-6)
 g=linear('mlp.gate_proj',a)
 g*=expit(g);g*=linear('mlp.up_proj',a)
 x+=linear('mlp.down_proj',g)
 return x
workers=int(os.environ.get('WORKERS','5'))
if __name__=='__main__':
 wait(R/'input.npz')
 start=max([-1]+[i for i in range(28) if (R/f'bf{i}.npy').exists()])
 for prev in range(start+1):
  if not (src/f'done{prev}').exists():
   for *_,p in spans(prev):(src/p).unlink(missing_ok=True)
   (src/f'done{prev}').touch()
 x=np.load(R/f'bf{start}.npy') if start>=0 else np.load(R/'input.npz')['x']
 for l in range(start+1,28):
  wait(src/f'ready{l}')
  tick=time.monotonic()
  x=forward(x,l)
  assert np.isfinite(x).all()
  np.save(R/'state.npy',x); (R/'state.npy').replace(R/f'bf{l}.npy')
  print('BLOCK',l,round(time.monotonic()-tick,2),float(np.mean(x*x)),flush=True)
  for *_,p in spans(l):(src/p).unlink(missing_ok=True)
  (src/f'done{l}').touch()
