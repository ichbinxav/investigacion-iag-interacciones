from mixed import *
from block import Layer,bf
from scipy.special import logsumexp
from tablemix import root
import time,os
def wait_until(p):
 while not p.exists():time.sleep(3)
def digest(p):
 f=hashlib.sha256()
 with p.open('rb') as r:
  while b:=r.read(1048576):f.update(b)
 return f.hexdigest()
class MLayer(Layer):
 def __init__(self,l):
  self.path=root/f't{l}.w';wait_until(self.path)
  self.map={};self.corr={};off=0
  for k,h in parts.items():
   sh=h['shape'];n=int(np.prod(sh));size=n*2 if len(sh)==1 else n//8192*3056
   self.map[k]=(off,size);off+=size
  assert self.path.stat().st_size==off
 def weight(self,k):
  sh=parts[k]['shape'];pos,size=self.map[k]
  with self.path.open('rb') as f:f.seek(pos);b=f.read(size)
  return (bf(b) if len(sh)==1 else restore(b)).reshape(sh)
def output_head():
 out=root/'head.w'
 if out.exists():return
 wait_until(Path('language.json'))
 with (root/'head.partial').open('wb') as f:
  for t in jobs(28):
   if t[2]-t[1]==7168:continue
   raw=name(t).read_bytes();assert len(raw)%16384==0
   v,_=compress(raw,3584);f.write(v)
  f.write(get('model.norm.weight'))
 os.replace(root/'head.partial',out)
def report(x,ids):
 output_head()
 path=root/'head.w'
 with path.open('rb') as f:
  f.seek(-7168,2);w=bf(f.read());f.seek(0)
  x=x/np.sqrt((x*x).mean(1,keepdims=True)+1e-6)*w;pred=[];top=np.full(len(x),-np.inf);den=top.copy();truth=np.zeros(len(x));labels=ids[:,1:].ravel()
  for i in range(0,152064,2048):
   n=min(2048,152064-i);W=restore(f.read(n*3584//8192*3056)).reshape(n,3584);z=x@W.T
   den=np.logaddexp(den,logsumexp(z,1))
   mask=(labels>=i)&(labels<i+n);truth[mask]=z[mask,labels[mask]-i]
   if i==0:pred=np.zeros(len(x),int)
   pred=np.where(z.max(1)>top,z.argmax(1)+i,pred);top=np.maximum(top,z.max(1))
  assert f.tell()+7168==path.stat().st_size
 paths=[root/'input.w']+[root/f't{l}.w' for l in range(28)]+[path]
 manifest={p.name:[p.stat().st_size,digest(p)] for p in paths}
 meta=json.dumps(manifest,sort_keys=True).encode()
 Path('mix_manifest.json').write_bytes(meta)
 bpw=(len(meta)+sum(p.stat().st_size for p in paths))*8/7615616512
 assert bpw<3
 loss=den-truth;print('bpw',bpw,'ppl',np.exp(loss.mean()),'correct',sum(pred==labels),flush=True)
 doc=dict(bpw=bpw,loss=loss.tolist(),pred=pred.tolist(),truth=labels.tolist())
 if Path('language.json').exists():
  for k,v in json.load(open('language.json')).items():
   assert v['truth']==labels[:144].tolist()
   a=np.array(v['pred'])==labels[:144];b=pred[:144]==labels[:144]
   print(k,v['ppl'],v['correct'],'mix',np.exp(loss[:144].mean()),int(sum(b)),int(sum(b&~a)),int(sum(a&~b)),flush=True)
 Path('mix_language.json').write_text(json.dumps(doc))
def run():
 ids=np.load('fair20.npz')['seq'][20:];p=root/'input.w';wait_until(p)
 assert p.stat().st_size==152064*3584//8192*3056
 t=ids[:,:24].ravel();rows=np.empty((len(t),3584),'f')
 with p.open('rb') as f:
  for i in range(0,152064,2048):
   n=min(2048,152064-i);b=f.read(n*3584//8192*3056);mask=(t>=i)&(t<i+n)
   if mask.any():rows[mask]=restore(b).reshape(n,3584)[t[mask]-i]
 x=rows
 for l in range(28):
  p=root/f'mix{l}.npy'
  if p.exists():x=np.load(p);continue
  start=time.time();layer=MLayer(l);x=layer.run(x)[0]
  assert np.isfinite(x).all()
  np.save(p,x)
  print('evaluated',l,time.time()-start,float(np.linalg.norm(x)),flush=True)
  if l>0:(root/f'mix{l-1}.npy').unlink(missing_ok=True)
 report(x,ids)
if __name__=='__main__':run()
