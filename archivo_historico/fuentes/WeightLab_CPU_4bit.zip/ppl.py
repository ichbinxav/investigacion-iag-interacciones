import ctypes as ct,numpy as np,sys
ct.CDLL('./glue.so',mode=ct.RTLD_GLOBAL)
gg=ct.CDLL('./gg.so').gg;gg.argtypes=[ct.c_int]+[ct.c_void_p]*3;gg.restype=ct.c_float
p=lambda x:x.ctypes.data
from build import *
from scipy.special import softmax,logsumexp,erf
def run(mode,ids):
 start=time.perf_counter();index={}
 if mode!='fp':
  f=open(mode+'.bin','rb');f.seek(-4,2);l=int.from_bytes(f.read(4),'little');f.seek(-4-l,2)
  for name,i,sh,b,o,n in json.loads(D.decompress(f.read(l))):index.setdefault(name,[]).append((i,sh,b,o,n))
 else:
  f=open(path,'rb');d=json.loads(f.read(int.from_bytes(f.read(8),'little')));offset=f.tell()
  for name,v in d.items():
   if not name.endswith(('.weight','.bias')) or v['dtype']!='F16':continue
   sh=v['shape'];a,_=v['data_offsets'];w=sh[1] if len(sh)==2 else 1
   for i in range(0,sh[0],1024):
    n=min(1024,sh[0]-i);index.setdefault(name,[]).append((i,[n,*sh[1:]],0,offset+a+2*i*w,2*n*w))
 def stream(name):
  for i,sh,b,o,n in index[name]:
   f.seek(o);yield i,unpack(f.read(n),sh,b)
 def vec(name):return np.concatenate([w for i,w in stream(name)])
 def norm(x,k):
  y=x-x.mean(-1,keepdims=True)
  return y/np.sqrt((y*y).mean(-1,keepdims=True)+1e-5)*vec(k+'.weight')+vec(k+'.bias')
 def linear(x,k):return np.concatenate([x@w.T for i,w in stream(k+'.weight')],-1)+vec(k+'.bias')
 B,T=ids.shape[0],ids.shape[1]-1;inp=ids[:,:-1];y=ids[:,1:].ravel()
 x=np.empty((B,T,512),'f')
 for i,w in stream('gpt_neox.embed_in.weight'):
  mask=(inp>=i)&(inp<i+len(w));x[mask]=w[inp[mask]-i]
 angles=np.arange(T)[:,None]*10000**(-np.arange(8)/8);angles=np.tile(angles,(1,2)).astype('f')
 def rot(q):
  a=q[...,:16];return np.concatenate([a*np.cos(angles)+np.concatenate([-a[...,8:],a[...,:8]],-1)*np.sin(angles),q[...,16:]],-1)
 for l in range(6):
  k=f'gpt_neox.layers.{l}.'
  q,h,v=linear(norm(x,k+'input_layernorm'),k+'attention.query_key_value').reshape(B,T,8,3,64).transpose(3,0,2,1,4)
  a=rot(q)@rot(h).swapaxes(-1,-2)/8
  a[:,:,np.triu_indices(T,1)[0],np.triu_indices(T,1)[1]]=-np.inf
  out=(softmax(a,-1)@v).transpose(0,2,1,3).reshape(B,T,512)
  inp2=np.ascontiguousarray(norm(x,k+"post_attention_layernorm").reshape(-1,512));u=np.empty((len(inp2),2048),"f")
  if variant=="fp":u[:]=inp2@vec(k+"mlp.dense_h_to_4h.weight").T
  else:
   if variant=="K":
    buf=np.empty(1048576,"u1");wt=vec(k+"mlp.dense_h_to_4h.weight");gg(1,p(buf),p(wt),None);m=1
   else:buf=np.load(f"iq{l}_{variant}.npy");m=2
   for j,vv in enumerate(inp2):gg(m,p(buf),p(vv),p(u[j]))
  u=u.reshape(B,T,2048)+vec(k+"mlp.dense_h_to_4h.bias")
  x=x+linear(out,k+'attention.dense')+linear(.5*u*(1+erf(u/np.float32(2**.5))),k+'mlp.dense_4h_to_h')
 x=norm(x,'gpt_neox.final_layer_norm').reshape(-1,512)
 den=np.full(len(y),-np.inf);truth=np.zeros(len(y));top=den.copy();pred=np.zeros_like(y)
 for i,w in stream('embed_out.weight'):
  r=x@w.T;den=np.logaddexp(den,logsumexp(r,1));sel=(y>=i)&(y<i+len(w));truth[sel]=r[sel,y[sel]-i]
  a=r.max(1);pred=np.where(a>top,r.argmax(1)+i,pred);top=np.maximum(top,a)
 f.close();loss=(den-truth).reshape(B,T).mean(1)
 res=dict(mode=mode,seconds=time.perf_counter()-start,loss=loss.tolist(),ppl=np.exp(loss.mean()),accuracy=float((pred==y).mean()),count=len(y))
 print(variant,res,flush=True)
variant=sys.argv[1]
run('fp',np.load('alice.npy')[4:12])
