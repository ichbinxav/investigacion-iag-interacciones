from run25 import data
from scan import patterns
from codec import decode
from pathlib import Path
import numpy as np,math,struct,json
from scipy.special import log_softmax
def access(raw,n,b,log=False):
 o=raw.copy();a=raw[:,:2].copy().view('<u2').ravel()
 if log:
  i=a%n;scale=np.exp2((a.astype('i4')//n)*n/8192.-6).astype('f')
 else:
  i=(a>>15)*(n//2)+(a&(n//2-1));scale=(a&(32768-n//2)).view('<f2').astype('f')
 o[:,:2]=np.ones(len(o),'<f2').view('u1').reshape(-1,2)
 return decode(o,b)*patterns[i],scale,i
def evaluate(count=16):
 W,A,T=data();W=W[:64*count];ac=A-A.mean(0)
 ref=T@W.T;lp=log_softmax(ref,axis=1);p=np.exp(lp);top=ref.argmax(1)
 report={};losses={};matches={};j=np.random.default_rng(25).integers(21,size=(10000,21))
 for n in (16,32,64,128,256):
  for mode in ('swap0.5','log'):
   key=str(n)+'_'+mode;f=Path(key+'.bin')
   with f.open('rb') as h:
    head=h.read(2704);assert struct.unpack('<4sIII',head[:16])==((b'WL25' if mode!='log' else b'LG25'),1024,3584,n)
    sc=np.exp2(((np.unpackbits(np.frombuffer(head[16:],'u1')).reshape(-1,6)@(1<<np.arange(5,-1,-1)))-32).astype('f')/16)
    pred=[]
    if mode!='log':writer=open(str(n)+'_log.bin','wb');writer.write(b'LG25'+head[4:])
    for r in range(count):
     w=W[64*r:64*r+64]
     m=np.zeros((64,28),bool);ids=h.read(192)
     for a in range(64):
      x=int.from_bytes(ids[a*3:a*3+3],'little');assert x<math.comb(28,10)
      for k in range(10,0,-1):
       z=max(z for z in range(28) if math.comb(z,k)<=x);m[a,z]=True;x-=math.comb(z,k)
     bias=np.frombuffer(h.read(128),'<f2');z=np.empty((64,28,128),'f');codes={};flags={};s=np.empty((64,28),'f')
     for mask,b in ((~m,2),(m,3)):
      l=16*b+2;o=np.frombuffer(h.read(l*mask.sum()),'u1').reshape(-1,l).copy()
      v,s[mask],flags[b]=access(o,n,b,mode=='log');z[mask]=v;codes[b]=o
     v=z.reshape(64,-1)/sc
     pred.append(T@(v*np.repeat(s,128,1)).T+bias)
     if mode!='log':
      # Refit absolute scales with a blockwise least squares anchor.
      Z=np.stack([ac[:,g:g+128]@v[:,g:g+128].T for g in range(0,3584,128)],axis=2).transpose(1,2,0)
      G=Z@Z.transpose(0,2,1);y=np.einsum('ijk,ik->ij',Z,(ac@w.T).T)
      anchor=((v*w).reshape(64,28,-1).sum(2)/(v*v).reshape(64,28,-1).sum(2))
      d=np.arange(28);y+=.5*G[:,d,d]*anchor;G[:,d,d]*=1.5
      sol=np.linalg.solve(G,y[...,None])[...,0]
      index=np.clip(np.rint((np.log2(np.maximum(sol,2**-6))+6)*8192/n),0,65536//n-1).astype('i4')
      scales=np.exp2(index*n/8192.-6).astype('f')
      writer.write(ids);writer.write(((w-v*np.repeat(scales,128,1))@A.mean(0)).astype('<f2').tobytes())
      for mask,b in ((~m,2),(m,3)):
       codes[b][:,:2]=(index[mask]*n+flags[b]).astype('<u2').view('u1').reshape(-1,2)
       writer.write(codes[b].tobytes())
    if mode!='log':writer.close()
    if count==16:assert not h.read()
   pred=np.hstack(pred);losses[key]=((pred-ref)**2).reshape(21,-1).mean(1);matches[key]=top==pred.argmax(1)
   if count==16 and mode!='log':assert abs(losses[key].mean()-json.load(open('results.json'))[key][2])<2e-6
   a=losses['16_swap0.5'];b=losses[key];c=matches['16_swap0.5'];d=matches[key]
   report[key]=[round(float(x),8) for x in [b.mean(),1-b.sum()/a.sum(),*np.quantile(1-b[j].sum(1)/a[j].sum(1),[.025,.975]),sum(b<a),np.sum(p*(lp-log_softmax(pred,axis=1)))/len(p),sum(d),sum(~c&d),sum(c&~d),1-np.delete(b,14).sum()/np.delete(a,14).sum(),f.stat().st_size*8/W.size]]
   print(key,report[key],flush=True)
 if count==16:
  np.savez('per_window.npz',**losses);np.savez('top.npz',**matches);json.dump(report,open('audit.json','w'),indent=2)
if __name__=='__main__':evaluate()
