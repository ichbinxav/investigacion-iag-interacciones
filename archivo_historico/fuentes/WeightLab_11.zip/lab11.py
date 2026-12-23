from globalfit import *
from qcore import Qwen
s=Qwen();base=readcs('q_trust.npz',28);zero=[None]*4
a=np.load('cal7.npy')[:,:65];x=np.load('train11.npy')
rng=np.random.default_rng(42)
def gradients(ex):
 t=x[:4];st=[]
 for i in range(24,28):
  st.append(t);t=apply(apply(s.block(t,i),base[i]),ex[i-24])
 h,c=s.final(t);loss,g,_=objective(s,h,a[:4],grad=True);print('cal',loss,flush=True)
 g=s.final_b(g,c);dirs=[];js=[]
 for j in reversed(range(4)):
  i=j+24;t,c=s.block(st[j],i,True);t=apply(t,base[i])
  d=correlated(t,g,48,rng);u,v=d[:2]
  js.append(((t@u.astype('f'))*(g@v.astype('f').T)).mean(1));dirs.append(d)
  g=s.backward(vjp_adapt(vjp_adapt(g,ex[j]),base[i]),c);del c;trim()
 return dirs[::-1],js[::-1]
def first(d,js):
 J=np.hstack(js).astype(float);F=J.T@J/4
 def coeff(M):
  w=np.linalg.solve(M+np.eye(len(M))*np.trace(M)/len(M),-J.mean(0))
  return (w/np.linalg.norm(w)*.055).reshape(4,-1)
 diag=coeff(np.diag(np.diag(F)))
 pair=coeff(F*(np.arange(192)[:,None]//96==np.arange(192)//96))
 full=coeff(F)
 def build(w,adapt=False):
  out=[]
  for j,(u,v,_,_) in enumerate(d):
   ix=np.where(abs(w[j])>=np.sort(abs(w).ravel())[-104])[0] if adapt else np.argsort(-abs(w[j]))[:26]
   out.append(castc(u[:,ix],v[ix].astype('f')*w[j,ix,None]))
  return out
 opts={'control':zero,'diag':build(diag),'fisher':build(full),'budget':build(full,True),'pair':build(pair)}
 common=svd(np.vstack([v.astype('f')*w[:,None] for (_,v,_,_),w in zip(d,full)]),full_matrices=False)[2][:40]
 opts['shared']=[castc(u.astype('f')@((v.astype('f')*w[:,None])@common.T),common) for (u,v,_,_),w in zip(d,full)]
 return opts
def evalset(ids,t,opts):
 n=len(ids);t=np.tile(t,(len(opts),1,1))
 for i in range(24,28):
  t=apply(s.block(t,i),base[i])
  for j,e in enumerate(opts.values()):
   sl=slice(j*n,j*n+n);t[sl]=apply(t[sl],e[i-24])
 l,acc=objective(s,s.final(t)[0],np.tile(ids,(len(opts),1)))
 r={k:v.mean(1).tolist() for k,v in zip(opts,np.split(l,len(opts)))}
 print({k:np.exp(np.mean(v)) for k,v in r.items()},flush=True);return r
def size(k,e):
 if k=='control':return s.size+os.stat('q_trust.npz').st_size
 return s.size+os.stat('q_trust.npz').st_size+serial(e,e[0][1] if k=='shared' else None,k+'11.npz')
if __name__=='__main__':
 opts=first(*gradients(zero));dev=evalset(a[4:],x[4:],opts)
 d,j=gradients(opts['pair'])
 inc=first(d,j)['pair']
 opts['iter']=[castc(np.hstack([p[0][:,:13],q[0][:,:13]]),np.vstack([p[1][:13],q[1][:13]])) for p,q in zip(opts['pair'],inc)]
 dev.update(evalset(a[4:],x[4:],{'iter':opts['iter']}))
 sizes={k:size(k,e) for k,e in opts.items()};print(sizes,flush=True);assert max(sizes.values())*8<=s.n*2.5
 best=min(list(dev)[1:],key=lambda k:np.mean(dev[k]));print('best',best,flush=True)
 json.dump(dict(dev=dev,sizes=sizes,best=best),open('dev11.json','w'))
 t=np.load('test11.npy');ids=np.load('test7.npy')[::3]
 r=evalset(ids,t,{best:readcs(best+'11.npz',4)})
 json.dump(r,open('res11.json','w'))
