"""Global loss gradients, sensitivity/rate allocation, shared and correlated directions."""
import os,sys,time,json
import numpy as np
from scipy.linalg import qr,eigh,svd,solve
from common import objective,trim

def apply(x,c,a=1.):
 if not c:return x
 u,v,b,g=c
 y=x
 if u is not None:y=y+np.float32(a)*(x@u.astype('f')@v.astype('f'))
 if b is not None:y=y+np.float32(a)*b.astype('f')
 if g is not None:y=y+np.float32(a)*x*g.astype('f')
 return y
def vjp_adapt(grad,c):
 if not c:return grad
 u,v,b,g=c;out=grad.copy()
 if u is not None:out+=(grad@v.astype('f').T)@u.astype('f').T
 if g is not None:out+=grad*g.astype('f')
 return out
def forward(s,ids,corr=None):
 x=s.embed(ids)
 for l in range(s.L):x=apply(s.block(x,l),None if corr is None else corr[l])
 h,_=s.final(x);return h
def back(s,ids,teacher=None,th=None,cor=None):
 x=s.embed(ids);st=[]
 for l in range(s.L):
  st.append(x);x=apply(s.block(x,l),None if cor is None else cor[l])
 h,c=s.final(x)
 loss,dx,nll=objective(s,h,ids,teacher,th,True)
 dx=s.final_b(dx,c);del h,c
 print('global calibration loss',loss,'nll',nll.mean(),flush=True)
 for l in reversed(range(s.L)):
  x,c=s.block(st[l],l,True)
  yield l,x,dx
  dx=s.backward(vjp_adapt(dx,None if cor is None else cor[l]),c)
  del c,x;trim()
def cast(a):return None if a is None else np.ascontiguousarray(a,dtype='f2')
def castc(u=None,v=None,b=None,g=None):return tuple(cast(x) for x in (u,v,b,g))
def serial(cs,shared=None,path=None):
 D={}
 if shared is not None:D['shared']=cast(shared)
 for l,c in enumerate(cs):
  if c is None:continue
  for i,t in enumerate(c):
   if t is not None and not (i==1 and shared is not None):D[f'{l}_{i}']=cast(t)
 if path:np.savez(path,**D);return os.path.getsize(path)
 # exact overhead by constructing in memory
 import io
 q=io.BytesIO();np.savez(q,**D);return q.tell()
def readcs(path,L):
 z=np.load(path);shared=z['shared'] if 'shared' in z else None;out=[]
 for l in range(L):
  c=[z[f'{l}_{j}'] if f'{l}_{j}' in z else None for j in range(4)]
  if shared is not None and c[0] is not None:c[1]=shared
  out.append(tuple(c) if any(t is not None for t in c) else None)
 return out
def scaled(cs,a):
 return [None if c is None else castc(c[0],None if c[1] is None else c[1].astype('f')*a,None if c[2] is None else c[2].astype('f')*a,None if c[3] is None else c[3].astype('f')*a) for c in cs]
def shared_projection(cs,r,D,rng):
 vv=np.vstack([c[1].astype('f') for c in cs if c and c[1] is not None])
 # weighted rows already include the signed global coefficient
 Q=qr(vv.T@(vv@rng.standard_normal((D,r+8),dtype='f')),mode='economic')[0]
 M=vv@Q;_,_,V=svd(M,full_matrices=False,check_finite=False)
 B=cast(V[:r]@Q.T);bf=B.astype('f');out=[]
 for c in cs:
  if c is None:out.append(None);continue
  u,v,b,g=c
  if u is None:out.append(c);continue
  a=u.astype('f')@(v.astype('f')@bf.T)
  out.append(castc(a,B,b,g))
 # Frobenius energy in direction dictionary, not a measure of output quality
 energy=float(np.sum((vv@bf.T)**2)/np.sum(vv**2))
 return out,B,energy
def correlated(X,G,rank,rng):
 # randomized SVD of the normalized gradient X^T G, no dense D-by-D matrix
 x=X.reshape(-1,X.shape[-1]);g=G.reshape(x.shape)
 sd=np.sqrt(np.mean(x*x,axis=0)).clip(.02)
 a=x/sd
 Q=qr(a.T@(g@rng.standard_normal((g.shape[-1],rank+8),dtype='f')),mode='economic')[0]
 _,sv,V=svd((a@Q).T@g,full_matrices=False,check_finite=False)
 # recover left-singular vectors directly via K v, normalize 
 U=a.T@(g@V[:rank].T);U/=np.linalg.norm(U,axis=0,keepdims=True).clip(1e-10)
 U/=sd[:,None]
 f=x@U
 # set comparable RMS perturbation (~1% residual RMS) and negative adjoint direction
 rms=np.sqrt(np.mean(x*x));mag=.012*rms/(np.sqrt(np.mean(f*f))*np.sqrt(rank/x.shape[1])+1e-8)
 U=U*np.sqrt(mag);V=-V[:rank]*np.sqrt(mag)
 return castc(U,V,None,None)
def produce(s,ids,teacher=None,th=None,prior=None):
 rng=np.random.default_rng(20261220);B=ids.shape[0];T=ids.shape[1]-1
 R={};C={};A={};di={};scorelist=[]
 for l,x,g in back(s,ids,teacher,th):
  rms=np.sqrt((x*x).mean((0,1))).clip(.02)
  gb=(g*rms).mean(1);gg=(g*x).mean(1)
  def norm(g):
   a=np.sqrt(np.mean(g*g,axis=0));return np.mean(g,axis=0)/(a+np.median(a)*.5+1e-10)
  # small joint diagonal updates across all layers; no stored training data
  di[l]=castc(b=-.04*rms*norm(gb),g=-.015*norm(gg))
  C[l]=correlated(x,g,16,rng)
  if prior is not None and f'{l}_0' in prior:
   u,v=prior[f'{l}_0'],prior[f'{l}_1']
   X=x@u.astype('f');G=g@v.astype('f').T
   J=(X*G).mean(1) # per-window gradient of global loss wrt each rank component
   R[l]=(u,v,J)
   for j in range(J.shape[1]):
    # normalized sensitivity with ridge; ties broken by indices
    mean=J[:,j].mean();power=(J[:,j]**2).mean()
    scorelist.append((float(abs(mean)/np.sqrt(power+1e-12)),l,j,float(abs(mean))))
  print('adjoint layer',l,'std',float(x.std()),'gradient rms',float(np.sqrt(np.mean(g*g))),flush=True)
 n=s.L;D=s.d;cap=s.n*5//16-s.size
 local=[None]*n;adaptive=[None]*n;full=[di[l] for l in range(n)]
 corr=[C[l] for l in range(n)]
 variants={}
 def add(name,cs,shared=None):
  size=serial(cs,shared)
  if size<=cap:variants[name]=(cs,shared,size)
  else:print('overbudget',name,size,cap,flush=True)
 add('diagonal',full)
 add('correlation',corr)
 combined=[castc(*corr[l][:2],*full[l][2:]) for l in range(n)]
 add('correlation+diagonal',combined)
 # allocate actual bytes, keep room for npz overhead and diagonal terms
 if not R:
  sh,Basis,energy=shared_projection(corr,24,D,rng)
  add('correlation_shared',sh,Basis);print('shared projection energy',energy,flush=True)
 if R:
  slots=int((cap-serial(full)-n*800-16384)//(D*4))
  same=min(12,max(1,slots//len(R)))
  for l,(u,v,J) in R.items():local[l]=castc(u[:,:same],v[:same],None,None)
  add('local_positive',local)
  # select highest absolute normalized derivative, with absolute strength as a tiebreaker;
  # more components in sensitive layers; no arbitrary uniform rank
  order=sorted(scorelist,key=lambda z:(z[0],z[3]),reverse=True)[:slots]
  G=np.stack([R[l][2][:,j] for _,l,j,_ in order],axis=1).astype('d')
  mean=G.mean(0);sd=np.sqrt((G*G).mean(0)).clip(1e-8)
  H=(G/sd).T@(G/sd)/B
  beta=solve(H+np.eye(len(order))*4.,-mean/sd,assume_a='pos')/sd
  # normalization leaves signs and relative magnitudes intact and caps the max change
  beta=beta/(np.max(abs(beta))+1e-12)*1.5
  idx={};gs={}
  for k,(_,l,j,_) in enumerate(order):idx.setdefault(l,[]).append(j);gs.setdefault(l,[]).append(beta[k])
  for l,j in idx.items():
   u,v,_=R[l];adaptive[l]=castc(u[:,j],v[j].astype('f')*np.array(gs[l],dtype='f')[:,None],None,None)
  ag=[castc(*(adaptive[l][:2] if adaptive[l] else (None,None)),*full[l][2:]) for l in range(n)]
  add('fisher_adaptive',adaptive);add('fisher+diagonal',ag)
  # shared output dictionary, careful counts: one common V and each layer's U
  rr=min(24,int((cap-serial(full)-n*800-16384)//(2*D*(n+1))))
  if rr>0:
   sh,Basis,energy=shared_projection(adaptive,rr,D,rng)
   add('shared',sh,Basis);print('shared projection energy',energy,'rank',rr,flush=True)
  print('allocation',slots,'chosen',len(order),'ranks',{l:len(v) for l,v in idx.items()},'negative',int((beta<0).sum()),'positive',int((beta>0).sum()),'slope',float((G.mean(0)*beta).sum()),flush=True)
 return variants
def evaluate_many(s,ids,options,group=3):
 out={};B=len(ids)
 for j in range(0,len(options),group):
  opts=options[j:j+group];x=s.embed(ids);x=np.concatenate([x.copy() for name,cs,a in opts],0)
  for l in range(s.L):
   x=s.block(x,l)
   for k,(name,cs,a) in enumerate(opts):
    if cs:x[k*B:(k+1)*B]=apply(x[k*B:(k+1)*B],cs[l],a)
  h,_=s.final(x)
  for k,(name,cs,a) in enumerate(opts):
   loss,acc=objective(s,h[k*B:(k+1)*B],ids)
   out[name]={'ppl':float(np.exp(loss.mean())),'loss':loss.mean(1).tolist(),'acc':acc.mean(1).tolist()}
   print(name,out[name]['ppl'],flush=True)
  trim()
 return out
def select(s,variants,dev,prefix):
 # choose one global strength on development, with no corrections as a control.
 options=[('base',None,0.)]
 for k,(c,sh,n) in variants.items():
  for a in [.5,1.]:options.append((k+f'@{a}',c,a))
 print('--- DEVELOPMENT ---',len(options),flush=True)
 r=evaluate_many(s,dev,options,3)
 best=min(r,key=lambda k:r[k]['ppl'])
 if best=='base':c=None;size=0
 else:
  key,a=best.split('@');a=float(a);cs,sh,_=variants[key]
  c=scaled(cs,a)
  # if shared scale its basis once, not each copy
  size=serial(c,None if sh is None else sh.astype('f')*a,prefix+'.npz')
  assert size+s.size<=s.n*5//16,(size,s.size,s.n)
  c=readcs(prefix+'.npz',s.L)
 print('selected',best,'bytes',size,'rate',8*(s.size+size)/s.n,flush=True)
 return best,c,size,r
