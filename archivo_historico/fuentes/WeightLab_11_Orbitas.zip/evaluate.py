from path11 import *
from reader11 import read_tiny,decode
from reader11 import block,input_rows
import io
cfg=json.load(open('config.json'))
def loadstripe(k,mask):
 path,order,m,rows=meta(k)
 y=np.empty((order.size,m),'f')
 with path.open('rb') as f:
  for ix,high,(off,a,b) in zip(order,mask,rows,strict=True):
   f.seek(off+(a if high else 0))
   z=f.read(b if high else a)
   y[ix]=e8.recover(z,(m,512)).T
 return y
def signature(masks,l,j):
 return b''.join(masks[k][j].tobytes() for k in names(l))
def branches(masks,l,candidates):
 # Each later boundary refines the partition induced by previous layers.
 split=set([0])
 for a in range(l+1):
  for i in range(1,len(candidates)):
   if signature(masks,a,candidates[i])!=signature(masks,a,candidates[i-1]):split.add(i)
 return np.array(sorted(split))
def step(x,l,ids,ix,mask,tw,size):
 # Group together successive candidates with identical weights at this layer.
 start=0
 while start<len(ix):
  end=start+1;j=ids[ix[start]]
  while end<min(len(ix),start+size) and signature(mask,l,j)==signature(mask,l,ids[ix[end]]):end+=1
  batch=x[start:end].reshape(-1,D)
  block(batch,l,T,tw,cfg,lambda k:loadstripe(k,mask[k][j]))
  start=end
 assert np.isfinite(x).all()
def evaluate(split='main',cs=range(16)):
 cs=list(cs);piece=int(os.environ.get('CHUNK','4'))
 checkpoint=R/(split+'.npz')
 if checkpoint.exists():
  with np.load(checkpoint) as t:
   assert list(t['candidates'])==cs
   x,ix,start=t['x'],t['ix'],int(t['l'])+1
 else:
  z=ids[6:,:-1] if split=='main' else np.load('extra.npy')[:8,:-1]
  x=input_rows(out,z)[None];ix=np.zeros(1,'i');start=0
  if split=='main':assert np.array_equal(x[0],np.load(R/'input.npz')['y'])
 assert len(cs)>0 and all(0<=i<16 for i in cs) and len(set(cs))==len(cs) and piece>=1
 l=start-1
 for l in range(start,28):
  if l>=int(os.environ.get('STOP','28')):break
  wait(src/('done'+str(l)))
  if l>=24:wait(R/'headready')
  t=time.monotonic()
  mask,sizes=choices(l)
  bx=branches(mask,l,cs)
  prev=np.searchsorted(ix,bx,side='right')-1
  if len(bx)!=len(ix):x=x[prev]
  ix=bx
  tw=read_tiny(out,l)
  step(x,l,cs,ix,mask,tw,piece)
  tmp=R/(split+'.new.npz')
  np.savez(tmp,candidates=cs,l=l,x=x,ix=ix);tmp.replace(checkpoint)
  print('BLOCK',l,len(ix),round(time.monotonic()-t,2),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
 if l==27 and int(os.environ.get('STOP','28'))>=28:assert len(ix)==len(cs)
if __name__=='__main__':
 evaluate(*(sys.argv[1:2]),**(dict(cs=list(map(int,sys.argv[2:]))) if len(sys.argv)>2 else {}))
