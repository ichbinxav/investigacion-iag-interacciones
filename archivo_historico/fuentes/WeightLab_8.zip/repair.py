import os,sys,time,json,gc
from model import Model,np,softmax,erf,logsumexp
from scipy.linalg import cho_factor,cho_solve,eigh,qr
from scipy.stats import gmean
from pathlib import Path
import ctypes
IR=ctypes.CDLL(None)
def clear():
 gc.collect();IR.malloc_trim(0)
def emb(m,ids):
 B,T=ids.shape[0],ids.shape[1]-1;inp=m.mapping[ids[:,:-1]] if hasattr(m,'mapping') else ids[:,:-1]
 x=np.empty((B,T,m.dim),'f')
 for i,w in m.stream('gpt_neox.embed_in.weight'):
  mask=(inp>=i)&(inp<i+len(w));x[mask]=w[inp[mask]-i]
 return x
def block(m,x,l):

 B,T,D=x.shape;hd=D//m.heads;half=hd//8
 angles=np.arange(T)[:,None]*10000**(-np.arange(half)/half);angles=np.tile(angles,(1,2)).astype('f')
 def rot(q):
  a=q[...,:2*half];return np.concatenate([a*np.cos(angles)+np.concatenate([-a[...,half:],a[...,:half]],-1)*np.sin(angles),q[...,2*half:]],-1)
 k=f'gpt_neox.layers.{l}.'
 q,h,v=m.linear(m.norm(x,k+'input_layernorm'),k+'attention.query_key_value',None).reshape(B,T,m.heads,3,hd).transpose(3,0,2,1,4)
 a=rot(q)@rot(h).swapaxes(-1,-2)/np.float32(hd**.5)
 a[:,:,np.triu_indices(T,1)[0],np.triu_indices(T,1)[1]]=-np.inf
 out=(softmax(a,-1)@v).transpose(0,2,1,3).reshape(B,T,D)
 del a,q,h,v
 u=m.linear(m.norm(x,k+'post_attention_layernorm'),k+'mlp.dense_h_to_4h',None)
 v=m.linear(out,k+'attention.dense',None); del out
 # in-place activation to limit peak memory
 z=u/np.float32(2**.5);erf(z,out=z);z+=1;z*=.5;u*=z;del z
 v+=m.linear(u,k+'mlp.dense_4h_to_h',None);v+=x;return v
def score(m,h,ids,extra=None):
 y=ids[:,1:].ravel();y=m.mapping[y] if hasattr(m,'mapping') else y
 den=np.full(len(y),-np.inf);truth=np.zeros(len(y));top=den.copy();pred=np.zeros_like(y)
 for i,w in m.stream('embed_out.weight'):
  r=h@w.T
  if extra:r+=extra(i,w)
  den=np.logaddexp(den,logsumexp(r,1));sel=(y>=i)&(y<i+len(w));truth[sel]=r[sel,y[sel]-i]
  a=r.max(1);pred=np.where(a>top,r.argmax(1)+i,pred);top=np.maximum(top,a)
 return (den-truth).reshape(len(ids),-1), (pred==y).reshape(len(ids),-1)
def factor(X,Y,nc,nd,rmax,l):
 # ridge reduced rank. Normalize coordinates using calibration only.
 # select strength on separate development windows, never test.
 A=X.reshape(-1,X.shape[-1]);B=Y.reshape(A.shape)
 ac=A[:nc];bc=B[:nc]
 mu=ac.mean(0);sd=np.sqrt(((ac-mu)**2).mean(0)).clip(.001)
 tar=np.sqrt((bc**2).mean(0)).clip(.001)
 err=(bc-ac)/tar
 shift=err.mean(0);err-=shift
 c=(ac-mu)/sd
 d=(A[nc:nc+nd]-mu)/sd
 goal=(B[nc:nc+nd]-A[nc:nc+nd])/tar
 best=(float((goal**2).mean()),None,0,0.)
 if rmax==0:return A.reshape(X.shape),best
 H=c.T@c;XY=c.T@err
 rg=np.random.default_rng(815+l)
 # randomized projection of ridge fitted values; exact LS in chosen subspace
 for ridge in [1.0]:
  h=H.copy();h.flat[::len(h)+1]+=ridge*nc
  fac=cho_factor(h,lower=True,check_finite=False)
  R=cho_solve(fac,XY,check_finite=False)
  s=rg.standard_normal((R.shape[1],min(rmax+24,R.shape[1])),dtype='f')
  Q=qr((c@R)@s,mode='economic',check_finite=False)[0]
  # SVD of sketched fitted matrix
  Z=Q.T@(c@R);_,U=eigh(Z@Z.T,subset_by_index=[len(Z)-rmax,len(Z)-1]);V=(U[:,::-1].T@Z);V/=np.linalg.norm(V,axis=1,keepdims=True).clip(1e-8)
  del R,h,Q
  for r in sorted(set([min(32,rmax),min(64,rmax),rmax])):
   v=V[:r];u=cho_solve(fac,XY@v.T,check_finite=False)
   # Fold normalization into stored factors.
   u=(u/sd[:,None]).astype('f2');v=(v*tar[None,:]).astype('f2')
   b=(shift*tar-(mu@u.astype('f'))@v.astype('f')).astype('f2')
   dv=(A[nc:nc+nd]@u.astype('f')@v.astype('f')+b.astype('f'))/tar
   for alpha in [.25,.5,.75,1.]:
    q=float(((goal-alpha*dv)**2).mean())
    if q<best[0]:best=(q,(u,v,b),r,alpha)
 if best[1] is None:return A.reshape(X.shape),best
 u,v,b=best[1];alpha=np.float32(best[3])
 v=(v.astype('f')*alpha).astype('f2');b=(b.astype('f')*alpha).astype('f2')
 best=(best[0],(u,v,b),best[2],best[3])
 return (A+A@u.astype('f')@v.astype('f')+b.astype('f')).reshape(X.shape),best
def main(num,tag,ref,rmax):
 t=time.time();s=Model(num,tag);p=Model(num,ref)
 # New test windows not among the 8 used for the previous 1B test.
 cal=np.vstack([np.load('cal.npy'),np.load('more.npy')[::6]])[:12, :65]
 dev=np.load('dev.npy')[::2,:65]
 test=np.load('audit.npy')[::2,:65]
 ids=np.vstack([cal,dev,test]);nc,nd=len(cal)*64,len(dev)*64
 print('start',num,tag,ref,rmax,s.total,s.bytes, len(cal),len(dev),len(test),flush=True)
 tp=emb(p,ids);sq=emb(s,ids);baseline=sq[len(cal):].copy()
 corrections={}; choices=[]
 for l in range(s.layers):
  tp=block(p,tp,l)
  sq=block(s,sq,l)
  baseline=block(s,baseline,l)
  before=np.mean((tp[:len(cal)]-sq[:len(cal)])**2)
  sq,res=factor(sq,tp,nc,nd,rmax,l)
  if res[1] is not None:
   for j,a in enumerate(res[1]): corrections[f'{l}_{j}']=a
  choices.append([l,res[2],res[3],res[0]])
  print('layer',l+1,'err',float(before),float(np.mean((tp[:len(cal)]-sq[:len(cal)])**2)),'rank',res[2],res[3], 'sec',round(time.time()-t,1),flush=True)
  clear()
 hp=p.norm(tp,'gpt_neox.final_layer_norm').reshape(-1,s.dim)
 hs=s.norm(sq,'gpt_neox.final_layer_norm').reshape(-1,s.dim)
 hb=s.norm(baseline,'gpt_neox.final_layer_norm').reshape(-1,s.dim)
 del tp,sq,baseline;clear()
 np.savez(f'{num}_{tag}_layer{rmax}.npz',**corrections)
 nbytes=os.path.getsize(f'{num}_{tag}_layer{rmax}.npz')
 np.savez(f'{num}_{tag}_states{rmax}.npz',hp=hp,hs=hs,hb=hb,ids=ids,nc=nc,nd=nd)
 res={}
 for name,m,h in [('ref',p,hp),('base',s,hb),('layer',s,hs)]:
  sub=ids[len(cal):] if name=='base' else ids
  loss,acc=score(m,h,sub);offset=0 if name=='base' else len(cal)
  res[name]=dict(loss=loss[offset:].mean(1).tolist(),acc=acc[offset:].mean(1).tolist())
  print(name,'dev',float(np.exp(loss[offset:offset+len(dev)].mean())),'test',float(np.exp(loss[offset+len(dev):].mean())),flush=True)
 res.update(num=num,base_tag=tag,ref_tag=ref,params=s.total,basebytes=s.bytes,refbytes=p.bytes,layerbytes=nbytes,cal=len(cal),dev=len(dev),test=len(test),choices=choices)
 json.dump(res,open(f'{num}_{tag}_rep{rmax}.json','w'))
 print('rate',8*(s.bytes+nbytes)/s.total,'sec',time.time()-t,flush=True)
if __name__=='__main__':main(int(sys.argv[1]),sys.argv[2],sys.argv[3],int(sys.argv[4]))
