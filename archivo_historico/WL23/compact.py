import os,sys,hashlib,json,numpy as np
from pathlib import Path
from codec import encode,decode
root=Path(sys.argv[1]);rng=np.random.default_rng(2301)
def bf(f,off=0):return (np.memmap(root/f,dtype='<u2',mode='r',offset=off).astype('u4')<<16).view('f')
N=1024;D=3584;R=28
ix=rng.choice(8192,N,replace=False)
skip=ix;ix=rng.choice(np.setdiff1d(np.arange(8192),ix),N,replace=False)
ix=rng.choice(np.setdiff1d(np.arange(8192),np.r_[ix,skip]),N,replace=False)
W=(np.memmap(root/'H17.alt',dtype='<u2',mode='r').reshape(-1,D)[ix].astype('u4')<<16).view('f')
a=bf('norm.bf16')
X=np.load(root/'teacher20.npy').astype('f');assert X.shape==(984,D)
X=X/np.sqrt((X*X).mean(1,keepdims=True)+1e-6)*a
assert np.isfinite(X).all()
A=X[:480];T=X[480:];reference=T@W.T;results=[];losses={}
W0=W; N=64
for start in range(0,1024,N):
 W=W0[start:start+N];reference=T@W.T
 for pre in [2]:
  sc=np.ones(D,'f') if not pre else np.clip(np.sqrt(np.std(A,0)/np.median(np.std(A,0))),.25,4).astype('f2').astype('f')
  tmp=np.clip(np.rint(np.log2(sc)*16),-32,31).astype('i1')
  meta=tmp.tobytes()
  sc=np.exp2(np.frombuffer(meta,'i1').astype('f')/16)
  if pre==2:
   meta=np.packbits(np.unpackbits((tmp+32).astype('u1')[:,None],axis=1)[:,2:]).tobytes()
   assert np.all((np.unpackbits(np.frombuffer(meta,'u1')).reshape(-1,6)@(1<<np.arange(5,-1,-1)))-32==tmp)
  Ac=A-A.mean(0) if pre==2 else A
  codes={};dec={}
  for b in [2,3,4]:
   y,o=encode(W*sc,b);decoded=decode(o,b).reshape(W.shape);assert np.max(abs(y-decoded))<2e-6
   codes[b]=o.reshape(N,R,-1);dec[b]=decoded/sc
  def contrib(b):
   return np.stack([Ac[:,j:j+128]@(dec[b]-W)[:,j:j+128].T for j in range(0,D,128)],axis=2).transpose(1,2,0).copy()
  e=contrib(2);delta=contrib(3)-e
  def sq(x):return (x*x).sum(-1)
  y0=(dec[2]-W).reshape(N,R,128);y1=(dec[3]-W).reshape(N,R,128)
  masks={}
  def best(score):
   m=np.zeros((N,R),bool);np.put_along_axis(m,score.argsort(1)[:,:10],True,axis=1);return m
  masks['weight']=best(sq(y1)-sq(y0))
  masks['energy']=best(((y1**2-y0**2)*(A*A).mean(0).reshape(R,128)).sum(-1))
  diag=sq(e+delta)-sq(e);masks['independent']=best(diag)
  G=delta@delta.transpose(0,2,1);u=sq(delta)+2*np.einsum('ijk,ik->ij',delta,e.sum(1))
  for f in [.25,.5,1.]:
   score=(1-f)*diag+f*u;m=np.zeros((N,R),bool)
   for _ in range(10):
    j=np.where(m,np.inf,score).argmin(1);m[np.arange(N),j]=1;score+=2*f*G[np.arange(N),j]
   masks['joint'+str(f)]=m
  for method in ['fixed2','fixed3','fixed4']+list(masks):
   if method in masks:
    m=masks[method];assert (m.sum(1)==10).all()
    payload=np.packbits(m,axis=1).tobytes()+codes[2][~m].tobytes()+codes[3][m].tobytes()
    mr=np.unpackbits(np.frombuffer(payload,'u1',N*4).reshape(N,4),axis=1)[:,:R].astype(bool)
    p=4*N;out=np.empty((N,R,128),'f')
    for b,k in [(2,~mr),(3,mr)]:
     size=16*b+2;n=int(k.sum());out[k]=decode(np.frombuffer(payload,'u1',n*size,p).reshape(n,size),b);p+=n*size
    assert p==len(payload);q=out.reshape(N,D)/sc
   else:
    b=int(method[-1]);payload=codes[b].tobytes();q=dec[b]
   payload=payload+((bytes(16)+(meta if pre else b'')) if start==0 else b'')
   bias=np.zeros(N,'f')
   if pre==2 and method in masks:
    import math
    def pack(row):return sum(math.comb(int(j),k+1) for k,j in enumerate(np.flatnonzero(row))).to_bytes(3,'little')
    def unrank(b):
     r=int.from_bytes(b,'little');a=np.zeros(R,bool);j=R-1
     for k in range(10,0,-1):
      while math.comb(j,k)>r:j-=1
      a[j]=1;r-=math.comb(j,k);j-=1
     return a
    packed=b''.join(pack(row) for row in m)
    assert np.array_equal(m,np.stack([unrank(packed[i:i+3]) for i in range(0,len(packed),3)]))
    bias=((W-q)@A.mean(0)).astype('<f2')
    payload=packed+bias.tobytes()+payload[4*N:]
   if method in ('joint0.5','independent'):
    with open(method+'.bin','ab' if start else 'wb') as stream:
     if not start:
      import struct
      stream.write(struct.pack('<4sIII',b'WL23',1024,D,64)+meta)
     stream.write(packed+bias.tobytes()+codes[2][~m].tobytes()+codes[3][m].tobytes())
   z=(T@q.T+bias-reference)**2;key=f'{pre}_{method}';losses[key]=losses.get(key,0)+z.reshape(21,24,N).mean((1,2))/16
   results.append(dict(pre=pre,method=method,bytes=len(payload),bpw=len(payload)*8/W.size,cal=float(np.mean((A@(q-W).T+bias)**2)),test=float(z.mean()),relative=float(z.mean()/(reference**2).mean())))
   print(key,results[-1],flush=True)

allresults=results;results=[]
for i in range(9):
 rows=allresults[i::9];r=rows[0].copy();r['bytes']=sum(t['bytes'] for t in rows);r['bpw']=r['bytes']*8/W0.size
 for k in ['cal','test']:r[k]=float(np.mean([t[k] for t in rows]))
 r['relative']=r['test']/float(np.mean((T@W0.T)**2));results.append(r)
np.savez('compact.npz',**losses);json.dump(results,open('compact.json','w'),indent=2)
