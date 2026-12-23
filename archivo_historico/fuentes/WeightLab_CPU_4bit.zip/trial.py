from build import *
fn=ct.CDLL('./mul.so').run
fn.argtypes=[P]*5+[ct.c_int]
fn.restype=None
dense=ct.CDLL("./mul.so").dense;dense.argtypes=[P]*3;dense.restype=None
f=open(os.getenv('WEIGHTS','pfour.bin'),'rb');f.seek(-4,2);l=int.from_bytes(f.read(4),'little');f.seek(-4-l,2)
idx=json.loads(D.decompress(f.read(l)))
rng=np.random.default_rng(42)
for layer in [int(sys.argv[1])]:
 W=[];Q=[];A=[];C=[]
 for name,i,sh,b,o,n in idx:
  if name!=f'gpt_neox.layers.{layer}.mlp.dense_h_to_4h.weight':continue
  f.seek(o);d=f.read(n);W.append(unpack(d,sh,b))
  sc,d=unframe(d);labels,d=unframe(d);bk,r=unframe(d)
  s=np.frombuffer(sc[1:] if sc[0]==48 else D.decompress(sc[1:]),'<f2').astype('f')
  c=np.unpackbits(np.frombuffer(labels,np.uint8))[:len(s)]
  book=np.frombuffer(bk,'<f4')
  q=decode(r,np.repeat(c,128),2).reshape(-1,128)
  Q.append(q[:,:64]+16*q[:,64:]);A.append(s);C.append(c)
 w=np.vstack(W);q=np.vstack(Q);s=np.concatenate(A+C).astype('f')
 del W,Q
 ct.CDLL('./glue.so',mode=ct.RTLD_GLOBAL)
 gg=ct.CDLL('./gg.so').gg;gg.argtypes=[ct.c_int,P,P,P];gg.restype=ct.c_float
 W=np.load(f'w{layer}.npy');x=np.load(f'hold{layer}.npy');cal=np.load(f'cal{layer}.npy')
 ref=x@W.T;norm=np.linalg.norm(ref)
 y=np.empty(2048,'f');args=[(p(q),p(s),p(book),p(v),p(y),1) for v in x]
 methods=[lambda j:fn(*args[j])]
 names=['WL','Q4_0','Q4_K','IQ4_NL','IQ4_XS','dense']
 bufs=np.zeros((4,W.size),np.uint8);bits=[4.501]
 for m,buf in enumerate(bufs):
  bits.append(gg(m,p(buf),p(W),None))
  a=[(m,p(buf),p(v),p(y)) for v in x];methods.append(lambda j,a=a:gg(*a[j]))
 a=[(p(W),p(v),p(y)) for v in x];methods.append(lambda j:dense(*a[j]));bits.append(32)
 times=[[] for _ in methods];errs=[]
 for m,h in enumerate(methods):
  out=np.empty_like(ref)
  for j in range(len(x)):h(j);out[j]=y
  errs.append(100*np.linalg.norm(out-ref)/norm)
  if not m:assert np.allclose(out,x@w.T,atol=.0002,rtol=.0002)
 for rep in range(11):
  for m in rng.permutation(len(methods)):
   h=methods[m];t=time.perf_counter_ns()
   for j in range(64):h(j)
   times[m].append((time.perf_counter_ns()-t)/64000)
 for m,name in enumerate(names):print(layer,name,bits[m],errs[m],np.median(times[m]),*times[m],flush=True)
 if os.getenv("EXTRA"):exec(open("extra.py").read())
