from blocks import *
from paths import src
def inputs():
 ids=np.vstack([np.load('test7.npy')[:8],np.load('extra.npy')[:8]])
 x=read_emb(ids[:,:-1],False)[0]
 past=np.load('past12.npz')['ids'][:,:-1].flatten()
 b=np.empty((len(past),D),'f')
 for i in range(3):
  v=np.memmap(src/f'E{i}','<f2','r').reshape(-1,D)
  sel=past//8192==i;b[sel]=v[past[sel]%8192]
 return np.vstack([x,b])
def matched(clean):
 x=inputs()
 with np.load(out/'tiny.npz') as z:tiny={k:t.astype('f') for k,t in z.items()}
 path=src/'for4'
 lib=C.CDLL('./kernel.so')
 lib.unpack.argtypes=[C.c_void_p]*3+[C.c_int]*2
 def big(k):
  i,a,b,sh=info[k]
  _,base,_,p=next(t for t in spans(l) if t[0]==i)
  return np.memmap(path/p,'<u4','r',offset=a-base,shape=tuple(sh))
 def linear(k,x):
  q=big(k+'.qweight');s=read(k+'.scales')
  g=big(k+'.g_idx');z=big(k+'.qzeros')
  assert np.all(z==0x77777777) and np.all(g==np.arange(len(g))//128)
  n,d=q.shape
  buf=struct.pack('<II',n,d)+q.tobytes()+s.tobytes()
  records[k]=[len(buf),hashlib.sha256(buf).hexdigest()]
  a=np.frombuffer(buf,'<u4',n*d,8);sc=np.frombuffer(buf,'<f2',s.size,8+4*n*d)
  y=np.zeros((len(x),d),'f')
  for j in range(0,n*8,2048):
   w=np.empty((min(n*8-j,2048),d),'f')
   lib.unpack(a[j//8*d:].ctypes.data,sc[j//128*d:].ctypes.data,w.ctypes.data,len(w),d)
   y+=x[:,j:j+len(w)]@w
   del w
  if k+'.bias' in tiny:y+=tiny[k+'.bias']
  return y
 records={}
 start=0
 if (out/'matched.npz').exists():
  with np.load(out/'matched.npz') as z:x=z['x'];start=int(z['l'])+1;records=json.loads(str(z['records']))
 for l in range(start,28):
  for *_,p in spans(l):wait(path/p);check(path/p)
  t=time.monotonic()
  k=f'model.layers.{l}.'
  a=norm(x,tiny[k+'input_layernorm.weight'],1e-6)
  q,h,v=[linear(k+'self_attn.'+p+'_proj',a) for p in 'qkv']
  y=np.vstack([attention(q[:-96],h[:-96],v[:-96],cfg,16,128),attention(q[-96:],h[-96:],v[-96:],cfg,4,24)])
  x+=linear(k+'self_attn.o_proj',y)
  del y,q,h,v
  a=norm(x,tiny[k+'post_attention_layernorm.weight'],1e-6)
  u=linear(k+'mlp.gate_proj',a)
  u*=expit(u)
  u*=linear(k+'mlp.up_proj',a)
  x+=linear(k+'mlp.down_proj',u)
  del u,a
  valid(x)
  np.savez(out/'mcnext.npz',x=x,l=l,records=json.dumps(records))
  (out/'mcnext.npz').replace(out/'matched.npz')
  print(l,round(time.monotonic()-t,2),np.std(x),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
  (out/f'ctrl{l}').touch()
  if clean:
   for *_,p in spans(l):(path/p).unlink()
 json.dump(records,open('matched_sizes.json','w'),indent=2)
if __name__=='__main__':matched('--clean' in sys.argv)
