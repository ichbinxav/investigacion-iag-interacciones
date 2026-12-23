from codec import encode,decode
import numpy as np,struct,json,os,time
from pathlib import Path
from scipy.special import expit,softmax
hdr=Path('header').read_bytes();off=8+int.from_bytes(hdr[:8],'little');meta=json.loads(hdr[8:off])
prefix='model.layers.0.'
parts={k[len(prefix):]:v for k,v in meta.items() if k.startswith(prefix)}
N=sum(np.prod(h['shape']) for h in parts.values())
def get(lo,hi):
 step=67108864;z=bytearray()
 while lo<hi:
  i,a=divmod(lo,step);d=min(step-a,hi-lo)
  with open('chunk%d'%i,'rb') as f:f.seek(a);b=f.read(d);assert len(b)==d
  z.extend(b);lo+=d
 return z
def bf(b):return (np.frombuffer(b,'<u2').astype('u4')<<16).view('f')
def source(k):
 a,b=parts[k]['data_offsets'];return get(a+off,b+off)
def inputs():
 ids=np.load('fair20.npz')['seq'][:,:24].ravel()
 return np.stack([bf(get(off+int(i)*7168,off+(int(i)+1)*7168)) for i in ids])
def encode_block(bits):
 path='block%d.bin'%bits
 with open(path,'wb') as f:
  f.write(struct.pack('<4sII',b'QW26',bits,0))
  for k,h in parts.items():
   raw=source(k)
   if len(h['shape'])==1:f.write(raw);continue
   b=bits if 'mlp' in k else 4
   for j in range(0,len(raw),2**22):
    _,buf=encode(bf(raw[j:j+2**22]),b,False,4)
    f.write(buf.tobytes())
   print(k,f.tell(),flush=True)
class Layer:
 def __init__(self,path=None):
  self.path=path;self.map={};self.corr={}
  if not path:return
  with open(path,'rb') as f:
   tag,bits,r=struct.unpack('<4sII',f.read(12));assert tag==b'QW26'
   for k,h in parts.items():
    n=int(np.prod(h['shape']));b=bits if 'mlp' in k else 4
    size=n*2 if len(h['shape'])==1 else (n//128)*(16*b+2)
    self.map[k]=(f.tell(),b,size);f.seek(size,1)
   if r:
    for k in ('self_attn.o_proj','mlp.down_proj'):
     m,d=parts[k+'.weight']['shape']
     self.corr[k]=(np.frombuffer(f.read(d*r*2),'<f2').reshape(d,r).astype('f'),np.frombuffer(f.read(r*m*2),'<f2').reshape(r,m).astype('f'))
   assert not f.read(1)
 def weight(self,k):
  shape=parts[k]['shape']
  if not self.path:return bf(source(k)).reshape(shape)
  pos,b,n=self.map[k]
  with open(self.path,'rb') as f:
   f.seek(pos)
   if len(shape)==1:return bf(f.read(n))
   v=np.empty(int(np.prod(shape)),'f');step=16*b+2
   for j in range(0,len(v),128*4096):
    buf=np.frombuffer(f.read(min(4096,(len(v)-j)//128)*step),'u1').reshape(-1,step)
    v[j:j+128*4096]=decode(buf,b,False).ravel()
   return v.reshape(shape)
 def run(self,x,teacher=None,joint=True,r=52):
  hist={};params=[]
  def norm(k,x):return x/np.sqrt((x*x).mean(1,keepdims=True)+1e-6)*self.weight(k+'.weight')
  def proj(k,z):
   w=self.weight(k+'.weight');o=z@w.T
   if k+'.bias' in parts:o+=self.weight(k+'.bias')
   if k in ('self_attn.o_proj','mlp.down_proj'):
    if teacher is not None:
     a=z[:480];y=teacher[k][:480]-o[:480] if joint else a@(Layer().weight(k+'.weight')-w).T
     K=a@a.T;reg=np.trace(K)/480*.15
     M=np.linalg.solve(K+np.eye(480,dtype='f')*reg,y)
     _,V=np.linalg.eigh((K@M)@(K@M).T);basis=V[:,-r:]
     R=np.linalg.qr((K@M).T@basis)[0]
     A=(a.T@(M@R)).astype('<f2');B=R.T.astype('<f2');params.extend([A,B]);o+=(z@A.astype('f'))@B.astype('f')
    elif k in self.corr:
     A,B=self.corr[k];o+=(z@A)@B
    hist[k]=o.copy()
   return o
  v=norm('input_layernorm',x)
  q,k,t=[proj('self_attn.'+z+'_proj',v).reshape(-1,24,h,128).transpose(0,2,1,3) for z,h in [('q',28),('k',4),('v',4)]]
  a=np.arange(24)[:,None]*1e6**(-np.arange(64)/64);a=np.tile(a,(1,2)).astype('f')
  def rot(z):return z*np.cos(a)+np.concatenate([-z[...,64:],z[...,:64]],-1)*np.sin(a)
  scores=rot(q)@np.repeat(rot(k),7,1).swapaxes(-1,-2)/np.float32(np.sqrt(128))
  scores[:,:,np.triu_indices(24,1)[0],np.triu_indices(24,1)[1]]=-np.inf
  y=(softmax(scores,axis=-1)@np.repeat(t,7,1)).transpose(0,2,1,3).reshape(-1,3584)
  x=x+proj('self_attn.o_proj',y)
  v=norm('post_attention_layernorm',x)
  gate=proj('mlp.gate_proj',v);h=(gate*expit(gate))*proj('mlp.up_proj',v)
  x=x+proj('mlp.down_proj',h)
  return x,hist,params
def main():
 x=inputs();ref,teacher,_=Layer().run(x);np.save('ref.npy',ref)
 results={};losses={}
 def evaluate(name,p,check=None):
  v,h,_=Layer(p).run(x)
  if check is not None:assert np.max(abs(check-v))<1e-4
  y=v[480:];z=ref[480:];err=y-z
  losses[name]=(err**2).reshape(21,-1).mean(1)
  results[name]=[float(t) for t in (os.stat(p).st_size*8/N,np.mean(err**2),np.linalg.norm(err)/np.linalg.norm(z),np.mean(np.sum(y*z,1)/(np.linalg.norm(y,axis=1)*np.linalg.norm(z,axis=1))))]
  print(name,N,results[name],flush=True);json.dump(results,open('metrics.json','w'),indent=2);np.savez('errors.npz',**losses)
 for b in (4,2):
  encode_block(b);evaluate('base'+str(b),'block%d.bin'%b)
 for joint in (False,True):
  k='coupled' if joint else 'local';v,_,params=Layer('block2.bin').run(x,teacher,joint)
  p=k+'.bin'
  with open(p,'wb') as f:
   f.write(struct.pack('<4sII',b'QW26',2,52));f.write(Path('block2.bin').read_bytes()[12:])
   for a in params:f.write(a.tobytes())
  assert os.stat(p).st_size*8/N<=2.5
  evaluate(k,p,v)
if __name__=='__main__':main()
