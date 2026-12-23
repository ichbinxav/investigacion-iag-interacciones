import os,sys,struct,json,time,hashlib
from paths import src,out
from source import emb
import numpy as np
import e8
D=3584
V=152064
T=128
def tokens():
 z=np.vstack([np.load('cal7.npy'),np.load('test7.npy')[:8]])
 assert z.shape==(14,T+1)
 a,b=[set(tuple(map(int,r[i:i+24])) for r in g for i in range(len(r)-23)) for g in (z[:6],z[6:])]
 assert not a&b
 return z
def atomic(p,data):
 q=p.with_suffix('.tmp')
 q.write_bytes(data);q.replace(p)
def wait(p):
 for i in range(480):
  if p.exists():return
  time.sleep(1)
 raise TimeoutError(p)
def check(p):
 known={a[0]:a[-1] for l in open('download.log') if len(a:=l.split())==5}
 sha=hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
 if p.name in known:assert known[p.name]==sha
 print('source',p.name,sha,flush=True)
def vocab(head=False,clean=False):
 for j in range(19):
  _,a,b,name=emb(j,head)
  p=src/name
  fn=out/(name+'.e8')
  if fn.exists():continue
  wait(p);check(p)
  w=np.fromfile(p,'<f2').reshape(-1,D).astype('f')
  assert w.size*2==b-a
  start=time.time()
  rate=3.45 if head else 2.45
  buf,it=e8.matrix(w,None,int(w.size*rate/8),center=head)
  v=e8.recover(buf,w.shape)
  assert np.isfinite(v).all()
  print(name,len(buf),8*len(buf)/w.size,it,np.linalg.norm(v-w)/np.linalg.norm(w),time.time()-start,flush=True)
  atomic(fn,buf)
  if clean and not head and not p.is_symlink():p.unlink()
def read_emb(ids,ref=True):
 idx=ids.flatten()
 x=np.zeros((1+int(ref),len(idx),D),'f')
 for j in range(19):
  sel=np.where(idx//8192==j)[0]
  if not len(sel):continue
  name=f'E{j}'
  t=idx[sel]%8192
  if ref:
   r=src/name;wait(r);x[0,sel]=np.memmap(r,'<f2','r').reshape(-1,D)[t]
  p=out/(name+'.e8');wait(p)
  x[-1,sel]=e8.recover(p.read_bytes(),(min(V-8192*j,8192),D))[t]
 return x
if __name__=='__main__':
 print(tokens().shape,flush=True)
 vocab('head' in sys.argv)
