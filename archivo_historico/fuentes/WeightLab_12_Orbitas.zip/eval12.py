"""Decode the selected streams and run all tokens. Shared decoding, separate hidden states."""
from env12 import *
from gemm11 import dot
from reader11 import read_tiny,input_rows
from choose12 import CODES
cfg=json.load(open('config.json'))
def packed(k):
 f=BANK/(k+'.pair')
 with f.open('rb') as q:
  dm=q.read(8);d,m=struct.unpack('<II',dm)
  assert [m,d]==info[k+'.weight'][3] and d%512==0
  perm=q.read(2*d);order=np.frombuffer(perm,'<u2').reshape(-1,512)
  assert np.array_equal(np.sort(order.ravel()),np.arange(d))
  lst=[]
  for _ in range(len(order)):
   a,b=struct.unpack('<II',q.read(8))
   pair=(q.read(a),q.read(b));assert len(pair[1])==b and 0<a<=b
   lst.append(pair)
  assert not q.read(1)
 return dm+perm,order,m,lst
def maskset():
 t=json.load(open('plans12.json'));mt=json.load(open('bytes12.json'))
 z=np.array([[int(a) for a in t['models'][c]['mask']] for c in CODES])
 assert z.shape==(len(CODES),t['units'])
 p=0;ans={}
 for l in range(28):
  for k in names(l):
   n=mt['body'][k]['d']//512
   ans[k]=z[:,p:p+n];p+=n
 assert p==z.shape[1]
 return ans
def serialize(head,lst,bits):
 yield head
 for p,i in zip(lst,bits,strict=True):
  d=p[i]
  yield struct.pack('<I',len(d));yield d
def digest(head,lst,bits):
 t=hashlib.sha256();n=0
 for part in serialize(head,lst,bits):
  t.update(part);n+=len(part)
 return [n,t.hexdigest()]
def matrix(x,k,masks,manifest,bias=None):
 pre,order,m,pairs=packed(k);d=order.size
 assert x.shape==(len(CODES),2048,d)
 output=np.empty((len(x),2048,m),'f')
 tag={}
 for i,bits in enumerate(masks[k]):tag.setdefault(tuple(bits.tolist()),[]).append(i)
 cache={};w=np.empty((d,m),'f')
 for bits,models in tag.items():
  identity=digest(pre,pairs,bits)
  for j,(ix,c) in enumerate(zip(order,bits,strict=True)):
   if (j,c) not in cache:cache[j,c]=e8.recover(pairs[j][c],(m,512)).T.copy()
   w[ix]=cache[j,c]
  for i in models:
   manifest[CODES[i]][k]=identity
   output[i]=dot(x[i],w)
 if bias is not None:output+=bias
 return output
def body(x,l,masks):
 n=len(CODES);tw=read_tiny(out,l);qk=names(l);pre=f'model.layers.{l}.'
 log={c:{} for c in CODES}
 a=norm(x,tw[pre+'input_layernorm.weight'],1e-6)
 q,k,v=[matrix(a,r,masks,log,tw[r+'.bias']) for r in qk[:3]]
 del a
 y=attention(q.reshape(-1,D),k.reshape(-1,512),v.reshape(-1,512),cfg,n*16,T).reshape(n,2048,D)
 del q,k,v
 x+=matrix(y,qk[3],masks,log)
 del y
 a=norm(x,tw[pre+'post_attention_layernorm.weight'],1e-6)
 g=matrix(a,qk[4],masks,log)
 for i in range(n):g[i]*=expit(g[i])
 g*=matrix(a,qk[5],masks,log)
 del a
 x+=matrix(g,qk[6],masks,log)
 del g
 assert np.isfinite(x).all()
 return x,log
def check(manifest):
 t=json.load(open('plans12.json'));meta=json.load(open('bytes12.json'))
 for f,d in meta['common'].items():
  p=out/f
  assert [p.stat().st_size,hashlib.file_digest(p.open('rb'),'sha256').hexdigest()]==d
 base=sum(v[0] for v in meta['common'].values())
 for c in CODES:
  assert len(manifest[c])==196
  used=base+sum(i[0] for i in manifest[c].values())
  assert used==t['models'][c]['bytes'] and used<=CAP
  print('serialized',c,used,used*8/P,flush=True)
def evaluate():
 masks=maskset()
 last=R/'latest.npz'
 if last.exists():
  with np.load(last) as f:
   assert str(f['key'])==hashlib.sha256(Path('plans12.json').read_bytes()).hexdigest()
   x=f['x'];i=int(f['i']);manifest=json.loads(str(f['manifest']))
 else:
  z=np.concatenate((np.load('test7.npy')[:8,:-1],np.load('extra.npy')[:8,:-1]))
  x=np.repeat(input_rows(out,z)[None],len(CODES),axis=0);i=-1
  manifest={c:{} for c in CODES}
 for l in range(i+1,28):
  t=time.monotonic();x,ap=body(x,l,masks)
  for c,v in ap.items():manifest[c].update(v)
  if l==22:
   np.save(R/'state23tmp.npy',x[CODES.index('G')]);(R/'state23tmp.npy').replace(R/'state23.npy')
  np.savez(R/'chk.npz',x=x,i=l,key=hashlib.sha256(Path('plans12.json').read_bytes()).hexdigest(),manifest=json.dumps(manifest));(R/'chk.npz').replace(last)
  print('BLOCK',l,round(time.monotonic()-t,2),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,np.sqrt(np.mean(x*x,axis=(1,2))),flush=True)
 check(manifest)
 json.dump(manifest,open('manifest12.json','w'),indent=1)
def export_model(c,directory):
 m=maskset();ix=CODES.index(c)
 manifest=json.load(open('manifest12.json'))
 dest=Path(directory);dest.mkdir(exist_ok=False,parents=True)
 meta=json.load(open('bytes12.json'))
 for name,expected in meta['common'].items():
  shutil.copyfile(out/name,dest/name)
  assert hashlib.file_digest(open(dest/name,'rb'),'sha256').hexdigest()==expected[1]
 for k in m:
  h,o,rows,pairs=packed(k)
  p=dest/(k+'.e8')
  with p.open('wb') as f:
   for s in serialize(h,pairs,m[k][ix]):f.write(s)
  assert [p.stat().st_size,hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()]==manifest[c][k]
 assert sum(p.stat().st_size for p in dest.iterdir())==json.load(open('plans12.json'))['models'][c]['bytes']
if __name__=='__main__':
 if len(sys.argv)>1:export_model(*sys.argv[1:])
 else:evaluate()
