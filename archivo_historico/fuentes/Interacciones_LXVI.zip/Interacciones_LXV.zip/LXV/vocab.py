import os,sys,hashlib,zipfile,json,numpy as np
from pathlib import Path
src=Path(os.environ.get('WL','../LXIII/wl12'));sys.path.insert(0,str(src))
import e8
Z=[zipfile.ZipFile(Path(os.environ.get('PARTS','/tmp/lxi12'))/f'p{i}.zip') for i in range(1,8)]
hashes={v:h for h,v in (l.split() for l in open(src/'WEIGHTS.sha256'))}
def read(j):
 p=f'model12/H{j}.e8';b=next(z.read(p) for z in Z if p in z.namelist());assert hashlib.sha256(b).hexdigest()==hashes[p]
 return e8.recover(b,(min(8192,152064-j*8192),3584))
X=np.load('x63.npy',mmap_mode='r')
ix=0;xx=[];zz=np.load('logits.npz')
for k,p,w in json.load(open('plan.json')):
 if w:xx.append(X[ix+len(p):ix+len(p)+len(w)])
 ix+=len(p)+len(w)
x=np.vstack(xx);best=np.full(len(x),-np.inf);idx=np.zeros(len(x),dtype=int)
for j in range(19):
 h=read(j)
 if not j:
  err=abs(x@h[[10,12]].T-np.vstack([zz[k] for k in ['full','short','zero']])).max();print('max error',err);assert err<.005
 for i in range(0,len(x),256):
  z=x[i:i+256]@h.T;s=slice(i,i+len(z));v=z.max(1);m=v>best[s];idx[s][m]=j*8192+z.argmax(1)[m];best[s]=np.maximum(best[s],v)
 print(j,flush=True)
np.savez('unrestricted.npz',idx=idx.reshape(3,-1),value=best.reshape(3,-1))
