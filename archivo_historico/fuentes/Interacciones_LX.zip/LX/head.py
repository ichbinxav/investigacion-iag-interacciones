import os,hashlib,time,numpy as np,ctypes as ct,csv
from scipy.special import logsumexp
from pathlib import Path
w=Path('../wl')
dig={x.split()[0]:x.split()[-1] for x in open(w/'extra.log') if len(x.split())==5}
def read(name):
 p=w/name
 for _ in range(240):
    if p.exists():break
    time.sleep(1)
 assert hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()==dig[name]
 return np.memmap(p,'<u2','r')[-3584:].reshape(1,-1) if name.startswith('L') else np.memmap(p,'<u2','r').reshape(-1,3584)
def bf(x):return (x.astype('u4')<<16).view('f')
lib=ct.CDLL('./gemm.so');lib.mm.argtypes=[ct.c_void_p]*3+[ct.c_int]*4
def mm(x,y):
 x,y=[np.ascontiguousarray(t,dtype='f') for t in (x,y)]
 a=np.empty((len(x),len(y)),dtype='f')
 assert len(x)%8==len(y)%32==0 and x.shape[1]==y.shape[1]==3584
 lib.mm(x.ctypes.data,y.ctypes.data,a.ctypes.data,len(x),len(y),3584,3)
 return a
seq=np.load(w/'scores20.npz')['seq']
Y=seq[:,1:].ravel()
X=np.load(w/'teacher20.npy').astype('f')
X=X*(1/np.sqrt((X*X).mean(-1,keepdims=True)+1e-6))*bf(read('L27_4_7')[-1])
M=216
names=['bf']+[str(b)+m for b in (3,4) for m in ['near','sum','joint','select']]
den=np.full((9,len(Y)),-np.inf);true=np.zeros_like(den);mx=den.copy();pred=np.zeros_like(den)
def update(i,start,z):
 mask=(Y>=start)&(Y<start+z.shape[1])
 true[i,mask]=z[mask,Y[mask]-start]
 den[i]=np.logaddexp(den[i],logsumexp(z,axis=1))
 m=z.max(1);pred[i]=np.where(m>mx[i],start+z.argmax(1),pred[i]);mx[i]=np.maximum(mx[i],m)
def variants(a,b):
 v=a.reshape(-1,128);lo=v.min(1,keepdims=True);d=np.maximum(np.ptp(v,1,keepdims=True)/(2**b-1),1e-15)
 z=np.clip((v-lo)/d,0,2**b-1);base=np.floor(z);p=z-base
 yield (lo+d*np.rint(z)).reshape(a.shape)
 idx=np.argsort(-p,axis=1,kind='stable')
 ranks=np.empty_like(idx);np.put_along_axis(ranks,idx,np.broadcast_to(np.arange(128),idx.shape),1)
 s=p.sum(1,keepdims=True)
 for r in [np.rint(s),None]:
    if r is None:
        k=np.minimum(np.floor(s).astype(int),127)
        r=k+((s-k)>1-np.take_along_axis(p,idx,1)[np.arange(len(k)),k[:,0],None])
    yield (lo+d*(base+(ranks<r))).reshape(a.shape)
starttime=time.time()
with open('head_choices.csv','w') as f:
 out=csv.writer(f);out.writerow(['start','bits','near','sum','joint'])
 for j in range(19):
    A=read('H'+str(j))
    for l in range(0,len(A),1024):
        a=bf(A[l:l+1024]);start=8192*j+l;ref=mm(X,a);update(0,start,ref)
        for b in (3,4):
            i=1+4*(b-3);zs=[]
            for h,q in enumerate(variants(a,b)):
                z=mm(X,q);update(i+h,start,z);zs.append(z)
            sel=np.argmin([np.mean((z[:M]-ref[:M])**2,axis=0) for z in zs],axis=0)
            out.writerow([start,b,*np.bincount(sel,minlength=3)])
            update(i+3,start,np.choose(sel,zs))
    f.flush();print(j,time.time()-starttime,flush=True)
loss=den-true
np.savez('head_results.npz',loss=loss,pred=pred,target=Y,names=names)
for i,n in enumerate(names):
 q=loss[i].reshape(41,24);ok=[j for j in range(17,41) if j not in (18,34)]
 print(n,np.exp(q[11:17].mean()),np.exp(q[ok].mean()),(pred[i]==Y).reshape(41,24)[ok].mean())
