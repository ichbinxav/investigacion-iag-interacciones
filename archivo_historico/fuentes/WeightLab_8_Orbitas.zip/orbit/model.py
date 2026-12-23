import numpy as np,json,os,sys,struct,time
from scipy.special import softmax,logsumexp,erf
from codec import *
class Model:
 def __init__(self,num,mode):
  self.num=num; self.mode=mode;self.raw=mode=='fp'
  self.dim,self.layers={70:(512,6),160:(768,12),410:(1024,24),1000:(2048,16)}[num]
  self.heads=8 if num==1000 else self.dim//64
  self.path=str(num)+('.safetensors' if self.raw else '_'+mode+'.bin')
  self.file=f=open(self.path,'rb');self.idx={}
  if self.raw:
   d=json.loads(f.read(int.from_bytes(f.read(8),'little')));offset=f.tell()
   for name,v in d.items():
    if not name.endswith(('.weight','.bias')) or v['dtype']!='F16':continue
    sh=v['shape'];a,_=v['data_offsets'];w=sh[1] if len(sh)==2 else 1
    step=1024 if 'embed' in name else sh[0]
    for i in range(0,sh[0],step):
     n=min(step,sh[0]-i);self.idx.setdefault(name,[]).append((i,[n,*sh[1:]],offset+a+2*i*w,2*n*w))
  else:
   f.seek(-4,2);l=int.from_bytes(f.read(4),'little');f.seek(-4-l,2)
   for name,i,sh,o,n in json.loads(D.decompress(f.read(l))):self.idx.setdefault(name,[]).append((i,sh,o,n))
  if '_order' in self.idx:
   _,_,o,n=self.idx.pop('_order')[0];f.seek(o);self.mapping=np.argsort(np.frombuffer(D.decompress(f.read(n)),'<u2'))
  self.total=sum(int(np.prod(row[1])) for arr in self.idx.values() for row in arr)
  self.bytes=self.total*2 if self.raw else os.stat(self.path).st_size
  self.repairs={}
  def payload(name):
   _,_,o,n=self.idx[name][0];f.seek(o);return f.read(n)
  if '_axis' in self.idx:self.axis=payload('_axis')
  for j,key in enumerate(('gpt_neox.embed_in.weight','embed_out.weight')):
   name='_fix'+str(j)
   if name in self.idx:
    from pack import unpack
    ix,b=unframe(payload(name));ix=np.frombuffer(ix,'<u2').astype('i')
    self.repairs[key]=ix,unpack((len(ix),self.dim),b)
 def stream(self,key):
  for i,sh,o,n in self.idx[key]:
   self.file.seek(o);data=self.file.read(n)
   if self.raw:w=np.frombuffer(data,'<f2').reshape(sh).astype('f')
   else:
    from pack import unpack
    if data[:1]==b'K':
     data=b'P'+frame(self.axis)+frame(data[1:1+4*sh[0]])+data[1+4*sh[0]:]
    if data[:1]==b'J':
     a=np.frombuffer(data,'<f2',sh[0],1).astype('<f4')
     data=b'P'+frame(self.axis)+frame(a.tobytes())+data[1+2*sh[0]:]
    w=unpack(sh,data)
    if key in self.repairs:
     ix,arr=self.repairs[key];loc=(ix>=i)&(ix<i+len(w));w[ix[loc]-i]=arr[loc]
   yield i,w
 def weight(self,k):return next(self.stream(k))[1]
 def norm(self,x,k):
  y=x-x.mean(-1,keepdims=True)
  return y/np.sqrt((y*y).mean(-1,keepdims=True)+1e-5)*self.weight(k+'.weight')+self.weight(k+'.bias')
 def linear(self,x,k,hook):
  w=self.weight(k+'.weight')
  if hook: w=hook(k+'.weight',w,x.reshape(-1,w.shape[1]))
  return (x.reshape(-1,w.shape[1])@w.T).reshape(*x.shape[:-1],-1)+self.weight(k+'.bias')
 def hidden(self,ids,hook=None):
  B,T=ids.shape[0],ids.shape[1]-1;inp=self.mapping[ids[:,:-1]] if hasattr(self,'mapping') else ids[:,:-1]
  if hasattr(self,'resume'):x=self.resume
  else:
   x=np.empty((B,T,self.dim),'f')
   for i,w in self.stream('gpt_neox.embed_in.weight'):
    mask=(inp>=i)&(inp<i+len(w));x[mask]=w[inp[mask]-i]
  hd=self.dim//self.heads; half=hd//8
  angles=np.arange(T)[:,None]*10000**(-np.arange(half)/half);angles=np.tile(angles,(1,2)).astype('f')
  def rot(q):
   a=q[...,:2*half];return np.concatenate([a*np.cos(angles)+np.concatenate([-a[...,half:],a[...,:half]],-1)*np.sin(angles),q[...,2*half:]],-1)
  for l in range(getattr(self,'start_layer',0),self.layers):
   k=f'gpt_neox.layers.{l}.'
   q,h,v=self.linear(self.norm(x,k+'input_layernorm'),k+'attention.query_key_value',hook).reshape(B,T,self.heads,3,hd).transpose(3,0,2,1,4)
   rq,rk=rot(q),rot(h)
   a=rq@rk.swapaxes(-1,-2)/np.float32(hd**.5)
   if hasattr(self,'cache_transform'):
    kc=self.cache_transform(rq,rk,l)
    a[:,:,112:]=rq[:,:,112:]@kc.swapaxes(-1,-2)/np.float32(hd**.5)
   a[:,:,np.triu_indices(T,1)[0],np.triu_indices(T,1)[1]]=-np.inf
   out=(softmax(a,-1)@v).transpose(0,2,1,3).reshape(B,T,self.dim)
   u=self.linear(self.norm(x,k+'post_attention_layernorm'),k+'mlp.dense_h_to_4h',hook)
   x=x+self.linear(out,k+'attention.dense',hook)+self.linear(.5*u*(1+erf(u/np.float32(2**.5))),k+'mlp.dense_4h_to_h',hook)
   if hasattr(self,"adjust"):x=self.adjust(l,x)
  return self.norm(x,'gpt_neox.final_layer_norm').reshape(-1,self.dim)
 def eval(self,ids):
  start=time.perf_counter();x=self.hidden(ids);y=ids[:,1:].ravel();y=self.mapping[y] if hasattr(self,'mapping') else y
  den=np.full(len(y),-np.inf);truth=np.zeros(len(y));top=den.copy();pred=np.zeros_like(y)
  for i,w in self.stream('embed_out.weight'):
   r=x@w.T;den=np.logaddexp(den,logsumexp(r,1));sel=(y>=i)&(y<i+len(w));truth[sel]=r[sel,y[sel]-i]
   a=r.max(1);pred=np.where(a>top,r.argmax(1)+i,pred);top=np.maximum(top,a)
  loss=(den-truth).reshape(len(ids),-1).mean(1)
  return dict(model=self.num,mode=self.mode,params=self.total,bytes=self.bytes,bpw=8*self.bytes/self.total,seconds=time.perf_counter()-start,loss=loss.tolist(),ppl=np.exp(loss.mean()),accuracy=float((pred==y).mean()),count=len(y))
def evaluate(num,mode,ds):
 m=Model(num,mode);ids=np.load(ds+'.npy');pieces=[m.eval(batch) for batch in np.array_split(ids,3 if num>=160 and len(ids)>8 else 1)];m.file.close()
 r=pieces[0].copy();r['loss']=sum([a['loss'] for a in pieces],[]);r['ppl']=np.exp(np.mean(r['loss']));r['count']=sum(a['count'] for a in pieces);r['accuracy']=sum(a['accuracy']*a['count'] for a in pieces)/r['count'];r['seconds']=sum(a['seconds'] for a in pieces)
 print({k:v for k,v in r.items() if k!='loss'},flush=True)
 json.dump(r,open(f'{num}_{mode}_{ds}.json','w'))
if __name__=='__main__':
 for opt in sys.argv[2:]:evaluate(int(sys.argv[1]),*opt.split(':'))
