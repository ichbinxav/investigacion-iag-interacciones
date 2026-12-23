from apply6 import *
import sys
def run(tag,options,split):
 m=Model(70,tag);x=np.load(tag+split+'.npy');ids=np.load(split+'.npy');y=ids[:,-1] if split=='ext' else ids[:,1:].ravel()
 if hasattr(m,'mapping'):y=m.mapping[y]
 if tag=='v4c':
  blocks0=((i,restored(u,a,b,sh)) for i,u,a,b,sh in blocks(m))
 else:blocks0=m.stream(K)
 base=tag=='v4c'
 F={k:factors(k) for k,t in options if k not in ('bias','zero','ref')}
 A={k:x@p.astype('f') for k,(p,s,q) in F.items()}
 bias=np.fromfile('bias.patch','<f2').astype('f')
 den=np.full((len(options),len(x)),-np.inf);truth=np.zeros_like(den);mx=den.copy();pred=truth.copy()
 for j,(i,w) in enumerate(blocks0):
  B={k:q[i:i+len(w)]*s[j].astype('f') for k,(p,s,q) in F.items()}
  for off in range(0,len(x),512):
   sl=slice(off,off+512);a=x[sl]@w.T;v=y[sl];ix=np.where((v>=i)&(v<i+len(w)))[0]
   for l,(k,t) in enumerate(options):
    if k=='bias':r=a+(w@bias)[None,:]
    elif k in F:r=a+t*(A[k][sl]@B[k].T)
    else:r=a
    truth[l,off+ix]=r[ix,v[ix]-i]
    den[l,sl]=np.logaddexp(den[l,sl],logsumexp(r,1));hi=r.max(1);pred[l,sl]=np.where(hi>mx[l,sl],i+r.argmax(1),pred[l,sl]);mx[l,sl]=np.maximum(mx[l,sl],hi)
 for (k,t),d,p in zip(options,den-truth,pred):
  print(split,tag,k,t,np.exp(d.mean()),(p==y).mean(),flush=True)
  np.save(f'{split}_{tag}_{k}_{t}',d.reshape(len(ids),-1).mean(1))
if __name__=='__main__':
 opts=[('zero',0),('bias',0)]+[(k,t) for k in ['head','joint','upstream'] for t in [.5,1]]
 run('v4c',opts,'dev')
