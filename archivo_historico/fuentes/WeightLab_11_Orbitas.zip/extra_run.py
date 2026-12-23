"""Re-evaluate targeted changes in blocks 22..26, with a duplicate endpoint."""
from prefix11 import prefix,prefix_file
from evaluate import *
from extra_plan import plans
from contrast11 import measure
def set_masks(rec):
 ix=json.load(open('index.json'))
 return {k:np.array([t=='1' for t in rec['masks'].get(k,v['which'][15])]) for k,v in ix['projections'].items()}
def export_extra(code,dest):
 import shutil
 ix=json.load(open('index.json'))
 rec=next(x for x in plans() if x['name']==code)
 masks=set_masks(rec)
 dest=Path(dest);dest.mkdir(exist_ok=False,parents=True)
 for name,(n,d) in ix['common'].items():
  shutil.copyfile(out/name,dest/name)
  assert hashlib.file_digest(open(dest/name,'rb'),'sha256').hexdigest()==d
 for k,v in ix['projections'].items():
  p=dest/(k+'.e8')
  with p.open('wb') as f:
   for q in pieces(k,masks[k]):f.write(q)
  assert p.stat().st_size==v['low']+np.dot(v['delta'],masks[k].astype('i'))
 assert sum(f.stat().st_size for f in dest.iterdir())==rec['bytes']
def targeted(split):
 if not prefix_file(split).exists():prefix(split)
 plan=plans();ms=[set_masks(v) for v in plan]
 x=[np.load(prefix_file(split))]*len(plan)
 assert x[0].shape==(N,D)
 parent=[0]*len(plan)
 for l in range(22,28):
  t=time.monotonic();tw=read_tiny(out,l)
  # If either the input history or the current matrix choices differ,
  # the output must be recomputed. The input is copied before every block.
  visited={};next_x=[None]*len(plan);keys=names(l)
  for j,mask in enumerate(ms):
   tag=(parent[j],tuple(mask[k].tobytes() for k in keys))
   if tag not in visited:
    visited[tag]=j
    next_x[j]=block(x[j].copy(),l,T,tw,cfg,lambda k:loadstripe(k,mask[k]))
   next_x[j]=next_x[visited[tag]]
   parent[j]=visited[tag]
  x=next_x
  print('suffix',split,l,len(visited),round(time.monotonic()-t,2),flush=True)
 x=np.stack(x)
 assert np.isfinite(x).all()
 with np.load(R/(split+'.npz')) as file:
  assert int(file['l'])==27 and file['candidates'][-1]==15
  hidden_diff=float(np.max(abs(file['x'][-1]-x[-1])))
 print('Max difference of duplicate final states',hidden_diff,flush=True)
 w=tw['model.norm.weight']
 for j in range(len(x)):x[j]=norm(x[j],w,1e-6)
 y=ids[6:,1:].ravel() if split=='main' else np.load('extra.npy')[:8,1:].ravel()
 loss=measure(x,y,False)
 buf=np.load('sweep_'+split+'.npz')
 diff=np.max(abs(buf['loss'][-1]-loss[-1]))
 print('duplicate token losses',split,diff,'PPL',np.exp(loss.mean(1)),flush=True)
 assert diff<.002
 np.savez('refine_'+split+'.npz',labels=y,loss=loss,options=[r['name'] for r in plan],hidden_max=hidden_diff)
if __name__=='__main__':
 if sys.argv[1]=='export':export_extra(*sys.argv[2:])
 else:targeted(sys.argv[1])
