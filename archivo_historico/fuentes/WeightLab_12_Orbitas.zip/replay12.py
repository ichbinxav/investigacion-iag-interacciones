"""Write the unadjusted secondary candidate and replay both first windows via standalone reader."""
from correct12 import *
from pathlib import Path
import reader12
def export(dest):
 detail=json.load(open('cv12.json'))
 meta=json.load(open('bytes12.json'))
 dest=Path(dest)
 dest.mkdir(exist_ok=True,parents=True)
 m=map_mask(tuple(map(int,detail['mask'])),meta)
 for name,expected in meta['common'].items():
  shutil.copyfile(out/name,dest/name)
  assert hashlib.file_digest(open(dest/name,'rb'),'sha256').hexdigest()==expected[1]
 for k,bits in m.items():
  p=dest/(k+'.e8')
  if not p.exists() or p.stat().st_size!=detail['manifest'][k][0]:
   h,o,rows,streams=packed(k)
   with p.open('wb') as f:
    for s in serialize(h,streams,bits):f.write(s)
  assert [p.stat().st_size,hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()]==detail['manifest'][k]
 tot=sum(p.stat().st_size for p in dest.iterdir())
 assert tot==detail['unadjusted']<=CAP and len(list(dest.iterdir()))==267
 return tot
def test(dest):
 total=export(dest)
 print('exported',total,flush=True)
 x=np.stack((np.load('test7.npy')[0],np.load('extra.npy')[0]))
 h=reader12.sample12(dest,x[:,:-1])
 assert h.shape==(256,D)
 # New calculation of the full partition function by logaddexp of
 # separately normalized head chunks. Read from the export directory.
 from scipy.special import logsumexp
 y=x[:,1:].ravel()
 logden=np.full(256,-np.inf);hit=np.full(256,np.nan)
 maxv=np.full(256,-np.inf);pred=np.zeros(256,'i')
 for j,z in enumerate(reader12.logits(dest,h)):
  a=j*8192;b=a+z.shape[1];m=(y>=a)&(y<b)
  hit[m]=z[m,y[m]-a]
  logden=np.logaddexp(logden,logsumexp(z.astype('d'),axis=1))
  v=z.max(1);pred=np.where(v>maxv,z.argmax(1)+a,pred);maxv=np.maximum(maxv,v)
 loss=logden-hit
 q=np.load('cv12.npz');i=q['names'].tolist().index('unadjusted')
 mask=np.r_[0:128,1024:1152]
 assert np.array_equal(q['labels'][mask],y)
 diff=abs(q['loss'][i,mask]-loss)
 res=dict(bytes=total,files=len(list(dest.iterdir())),bpw=8*total/P,max_nll_error=float(diff.max()),mean_nll_error=float(diff.mean()),same_top1=int(np.sum(q['pred'][i,mask]==pred)),n=len(y))
 np.savez('replay12.npz',indices=mask,loss=loss,labels=y,pred=pred)
 print(res,flush=True)
 json.dump(res,open('replay12.json','w'),allow_nan=False,indent=2)
if __name__=='__main__':test(Path(sys.argv[1]) if len(sys.argv)>1 else R/'exportBase')
