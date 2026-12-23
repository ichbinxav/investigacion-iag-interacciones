"""Finite-direction Jacobian of the full network, exact softmax Fisher on it."""
import os,time,json
import numpy as np
from scipy.special import logsumexp
from pcore import Pythia,trim
from globalfit import castc,apply,scaled,serial,evaluate_many
from scipy.linalg import solve
def main():
 t=time.time();s=Pythia(1000,'mix');p=Pythia(1000,'ref')
 z=np.load('1000_mix_states128.npz');ids=z['ids'];cal=ids[:4,:33];dev=ids[12:16];hp=z['hp'].reshape(-1,64,s.d)[:4,:32].reshape(-1,s.d)
 prior=np.load('1000_mix_layer128.npz')
 cs=[]
 for l in range(s.L):
  if f'{l}_0' in prior:cs.append(castc(prior[f'{l}_0'][:,:12],prior[f'{l}_1'][:12]))
  else:cs.append(None)
 assert serial(cs)+s.size<=s.n*5//16
 # 8 disjoint pairs, interleaved early/late to capture long-range directions.
 groups=[(l,7-l,8+l,15-l) for l in range(4)];K=len(groups);eps=.125;B=len(cal)
 # Batched baseline and plus/minus response. All weights decoded once per pass.
 x0=s.embed(cal);hb=None;js=[]
 for start in range(0,K,2):
  ks=list(range(start,min(start+2,K)))
  x=np.concatenate([x0.copy() for _ in range(1+2*len(ks))],axis=0)
  for l in range(s.L):
   x=s.block(x,l)
   k=next(k for k,g in enumerate(groups) if l in g)
   if k in ks:
    k=ks.index(k)
    for j,sign in [(1+2*k,1),(2+2*k,-1)]:
     sl=slice(j*B,(j+1)*B);x[sl]=apply(x[sl],cs[l],sign*eps)
  h,_=s.final(x);h=h.reshape(1+2*len(ks),-1,s.d)
  if hb is None:hb=h[0].copy()
  js.extend((h[1::2]-h[2::2])/(2*eps))
  print('Jacobian directions',start+len(ks),round(time.time()-t,1),flush=True)
  del x,h;trim()
 J=np.stack(js)
 N=len(hb)
 R=np.empty((s.V,s.d),'f2')
 for i,w in p.head():R[s.mapping[i:i+len(w)]]=w.astype('f2')
 ds=np.full(N,-np.inf);dt=ds.copy()
 for i,w in s.head():
  ds=np.logaddexp(ds,logsumexp(hb@w.T,1));dt=np.logaddexp(dt,logsumexp(hp@R[i:i+len(w)].astype('f').T,1))
 F=np.zeros((K,K),'d');G=np.zeros(K,'d');mu=np.zeros((N,K),'d');kl=0.
 for i,w in s.head():
  j=i+len(w);a=hb@w.T;b=hp@R[i:j].astype('f').T
  q=np.exp(a-ds[:,None]);p0=np.exp(b-dt[:,None]);kl+=np.sum(p0*(b-dt[:,None]-a+ds[:,None]))
  D=(J@w.T).transpose(1,2,0).astype('d')
  G+=np.einsum('nv,nvk->k',q-p0,D,optimize=True)
  mu+=np.einsum('nv,nvk->nk',q,D,optimize=True)
  c=(D*np.sqrt(q)[:,:,None]).reshape(-1,K);F+=c.T@c
 F=(F-mu.T@mu)/N;G/=N
 # Hessian of KL in the affine-logit approximation (not the full nonlinear net).
 reg=max(1e-8,np.mean(np.diag(F))*.4)
 b=-solve(F+np.eye(K)*reg,G,assume_a='pos');d=-G/(np.diag(F)+reg)
 b=b.clip(-2,2);d=d.clip(-2,2)
 def coeff(c):
  out=[]
  for l in range(s.L):
   k=next(k for k,g in enumerate(groups) if l in g);out.append(scaled([cs[l]],c[k])[0])
  return out
 def metrics(c):
  lin=float(G@c);both=float(c@F@c);diag=float((c*c*np.diag(F)).sum());return dict(linear=lin,quadratic=both,diagonal=diag,cross=both-diag,surrogate=lin+.5*both)
 print('KL',kl/N,'eig',np.linalg.eigvalsh(F),'full',b,metrics(b),'diag',d,metrics(d),flush=True)
 del R;trim()
 opts=[('base',None,0.),('positive',cs,1.),('full@0.5',coeff(b),.5),('full@1',coeff(b),1.),('diag@0.5',coeff(d),.5),('diag@1',coeff(d),1.)]
 devres=evaluate_many(s,dev,opts,3);best=min(devres,key=lambda k:devres[k]['ppl']);print('fisher best',best,flush=True)
 sel=next((c,a) for k,c,a in opts if k==best)
 if sel[0] is not None:
  selected=scaled(sel[0],sel[1]);size=serial(selected,path='fisher_selected.npz')
 else:selected=None;size=0
 # selection solely development, then same fixed test windows as primary WL9
 test=np.load('blind.npy')[1::4,:65]
 parts=[evaluate_many(s,a,[('fisher_selected',selected,1.)],1)['fisher_selected'] for a in np.array_split(test,2)]
 loss=sum([a['loss'] for a in parts],[]);acc=sum([a['acc'] for a in parts],[]);testres={'fisher_selected':dict(ppl=float(np.exp(np.mean(loss))),loss=loss,acc=acc)}
 out=dict(params=s.n,basebytes=s.size,correctionbytes=size,selected=best,baseline_kl=kl/N,F=F.tolist(),gradient=G.tolist(),full=b.tolist(),diag=d.tolist(),full_surrogate=metrics(b),diag_surrogate=metrics(d),eigen=np.linalg.eigvalsh(F).tolist(),groups=groups,dev=devres,test=testres,seconds=time.time()-t,cal_predictions=N)
 json.dump(out,open('fisher_result.json','w'));print('done',time.time()-t,flush=True)
if __name__=='__main__':main()
