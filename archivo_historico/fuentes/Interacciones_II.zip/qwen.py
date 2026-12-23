"""WeightLab interacciones. Prueba aislada del clasificador final de Qwen2.5 7B Instruct."""
import os,sys
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='3'
os.environ['OMP_WAIT_POLICY']='PASSIVE'
import numpy as np,ctypes as C, time,hashlib, json,io
from pathlib import Path
from scipy.special import logsumexp
from scipy.linalg import hadamard
root=Path(__file__).parent.resolve()
os.chdir(root)
src=Path(sys.argv[1]).resolve()
z=np.load('datos/scores19.npz')
V=152064; D=3584; G=28; K=10; N=216
T=3
tag=['ref_cabeza','cuatro','tres','azar','peso','individual','conjunta','regularizada','bf16_total']
L=len(tag)
factor=np.array([1.,.85],dtype='f')
def bf(s):return (s.astype('u4')<<16).view('f')
def loadfn(name,func,args):
 f=getattr(C.CDLL('./temporal/'+name+'.so'),func)
 f.argtypes=[C.c_void_p if i=='p' else C.c_int for i in args]
 f.restype=None;return f
roundb=loadfn('seleccion','roundbf','pii')
choose=loadfn('seleccion','escoger','ppiipi')
trellis=loadfn('tc19','tc','ppiippp')
gemm=loadfn('gemm','mm','pppiiii')
def rb(a):
 assert a.flags.c_contiguous and a.size%16==0 and a.dtype==np.float32
 roundb(a.ctypes.data,a.size,T);return a
def mm(x,w):
 assert x.flags.c_contiguous and w.flags.c_contiguous and len(x)%8==0 and len(w)%32==0 and x.shape[1]==w.shape[1]
 out=np.empty((len(x),len(w)),'f')
 gemm(x.ctypes.data,w.ctypes.data,out.ctypes.data,len(x),len(w),x.shape[1],T)
 return out
sign=np.random.default_rng(19).choice([-1.,1.],128).astype('f')
H=hadamard(128).astype('f')
def tc(w,b):
 y=np.empty_like(w)
 lut=((np.arange(2<<b,dtype='f')+.5)-(1<<b))/(3.15 if b==3 else 5.7)
 out=np.empty((w.size//128,16*b+2),'u1')
 trellis(w.ctypes.data,y.ctypes.data,w.size,b,sign.ctypes.data,lut.ctypes.data,out.ctypes.data)
 q=out[:16]
 codes=np.unpackbits(q[:,2:][:,::-1],axis=1,bitorder='little').reshape(len(q),128,b)[:,::-1]@(2**np.arange(b))
 state=codes%2
 prior=np.pad(state,((0,0),(1,0)))[:,:128]
 j=codes//2*4+np.array([[0,3],[2,1]])[prior,state]
 decoded=(lut[j]@H)*q[:,:2].copy().view('f2')/128*sign
 assert abs(decoded-y.reshape(-1,128)[:16]).max()<1e-5
 return rb(y),out.reshape(-1,G,16*b+2)
def hidden(tc4=False):
 if tc4 and Path('datos/tc4.npz').exists():return bf(np.load('datos/tc4.npz')['sobres'])
 if not tc4 and Path('datos/estados.npz').exists():return bf(np.load('datos/estados.npz')['sobres'])
 raw=np.load(src/'state19_27.npz')
 win=int(z['winner'])
 assert win==4+raw['cost'].argmin()
 x=raw['x'][[1] if tc4 else [win,0]]
 b=(root/'datos/b4').read_bytes()
 d=json.loads(b[8:8+int.from_bytes(b[:8],'little')])
 off=d['model.norm.weight']['data_offsets'][0]-min(v['data_offsets'][0] for k,v in d.items() if k.startswith('model.layers.27.'))
 w=bf(np.fromfile(src/('L27_4_'+str(off//60000000)),dtype='<u2',offset=off%60000000,count=D))
 assert w.shape==(D,) and np.isfinite(w).all()
 x=rb(np.ascontiguousarray((x*(1/np.sqrt((x*x).mean(-1,keepdims=True)+1e-6)))*w))
 return x
def testid():
 seq=z['seq']
 def grams(r):return {tuple(r[i:i+8]) for i in range(len(r)-7)}
 seen=set().union(*(grams(r) for r in seq[:17]));idx=[]
 for i,row in enumerate(seq[17:]):
  if not seen.intersection(grams(row)):
   idx.append(i+17);seen.update(grams(row))
 assert len(idx)==22 and set(range(17,41))-set(idx)=={18,34}
 return (np.array(idx)[:,None]*24+np.arange(24)).ravel()
def top(score):
 indices=np.argpartition(-score,K-1,axis=1)[:,:K]
 mask=np.zeros(score.shape,dtype='u1')
 np.put_along_axis(mask,indices,1,axis=1)
 return mask
def run():
 x=hidden();ids=testid()
 train=np.ascontiguousarray(x[0,:N].reshape(N,G,128).transpose(1,0,2))
 test,full=[np.ascontiguousarray(v[ids]) for v in x]
 tgt=z['seq'][:,1:].ravel()[ids]
 print('Salida',train.shape,test.shape,'controles',tgt.shape,flush=True)
 start=time.time()
 for j in range(19):
  outfile=Path(f'temporal/res{j}.npz')
  count=min(V-8192*j,8192)
  if outfile.exists():continue
  bank=src/('H'+str(j))
  assert bank.stat().st_size==count*D*2
  W=np.memmap(bank,dtype='<u2',mode='r').reshape(-1,D)
  masks=[];digest=hashlib.sha256();bytes_head=0
  size=len(ids)
  logden=np.full((L,2,size),-np.inf)
  correct=np.zeros((L,size));maxlog=np.full((L,size),-np.inf);pred=np.zeros((L,size),'i4')
  err=np.zeros((L,size));cal=np.zeros(5)
  for off in range(0,count,1024):
   a=off+8192*j;w=bf(W[off:off+1024]);n=len(w)
   low,cl=tc(w,3);high,ch=tc(w,4)
   def contrib(e):
    v=train@e.reshape(n,G,128).transpose(1,2,0)
    return np.ascontiguousarray(v.transpose(2,0,1))
   A=contrib(low-w);B=contrib(high-w)
   sels=np.empty((5,n,G),'u1')
   sels[0]=top(np.random.default_rng(237+a).random((n,G)))
   sels[1]=top(np.sum((low-w).reshape(n,G,128)**2-(high-w).reshape(n,G,128)**2,axis=2))
   choose(A.ctypes.data,B.ctypes.data,N,n,sels[2:].ctypes.data,T)
   assert np.all(sels.sum(2)==K)
   for h,select in enumerate(sels):
    v=np.where(select[:,:,None],B,A).sum(1)
    cal[h]+=(v*v).sum(dtype='d')
   packed=np.packbits(sels,axis=2,bitorder='little')
   assert np.array_equal(sels,np.unpackbits(packed,axis=2,bitorder='little')[:,:,:G])
   masks.append(packed)
   # Serialización por fila. Se recorre todo el flujo sin retener otro banco de 238 MB.
   sel=sels[-1].astype(bool)
   stream=np.column_stack([packed[-1],ch[sel].reshape(n,-1),cl[~sel].reshape(n,-1)])
   assert stream.shape==(n,4+10*66+18*50)
   digest.update(stream);bytes_head+=stream.nbytes
   del stream,A,B
   rows=(tgt>=a)&(tgt<a+n)
   ref=mm(test,w)
   for h,name in enumerate(tag):
    if h==0:v=ref
    elif h==1:v=mm(test,high)
    elif h==2:v=mm(test,low)
    elif h==8:v=mm(full,w)
    else:
     sel=sels[h-3]
     v=mm(test,np.where(sel[:,:,None],high.reshape(n,G,128),low.reshape(n,G,128)).reshape(n,D))
    for ix,scale in enumerate(factor):
     logden[h,ix]=np.logaddexp(logden[h,ix],logsumexp(v*scale,axis=1))
    correct[h,rows]=v[rows,tgt[rows]-a]
    m=v.argmax(1);vl=v[np.arange(size),m];pred[h]=np.where(vl>maxlog[h],m+a,pred[h]);maxlog[h]=np.maximum(maxlog[h],vl)
    err[h]+=np.sum((v-ref)**2,axis=1,dtype='d')
  np.savez('temporal/tmp.npz',logden=logden,correct=correct,maxlog=maxlog,pred=pred,err=err,cal=cal,masks=np.concatenate(masks,axis=1),sha=digest.hexdigest(),bytes_head=bytes_head)
  Path('temporal/tmp.npz').replace(outfile)
  print('Fragmento',j,'segundos acumulados',round(time.time()-start,1),'bytes',bytes_head,flush=True)
if __name__=='__main__':run()
