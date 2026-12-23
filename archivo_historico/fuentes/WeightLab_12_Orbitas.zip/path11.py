"""One physical precision option is selected per input stripe, never both."""
from common import *
from dataclasses import dataclass
from functools import lru_cache
import hashlib
proj=['self_attn.'+p+'_proj' for p in 'qkvo']+['mlp.'+p+'_proj' for p in ('gate','up','down')]
schedule=list(range(24))+[27,24,25,26]
names=lambda l:[f'model.layers.{l}.'+p for p in proj]
fmt=dict(version=11,network='Qwen2.5-7B-Instruct',P=P,layout='per matrix <II: d,m, uint16[d] order; for each 512 stripe <I length then e8.recover(m,512)',codec='E8 rANS little endian',vocab='E0..E18, H0..H18, 8192 rows max',small='s0..s27 .npz uint16 BF16',scale='FP16 per stripe row and column',activation='float32')
def fmtfile():put(out/'format.json',json.dumps(fmt,sort_keys=True).encode())
def commonfiles():
 return ['config.json','tokenizer_config.json','tokenizer.json','generation_config.json','format.json']+[f's{l}.npz' for l in range(28)]+[f'{k}{j}.e8' for k in ('E','H') for j in range(19)]
@lru_cache(None)
def meta(k):
 path=out/(k+'.pair')
 with open(path,'rb') as f:
  d,m=struct.unpack('<II',f.read(8))
  assert [m,d]==info[k+'.weight'][3] and d%512==0
  order=np.frombuffer(f.read(2*d),'<u2').reshape(-1,512)
  assert np.array_equal(np.sort(order.ravel()),np.arange(d))
  chunks=[]
  for _ in range(d//512):
   a,b=struct.unpack('<II',f.read(8));assert a<=b and a
   chunks.append((f.tell(),a,b));f.seek(a+b,1)
  assert f.tell()==path.stat().st_size
 return path,order,m,chunks
def base(k):
 path,order,m,rows=meta(k)
 return 8+order.size*2+sum(a+4 for _,a,b in rows)
def units(l):
 # K,V, O, Q, then down and the gated MLP. Ties in length are identical.
 for j in (1,2,3,0,6,4,5):
  k=names(l)[j]
  for i,(_,a,b) in enumerate(meta(k)[3]):
   if b>a:yield k,i,b-a
def load(j):
 S=sum((out/f).stat().st_size for f in commonfiles())
 return S+sum(base(k) for l in range(28) for k in names(l))
def choices(last=27):
 # Lock early prefixes to the increments above 2.5. At the end,
 # reallocate the measured slack in the common base to boundary layers.
 used=np.zeros(16,dtype=np.int64)
 masks={}
 total=load(0) if last>=24 else None
 if total is not None:assert total<=targets[0],(total,targets[0])
 for l in schedule:
  if l>=24 and last<24 or (l>last and l<24):break
  cap=targets-(targets[0] if l<24 else total)
  for k in names(l):masks[k]=np.zeros((16,len(meta(k)[3])),bool)
  for k,i,delta in units(l):
   upgrade=np.logical_and.accumulate((used+delta<=cap)[::-1])[::-1]
   # Prefix in cost, skip expensive stripes if a cheaper one still fits.
   assert np.all(np.diff(upgrade.astype('i'))>=0),k
   masks[k][:,i]=upgrade
   used+=upgrade*delta
 if total is None:return masks,used
 return masks,used+total
def pieces(k,mask):
 path,order,m,rows=meta(k)
 assert len(rows)==len(mask)
 with open(path,'rb') as f:
  yield f.read(8+order.size*2)
  for high,(off,a,b) in zip(mask,rows):
   n=b if high else a
   f.seek(off+(a if high else 0))
   z=f.read(n);assert len(z)==n
   yield struct.pack('<I',n)+z
def payload(k,mask):
 return b''.join(pieces(k,mask))
def index():
 masks,cost=choices()
 assert np.all(cost<=targets) and np.all(np.diff(cost)>0)
 print('BpW',cost*8/P,'slack',targets-cost)
 cf={}
 for f in commonfiles():
  path=out/f
  with path.open('rb') as h:cf[f]=[path.stat().st_size,hashlib.file_digest(h,'sha256').hexdigest()]
 files={};p=0
 for l in range(28):
  for k in names(l):
   path,order,m,rows=meta(k)
   p+=order.size*m
   variants={};maps=[]
   for mask in masks[k]:
    sign=''.join('1' if t else '0' for t in mask)
    if sign not in variants:
     h=hashlib.sha256();n=0
     for z in pieces(k,mask):n+=len(z);h.update(z)
     variants[sign]=[n,h.hexdigest()]
    maps.append(sign)
   files[k]=dict(variants=variants,which=maps,low=base(k),delta=[b-a for _,a,b in rows])
 assert p==6525288448
 for i in range(16):
  assert sum(v[0] for v in cf.values())+sum(t['variants'][t['which'][i]][0] for t in files.values())==cost[i]
 report=dict(parameters=P,total=cost.tolist(),maximum=targets.tolist(),common=cf,projections=files)
 json.dump(report,open('index.json','w'),indent=1)
def export_model(j,dest):
 import shutil
 ix=json.load(open('index.json'))
 dest=Path(dest);dest.mkdir(parents=True,exist_ok=False)
 for name,(n,d) in ix['common'].items():
  shutil.copyfile(out/name,dest/name)
  assert hashlib.file_digest(open(dest/name,'rb'),'sha256').hexdigest()==d
 for k,v in ix['projections'].items():
  tag=v['which'][j]
  b=payload(k,[c=='1' for c in tag])
  assert [len(b),hashlib.sha256(b).hexdigest()]==v['variants'][tag]
  (dest/(k+'.e8')).write_bytes(b)
 assert sum(f.stat().st_size for f in dest.iterdir())==ix['total'][j]
if __name__=='__main__':
 fmtfile()
 if len(sys.argv)>1:export_model(int(sys.argv[1])-25,sys.argv[2])
 else:index()
