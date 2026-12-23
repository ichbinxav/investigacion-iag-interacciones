"""Small consistency checks for the exact representation chosen by the sweep."""
from evaluate import *
from path11 import *
from reader11 import sample,logits
from concurrent.futures import ThreadPoolExecutor
def check_selections():
 mask,sizes=choices()
 ix=json.load(open('index.json'))
 layers=[]
 for l in range(28):
  nb=branches(mask,l,range(16))
  prefixes={}
  for j in range(16):
   prefix=tuple(ix['projections'][key]['which'][j] for i in range(l+1) for key in names(i))
   prefixes.setdefault(prefix,j)
  assert list(prefixes.values())==nb.tolist()
  layers.append(len(nb))
 assert layers==[int(s[2]) for line in open(R/'eval.log') if (s:=line.split()) and s[0]=='BLOCK'][:28]
 wc=[]
 for j in range(16):
  group=[]
  for l in range(28):
   size=0
   for name in names(l):
    data=ix['projections'][name];size+=data['variants'][data['which'][j]][0]
   group.append(size*8/(6525288448//28))
  wc.append(group)
 json.dump(dict(prefix_counts=layers,body_equivalents=sum(layers),full=28*16,per_layer_core_bpw=wc),open('shared.json','w'),indent=2)
 print('sharing',layers,sum(layers),flush=True)
def all_inputs():
 # Validate that the independent reconstruction uses exactly the archived inputs.
 with np.load(R/'input.npz') as z:assert np.array_equal(input_rows(out,ids[6:,:-1]),z['y'])
 # All E8 octets will be decoded for the real scores. Compare export/read paths additionally.
def replay(j,dest):
 import shutil
 stats=np.load('sweep_main.npz')
 xx=ids[6:7,:-1];y=ids[6:7,1:].ravel()
 dest=Path(dest);dest.mkdir(exist_ok=False)
 ix=json.load(open('index.json'));sizes=[0]
 def validate(name,p,digest):
  with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
  assert [p.stat().st_size,h]==digest,name
  sizes[0]+=p.stat().st_size
 for name,digest in ix['common'].items():
  p=dest/name
  os.link(out/name,p)
  validate(name,p,digest)
 x=input_rows(dest,xx)
 for l in range(28):
  tw=read_tiny(dest,l)
  for k in names(l):
   v=ix['projections'][k];tag=v['which'][j]
   p=dest/(k+'.e8')
   with p.open('wb') as f:
    for s in pieces(k,[c=='1' for c in tag]):f.write(s)
   validate(k,p,v['variants'][tag])
  from reader11 import block,read_array
  x=block(x,l,T,tw,cfg,lambda k:read_array(dest,k))
  for k in names(l):(dest/(k+'.e8')).unlink()
 assert sizes[0]==ix['total'][j]
 x=norm(x,tw['model.norm.weight'],1e-6)
 z=np.hstack(list(logits(dest,x)))
 from scipy.special import logsumexp
 loss=logsumexp(z.astype('d'),axis=1)-z[np.arange(T),y]
 d=abs(loss-stats['loss'][j,:T])
 ret=dict(index=j,n=T,total=sizes[0],max_diff=float(d.max()),mean_diff=float(d.mean()),changed=int(np.sum(z.argmax(1)!=stats['pred'][j,:T])))
 print('Export and replay',ret,flush=True)
 json.dump(ret,open('replayed.json','w'),indent=2)
 for name in ix['common']:(dest/name).unlink()
 dest.rmdir()
 assert d.max()<.002
if __name__=='__main__':
 all_inputs()
 check_selections()
 q=json.load(open('outcomes.json'))
 replay(q['pareto']['lowest_nll']['index'],R/'single_test')
