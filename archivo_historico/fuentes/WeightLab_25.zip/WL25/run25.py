from scan import scan,decode25
import numpy as np,math,struct,json,subprocess
from pathlib import Path
from codec import encode,decode
def data():
 rng=np.random.default_rng(2301);ix=np.arange(8192)
 for _ in range(3):ix=np.setdiff1d(ix,rng.choice(ix,1024,replace=False))
 W=np.memmap('data/H17.alt','<u2','r').reshape(-1,3584)[ix]
 W=(W.astype('u4')<<16).view('f')
 a=(np.fromfile('data/norm.bf16','<u2').astype('u4')<<16).view('f')
 X=np.load('data/teacher20.npy');X=X/np.sqrt((X*X).mean(1,keepdims=True)+1e-6)*a
 return W[:1024],X[:480],X[480:]
def alloc(e,d):
 G=d@d.transpose(0,2,1);u=(d*d).sum(-1)+np.einsum('ijk,ik->ij',d,e.sum(1))+np.sum(d*e,-1)
 G[:,np.arange(28),np.arange(28)]=0
 m=np.zeros_like(u,bool);s=u.copy();i=np.arange(len(m))
 for _ in range(10):
  j=np.where(m,np.inf,s).argmin(1);m[i,j]=1;s+=G[i,j]
 base=m.copy()
 for _ in range(16):
  diff=s[:,None,:]-s[:,:,None]-G
  diff=np.where(m[:,:,None]&~m[:,None,:],diff,np.inf)
  j=diff.reshape(len(i),-1).argmin(1);a,b=j//28,j%28
  k=i[diff[i,a,b]<-1e-6]
  if not len(k):break
  m[k,a[k]]=False;m[k,b[k]]=True;s[k]+=G[k,b[k]]-G[k,a[k]]
 return base,m,G,u
def pack(m):
 return b''.join(sum(math.comb(int(j),k+1) for k,j in enumerate(np.flatnonzero(row))).to_bytes(3,'little') for row in m)
def run():
 W,A,T=data();D=3584;R=28;sd=A.std(0);report={};losses={};exact={}
 for sort in [0]:
  order=np.argsort(-sd,kind='stable') if sort else np.arange(D)
  if sort==2:order=order.reshape(128,28).T.ravel()
  if sort==3:order=np.random.default_rng(24).permutation(D)
  ac=A[:,order].copy();t=T[:,order].copy();mu=ac.mean(0);ac-=mu
  tmp=np.clip(np.rint(np.log2(np.clip(np.sqrt(sd[order]/np.median(sd)),.25,4))*16),-32,31).astype('i1')
  sc=np.exp2(tmp.astype('f')/16);meta=np.packbits(np.unpackbits((tmp+32).astype('u1')[:,None],axis=1)[:,2:]).tobytes()
  prefix=struct.pack('<4sIII',b'WW24',len(W),D,64)+meta+order.astype('<u2').tobytes()
  for k in range(0,len(W),64):
   w=W[k:k+64][:,order].copy();ref=t@w.T;codes={};dec={}
   def proj(z):return np.stack([ac[:,j:j+128]@z[:,j:j+128].T for j in range(0,D,128)],axis=2).transpose(1,2,0).copy()
   counts=[16,32,64,128,256]
   banks={b:scan(w,sc,ac,b,counts) for b in (2,3)}
   for n in counts:
    maskbits=n//2-1
    prefix=struct.pack('<4sIII',b'WL25',len(W),D,n)+meta
    for b in (2,3):
     o=banks[b][n];codes[b]=o.reshape(64,R,-1);dec[b]=decode25(o,b,n).reshape(w.shape)/sc
    e=proj(dec[2]-w);d=proj(dec[3]-w)-e
    base,m,G,u=alloc(e,d)
    for name,z in [('greedy',base),('swap',m)]:
     fixed=isinstance(z,int);q=dec[z] if fixed else np.where(np.repeat(z,128,1),dec[3],dec[2])
     if not fixed:
      scales=np.abs(np.where(z,codes[3][:,:,:2].copy().view('<f2')[:,:,0],codes[2][:,:,:2].copy().view('<f2')[:,:,0]).astype('f'))
      scales=(scales.astype('<f2').view('<u2')&(32767-maskbits)).view('<f2').astype('f')
      V=proj(q);H=V@V.transpose(0,2,1);rhs=np.einsum('ijk,ik->ij',V,(ac@(w-q).T).T)
     for reg in ([None,.05,.5,2.] if name=='swap' else [None]):
      key=str(n)+'_'+name+('' if reg is None else str(reg));v=q
      if reg is not None:
       h=H.copy();h[:,np.arange(R),np.arange(R)]*=1+reg
       adj=np.linalg.solve(h+np.eye(R)*1e-7,rhs[...,None])[...,0]
       ns=(scales*np.clip(1+adj,.5,1.5)).astype('<f2')
       ns=(ns.view('<u2')&(32767-maskbits)).view('<f2')
       v=q*np.repeat(ns/scales,128,1)
      bias=((w-v)@mu).astype('<f2')
      mse=((t@v.T+bias-ref)**2).reshape(21,24,64).mean((1,2))
      losses[key]=losses.get(key,0)+mse.astype(float)/16
      if fixed:payload=codes[z].tobytes()+bias.tobytes()
      else:
       payload=pack(z)+bias.tobytes()
       for b,mask in [(2,~z),(3,z)]:
        o=codes[b][mask].copy()
        if reg is not None:
         flag=o[:,:2].copy().view('<u2').ravel()&(32768+maskbits)
         o[:,:2]=((ns[mask].view('<u2')&(32767-maskbits))|flag).astype('<u2').view('u1').reshape(-1,2)
        payload+=o.tobytes()
      if k==0:payload=prefix+payload
      report[key]=report.get(key,0)+len(payload)
      if name=='greedy' or name=='swap' and reg==.5:
       with open(key+'.bin','ab' if k else 'wb') as f:f.write(payload)
   print(k,flush=True)
   np.savez('losses.npz',**losses)
   json.dump({key:[size,size*8/((k+64)*D),float(losses[key].mean()*1024/(k+64))] for key,size in report.items()},open('results.json','w'),indent=2)
if __name__=='__main__':run()
