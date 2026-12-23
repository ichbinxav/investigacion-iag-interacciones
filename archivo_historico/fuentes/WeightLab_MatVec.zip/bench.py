from build import *
fn=ct.CDLL('./mul.so').run
fn.argtypes=[P]*5+[ct.c_int]
fn.restype=None
dense=ct.CDLL("./mul.so").dense;dense.argtypes=[P]*3;dense.restype=None
f=open(os.getenv('WEIGHTS','pfour.bin'),'rb');f.seek(-4,2);l=int.from_bytes(f.read(4),'little');f.seek(-4-l,2)
idx=json.loads(D.decompress(f.read(l)))
rng=np.random.default_rng(42)
for layer in range(6):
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
 x=rng.normal(size=(64,512)).astype('f');y=np.empty(2048,'f')
 ptr=[p(q),p(s),p(book)];args=[(*ptr,p(v),p(y)) for v in x]
 methods=[lambda j:w@x[j],lambda j:fn(*args[j],0),lambda j:fn(*args[j],1)]
 da=[(p(w),p(v),p(y)) for v in x];methods.append(lambda j:dense(*da[j]))
 ref=x.astype('d')@w.astype('d').T
 for m,h in enumerate(methods):
  out=[]
  for j in range(64):
   z=h(j);out.append(y.copy() if m else z)
  print(layer,m,np.linalg.norm(out-ref)/np.linalg.norm(ref))
 times=[[] for h in methods]
 for rep in range(15):
  for m in rng.permutation(4):
   h=methods[m];t=time.perf_counter()
   for j in range(64):h(j)
   times[m].append((time.perf_counter()-t)*1e6/64)
 print('us',np.median(times,axis=1))
