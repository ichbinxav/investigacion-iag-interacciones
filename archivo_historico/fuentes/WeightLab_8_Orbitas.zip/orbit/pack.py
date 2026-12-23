from model import *
import gptq
from scipy.linalg import eigh
def coded(q):
 e=q.ravel();c=np.zeros(e.size,np.uint8)
 return encode(e,c,hist(e,c,1))
def uncoded(b,sh):
 return decode(b,np.zeros(np.prod(sh),np.uint8),1).reshape(sh)
NF=np.array([-1,-.6961928,-.5250731,-.3949175,-.2844414,-.1847734,-.09105,0,.07958,.16093,.24611,.337915,.44071,.56262,.72296,1],np.float32)
def nf4(x):
 g=x.reshape(-1,128);s=np.maximum(np.max(abs(g),1),1e-7).astype('<f2')
 q=np.searchsorted((NF[1:]+NF[:-1])/2,g/s[:,None]).astype(np.uint8)
 return b'N'+frame(z(s.tobytes()))+coded(q)
def affine(q,s,zero):
 # store the actual integer offset in the entropy-coded symbols
 u=(q.reshape(-1,128)+16-zero.reshape(-1,1)).astype(np.uint8)
 return b'G'+frame(z(s.tobytes()))+coded(u)
def unpack(sh,b):
 tag=b[0:1];b=b[1:]
 if tag==b'O':
  n=b[0];b=b[1:];assert sh[1]%n==0
  w=np.empty(sh,'f');width=sh[1]//n
  for j in range(n):
    part,b=unframe(b)
    w[:,j*width:(j+1)*width]=unpack((sh[0],width),part)
  assert len(b)==0
  return w
 if tag==b'E':
  from e8 import recover
  return recover(b,sh)
 if tag==b'R':
  uv,b=unframe(b);p=np.frombuffer(uv,'<f2').astype('f');return unpack(sh,b)+np.outer(p[:sh[0]],p[sh[0]:])
 if tag==b'T':
  from sparse import dense
  return dense(sh,b)
 if tag==b'F':return np.frombuffer(b,'<f2').reshape(sh).astype('f')
 if tag==b'P':
  u,b=unframe(b);a,b=unframe(b);u=np.frombuffer(u,'<f4').reshape(-1,sh[1]);a=np.frombuffer(a,'<f4').reshape(sh[0],-1)
  w=unpack(sh,b)
  return w+(a-w@u.T)@u
 if tag==b'C':
  h,b=unframe(b);basis=np.frombuffer(h,'<f4').reshape(-1,sh[1])
  return unpack(sh,b)+basis
 if tag==b'S':
  h,b=unframe(b);scale=np.frombuffer(h,'<f4')
  return unpack(sh,b)/scale
 if tag==b'B':
  t,b=unframe(b);s=np.frombuffer(D.decompress(t),'<f2').astype('f')
  return ((np.unpackbits(np.frombuffer(b,'uint8')).reshape(len(s),-1).astype('f')*2-1)*s[:,None]).reshape(sh)
 if tag==b'V':
  t,b=unframe(b);s=np.frombuffer(D.decompress(t),'<f2').astype('f')
  c,b=unframe(b);book=np.frombuffer(c,'<f4');q=uncoded(b,sh)
  return (book[q.reshape(len(s),-1)]*s[:,None]).reshape(sh)
 if tag==b'Z':return np.zeros(sh,'f')
 assert tag in (b'G',b'N')
 t,b=unframe(b);s=np.frombuffer(D.decompress(t),'<f2').astype('f')
 q=uncoded(b,sh);v=(q.astype('f')-16) if tag==b'G' else NF[q]
 return (v.reshape(-1,128)*s[:,None]).reshape(sh)
def projection(w,u,fn):
 a=w@u.T;res=w-a@u
 return b'P'+frame(u.tobytes())+frame(a.tobytes())+fn(res)
def scalar(w,levels):
 if levels==2:
  g=w.reshape(-1,128);s=np.mean(abs(g),1).astype('<f2')
  return b'B'+frame(z(s.tobytes()))+np.packbits(g>0).tobytes()
 book=np.array({3:[-1.22,0,1.22],4:[-1.51,-.453,.453,1.51],5:[-1.724,-.764,0,.764,1.724],8:[-2.152,-1.344,-.756,-.245,.245,.756,1.344,2.152]}[levels],'f')
 g=w.reshape(-1,128);s=np.maximum(np.sqrt((g*g).mean(1)),1e-7)
 for _ in range(2):
  q=np.searchsorted((book[1:]+book[:-1])/2,g/s[:,None]).astype('uint8');v=book[q]
  s=(g*v).sum(1)/np.maximum((v*v).sum(1),1e-12);s=np.maximum(s,1e-7)
 return b'V'+frame(z(s.astype('<f2').tobytes()))+frame(book.tobytes())+coded(q)
class Writer:
 def __init__(self,num,mode):
  self.name=f'{num}_{mode}.bin';self.f=open(self.name,'wb');self.idx=[];self.n=0
 def add(self,key,i,sh,b):
  self.idx.append([key,i,sh,self.f.tell(),len(b)]);self.f.write(b);self.n+=int(np.prod(sh))
 def finish(self):
  ix=z(json.dumps(self.idx).encode());self.f.write(ix+struct.pack('<I',len(ix)));self.f.close()
  print(self.name,self.n,os.path.getsize(self.name)*8/self.n,flush=True)
def build(num,modes):
 m=Model(num,'fp');cal=np.load('cal.npy')[:6 if num==410 else 12]
 writers={mode:Writer(num,mode) for mode in modes}
 def hook(k,w,x):
  import gc; gc.collect();ct.CDLL(None).malloc_trim(0)
  if num==410 and w.shape[1]>2048:
   pieces={mode:[] for mode in writers}
   for j in (0,2048):
    v=w[:,j:j+2048];t=x[:,j:j+2048];h=t.T@t;h/=len(t);r=gptq.factor(h)
    for mode in writers:
     if mode.startswith('l'):
      import flex
      pieces[mode].append(flex.quant(v,h,levels=int(mode[1:]),R=r))
     elif mode!='nf':pieces[mode].append(gptq.quant(v,h,bits=int(mode[-1]),R=r))
   for mode,out in writers.items():
    b=affine(*(np.concatenate(arr,axis=1) for arr in zip(*pieces[mode]))) if mode!='nf' else nf4(w)
    out.add(k,0,w.shape,b)
   return w
  h=x.T@x;h/=len(x);r=None
  for mode,out in writers.items():
   if mode=='nf':b=nf4(w)
   else:
    if r is None:r=gptq.factor(h);h=np.broadcast_to(np.float32(0),r.shape)
    if mode.startswith('l'):
     import flex
     b=affine(*flex.quant(w,h,levels=int(mode[1:]),R=r))
    else:b=affine(*gptq.quant(w,h,bits=int(mode[-1]),R=r))
   out.add(k,0,w.shape,b)
  if 'h_to_4h' in k:print('encoded',k,[round(out.f.tell()*8/out.n,4) for out in writers.values()],flush=True)
  return w
 x=m.hidden(cal,hook)
 u=eigh(x.T@x,subset_by_index=[m.dim-1,m.dim-1])[1].T.copy();np.save(str(num)+'_dir.npy',u)
 print('share',float(((x@u.T)**2).sum()/(x*x).sum()),flush=True)
 for k in m.idx:
  if len(m.idx[k][0][1])==2 and 'embed' not in k:continue
  for i,w in m.stream(k):
   if w.ndim==1: b=b'F'+w.astype('<f2').tobytes()
   elif k=='embed_out.weight':b=projection(w,u,nf4)
   else:b=nf4(w)
   for out in writers.values():out.add(k,i,w.shape,b)
 for out in writers.values():
  assert out.n==m.total;out.finish()
if __name__=='__main__':build(int(sys.argv[1]),sys.argv[2:])
