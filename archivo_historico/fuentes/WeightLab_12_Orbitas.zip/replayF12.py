"""Fresh read of a primary export with an independent logsumexp reduction."""
from eval12 import *
import reader12
def run():
 p=R/'exportF'
 if not p.exists():export_model('F',p)
 files={**json.load(open('bytes12.json'))['common'],**{k+'.e8':v for k,v in json.load(open('manifest12.json'))['F'].items()}}
 assert sorted(f.name for f in p.iterdir())==sorted(files) and len(files)==267
 total=0
 for n,(b,h) in files.items():
  f=p/n;assert f.stat().st_size==b and hashlib.file_digest(open(f,'rb'),'sha256').hexdigest()==h
  total+=b
 assert total==json.load(open('plans12.json'))['models']['F']['bytes']
 print('verified files',len(files),total,flush=True)
 x=np.stack((np.load('test7.npy')[0],np.load('extra.npy')[0]))
 h=reader12.sample12(p,x[:,:-1])
 assert h.shape==(256,D)
 from scipy.special import logsumexp
 y=x[:,1:].ravel()
 logden=np.full(256,-np.inf);hit=np.full(256,np.nan)
 maxv=np.full(256,-np.inf);pred=np.zeros(256,'i')
 for j,z in enumerate(reader12.logits(p,h)):
  a=j*8192;b=a+z.shape[1];m=(y>=a)&(y<b)
  hit[m]=z[m,y[m]-a]
  logden=np.logaddexp(logden,logsumexp(z.astype('d'),axis=1))
  v=z.max(1);pred=np.where(v>maxv,z.argmax(1)+a,pred);maxv=np.maximum(maxv,v)
 loss=logden-hit
 q=np.load('scores12.npz');i=q['names'].tolist().index('F')
 mask=np.r_[0:128,1024:1152]
 assert np.array_equal(q['labels'][mask],y)
 diff=abs(q['loss'][i,mask]-loss)
 res=dict(bytes=total,files=len(files),bpw=8*total/P,max_nll_error=float(diff.max()),mean_nll_error=float(diff.mean()),same_top1=int(np.sum(q['pred'][i,mask]==pred)),n=len(y))
 np.savez('replayF12.npz',indices=mask,loss=loss,labels=y,pred=pred)
 print(res,flush=True)
 json.dump(res,open('replayF12.json','w'),allow_nan=False,indent=2)
if __name__=='__main__':run()
