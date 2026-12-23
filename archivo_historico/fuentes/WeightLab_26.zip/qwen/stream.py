from slices import *
from block import bf,parts,source
from scipy.special import expit,softmax,logsumexp
import ctypes as C,time,sys
lib=C.CDLL('./fast.so');lib.round26.argtypes=[C.c_void_p,C.c_int,C.c_int]
def quant(w,b):
 y=np.array(w,dtype='f',order='C',copy=True)
 assert y.size%128==0
 lib.round26(y.ctypes.data,y.size//128,b)
 return y
def norm(x,w):return x/np.sqrt((x*x).mean(1,keepdims=True)+1e-6)*w
def comp(x,target,r=48):
 X=x[:CAL];G=X@X.T
 M=np.linalg.solve(G+np.eye(CAL,dtype='f')*(.5*G.trace()/CAL),target[:CAL])
 Y=G@M;_,V=np.linalg.eigh(Y@Y.T);R=np.linalg.qr(Y.T@V[:,-r:])[0]
 A=(X.T@(M@R)).astype('<f2');B=R.T.astype('<f2')
 assert np.isfinite(A).all() and np.isfinite(B).all()
 return (x@A.astype('f'))@B.astype('f'),(A,B)
CAL=96
idx=np.r_[0:4,20:26]
ids=np.load('fair20.npz')['seq'][idx]
truth=ids[4:,1:].ravel()
def step(l,states):
 prefix=f'model.layers.{l}.'
 def weight(k):
  raw=source(k) if l==0 else get(prefix+k)
  return bf(raw).reshape(parts[k]['shape'])
 def linear(xs,k):
  w=weight(k+'.weight');b=weight(k+'.bias') if k+'.bias' in parts else 0
  z=[xs[0]@w.T+b];four=quant(w,4)
  z.append(xs[1]@four.T+b)
  low=quant(w,2) if 'mlp' in k else four
  z.extend([x@low.T+b for x in xs[2:]])
  return z
 h=weight('input_layernorm.weight')
 xs=[norm(x,h) for x in states]
 qs,ks,vs=[linear(xs,'self_attn.'+z+'_proj') for z in ('q','k','v')]
 a=np.arange(24)[:,None]*1e6**(-np.arange(64)/64);a=np.tile(a,(1,2)).astype('f')
 def rot(z):return z*np.cos(a)+np.concatenate([-z[...,64:],z[...,:64]],-1)*np.sin(a)
 def split(z):return z.reshape(len(idx),24,-1,128).transpose(0,2,1,3)
 att=[]
 for q,k,t in zip(qs,ks,vs):
  scores=rot(split(q))@np.repeat(rot(split(k)),7,1).swapaxes(-1,-2)/np.float32(np.sqrt(128))
  scores[:,:,np.triu_indices(24,1)[0],np.triu_indices(24,1)[1]]=-np.inf
  att.append((softmax(scores,axis=-1)@np.repeat(split(t),7,1)).transpose(0,2,1,3).reshape(-1,3584))
 z=linear(att,'self_attn.o_proj')
 states=[x+y for x,y in zip(states,z)]
 adj,p1=comp(xs[-1],states[0]-states[-1]);states[-1]+=adj
 h=weight('post_attention_layernorm.weight');xs=[norm(x,h) for x in states]
 gates=linear(xs,'mlp.gate_proj');ups=linear(xs,'mlp.up_proj')
 mid=[g*expit(g)*u for g,u in zip(gates,ups)]
 del gates,ups
 z=linear(mid,'mlp.down_proj');states=[x+y for x,y in zip(states,z)]
 adj,p2=comp(xs[-1],states[0]-states[-1]);states[-1]+=adj
 np.savez('adapter%d.npz'%l,*p1,*p2)
 return np.stack(states)
def output(states):
 h=bf(get('model.norm.weight'));xs=[norm(x[CAL:],h) for x in states]
 heads=[[] for x in xs];buf=get('lm_head.weight')
 for i in range(0,len(buf),3584*2*2048):
  w=bf(buf[i:i+3584*2*2048]).reshape(-1,3584)
  for a,v in enumerate([w,quant(w,4),quant(w,3),None]):
   if v is not None:t=v
   heads[a].append(xs[a]@t.T)
 out={}
 for name,h in zip(['bf16','fixed4','mix','coupled'],heads):
  z=np.hstack(h);v=logsumexp(z,1)-z[np.arange(len(z)),truth]
  out[name]=dict(loss=v.tolist(),pred=z.argmax(1).tolist(),truth=truth.tolist(),ppl=float(np.exp(v.mean())),correct=int(sum(z.argmax(1)==truth)))
  print(name,out[name]['ppl'],out[name]['correct'],flush=True)
 json.dump(out,open('language.json','w'))
def run():
 x=np.load('inputs.npy').reshape(41,24,3584)[idx].reshape(-1,3584)
 states=np.stack([x,quant(x,4),quant(x,2),quant(x,2)])
 start=time.time()
 with ThreadPoolExecutor(1) as pool:
  task=None
  for l in range(29):
   path=Path(f'state{l}.npy')
   if path.exists():states=np.load(path);continue
   if task:task.result()
   if l>0 and not all(name(j).exists() for j in jobs(l)):download(l)
   task=pool.submit(download,l+1) if 2<=l<28 else None
   if l==28:output(states);break
   states=step(l,states)
   assert np.isfinite(states).all()
   np.save('temp.npy',states);os.replace('temp.npy',path)
   print('layer',l,time.time()-start,[float(np.linalg.norm(x[CAL:]-states[0,CAL:])/np.linalg.norm(states[0,CAL:])) for x in states[1:]],flush=True)
   if l>0:
    for t in jobs(l):name(t).unlink()
if __name__=='__main__':run()
