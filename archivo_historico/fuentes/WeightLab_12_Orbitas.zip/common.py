from fetch11 import *
from model import bf,attention,expit,norm
import numpy as np,sys,json,time,resource,struct
import e8
R=src.parent
out=R/'packed';out.mkdir(exist_ok=True)
D=3584;T=128;V=152064;M=768;N=1024
P=sum((b-a)//2 for i,a,b,s in info.values());assert P==7615616512
targets=np.arange(25,41,dtype=np.int64)*P//80
ids=np.vstack([np.load('cal7.npy'),np.load('test7.npy')[:8]])
assert ids.shape==(14,T+1)
assert np.array_equal(np.load('GPTQ.npz')['labels'],ids[6:,1:].ravel())
def wait(f):
 while not f.exists():time.sleep(1)
def put(f,data):
 p=f.with_suffix('.tmp');p.write_bytes(data);p.replace(f)
def v_rate(j,h=False):
 if h:return 5.05 if j<2 else 4.25 if j<5 else 3.15
 return 4.35 if j<2 else 3.35 if j<4 else 2.12 if j<12 else 1.85
def vocab(j,h=False):
 i,a,b,p=emb(j,h);f=out/(p+'.e8');t=time.time()
 wait(src/p)
 w=bf(np.memmap(src/p,'<u2','r').reshape(-1,D))
 if not f.exists():put(f,e8.matrix(w,None,int(w.size*v_rate(j,h)/8),center=h)[0])
 q=e8.recover(f.read_bytes(),w.shape)
 assert np.isfinite(q).all()
 print(p,f.stat().st_size,f.stat().st_size*8/w.size,round(time.time()-t,2),flush=True)
 return w,q
def inputs():
 z=ids[:,:-1].ravel()
 x=np.zeros((len(z),D),'f');y=np.zeros_like(x)
 for j in range(19):
  a,b=vocab(j);sel=z//8192==j;i=z[sel]%8192;x[sel]=a[i];y[sel]=b[i]
  del a,b
 np.savez(R/'input.new.npz',x=x,y=y[M:]);(R/'input.new.npz').replace(R/'input.npz')
 wait(src/'ready-1')
 for j in range(19):(src/f'E{j}').unlink(missing_ok=True)
if __name__=='__main__':inputs()
