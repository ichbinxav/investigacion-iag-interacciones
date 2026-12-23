from experiment import *
NF4=np.array([-1,-.6961928,-.5250731,-.3949175,-.2844414,-.1847734,-.09105,0,.07958,.16093,.24611,.337915,.44071,.56262,.72296,1],np.float32)
def fit(v,w,lam,k=16):
 v=np.clip(v.ravel(),-1,1); reps=np.repeat(w,v.size//w.size)
 h,edge=np.histogram(v,bins=512,range=(-1,1));wh,_=np.histogram(v,bins=512,range=(-1,1),weights=reps)
 x=(edge[1:]+edge[:-1])/2
 cen=NF4.copy();prob=np.ones(k)/k
 for _ in range(60):
  a=np.argmin(wh[:,None]*(x[:,None]-cen[None,:])**2+lam*h[:,None]*(-np.log2(prob))[None,:],axis=1)
  s=np.bincount(a,weights=wh*x,minlength=k);n=np.bincount(a,weights=wh,minlength=k)
  new=np.divide(s,n,out=cen.astype(float).copy(),where=n>0)
  counts=np.bincount(a,weights=h,minlength=k);pr=(counts+0.5)/(h.sum()+0.5*k)
  if np.max(abs(new-cen))<1e-6 and np.max(abs(prob-pr))<1e-6:break
  cen=new;prob=pr
 return cen.astype(np.float16).astype(np.float32),prob
def prep(g):
 s=np.maximum(np.max(abs(g),axis=1).astype(np.float16),np.float16(2**-24)).astype(np.float32)
 return g/s[:,None],s
def evaluate(te,ss,group,bks,probs,lam,extra):
 codes=np.empty(te.shape,np.uint8);err=0.
 for j,book in enumerate(bks):
  sel=group==j; v=te[sel]; s=ss[sel]
  if not len(v):continue
  cost=(v[:,:,None]-book)**2*s[:,None,None]**2+lam*(-np.log2(probs[j]))[None,None,:]
  q=np.argmin(cost,axis=2).astype(np.uint8);codes[sel]=q
  err+=float(np.sum(((v-book[q])*s[:,None])**2,dtype=np.float64))
 e=codes.ravel();ctx=np.repeat(group.astype(np.uint8),128);k=len(bks)
 payload=encode(e,ctx,hist(e,ctx,k))
 assert np.array_equal(decode(payload,ctx,k),e)
 sb=ss.astype(np.float16).tobytes();scale=min(len(z(sb)),len(sb))+5
 # charge codebook/threshold bytes and selector; actual code stream verifies exact codes;
 # the representation's scale/codebook metadata is counted, not written as a full model archive.
 return err,len(payload)+scale+extra+1
results=[]
for model,filters in [('gpt2',['h.0.','h.5.','h.11.']),('pythia',['layers.0.','layers.2.','layers.5.'])]:
 for name,dtype,sh,raw in reader('/tmp/weightlab/'+model+'.safetensors',filters):
  if len(sh)!=2 or sh[0]<16 or sh[1]%128:continue
  r=min(128,sh[0]); nbytes=4 if dtype=='F32' else 2
  x=np.frombuffer(raw[:r*sh[1]*nbytes],'<f4' if dtype=='F32' else '<f2').astype(np.float32).reshape(r,sh[1])
  tr,ts=prep(x[::2].reshape(-1,128));te,ss=prep(x[1::2].reshape(-1,128))
  # thresholds stored as FP16, derived from training scale only
  bounds=np.quantile(ts,[.25,.5,.75]).astype(np.float16).astype(np.float32)
  a=np.searchsorted(bounds,ts);b=np.searchsorted(bounds,ss)
  zero=np.zeros_like(b)
  nf,nb=evaluate(te,ss,b,[NF4]*4,[np.ones(16)/16]*4,0,6)
  rows=[]
  for factor in [0,.001,.002,.004,.008,.016]:
   lam=float(factor*np.mean(ts**2))
   gl,gp=fit(tr,ts**2,lam)
   gerr,gsize=evaluate(te,ss,zero,[gl],[gp],lam,32)
   books=[];probs=[]
   for j in range(4):
    sel=a==j
    u,v=fit(tr[sel],ts[sel]**2,lam) if sel.any() else (gl,gp);books.append(u);probs.append(v)
   er,size=evaluate(te,ss,b,books,probs,lam,4*32+6)
   rows.append(dict(factor=factor,err=er,size=size,global_err=gerr,global_size=gsize))
  results.append(dict(model=model,tensor=name,n=te.size,nferr=nf,nfsize=nb,curve=rows))
pathlib.Path(ROOT/'ecsq.json').write_text(json.dumps(results,indent=2))
for m in ('gpt2','pythia'):
 q=[r for r in results if r['model']==m];n=sum(r['n'] for r in q);nf=sum(r['nferr'] for r in q);nb=sum(r['nfsize'] for r in q)
 print(m,n,'NF4',nf,'bits',8*nb/n)
 for i in range(len(q[0]['curve'])):
  print(q[0]['curve'][i]['factor'],round(sum(r['curve'][i]['err'] for r in q)/nf,4),round(8*sum(r['curve'][i]['size'] for r in q)/n,4),round(sum(r['curve'][i]['global_err'] for r in q)/nf,4),round(8*sum(r['curve'][i]['global_size'] for r in q)/n,4))
