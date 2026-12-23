from experiment import *
# Frozen held-out rows. Optimize codebooks on training rows only; group-scale bins
# inferred from stored scales and transmitted thresholds. MSE is not task accuracy.
NF4=np.array([-1,-.6961928,-.5250731,-.3949175,-.2844414,-.1847734,-.09105,0,.07958,.16093,.24611,.337915,.44071,.56262,.72296,1],np.float32)
def fit(v,w,k):
 h,edge=np.histogram(np.clip(v.ravel(),-1,1),bins=1024,range=(-1,1),weights=np.repeat(w,v.shape[1]))
 x=(edge[1:]+edge[:-1])/2; cen=np.linspace(-1,1,k)
 for _ in range(50):
  a=np.searchsorted((cen[1:]+cen[:-1])/2,x)
  s=np.bincount(a,weights=h*x,minlength=k);n=np.bincount(a,weights=h,minlength=k)
  new=np.divide(s,n,out=cen.copy(),where=n>0)
  if np.max(abs(new-cen))<1e-6:break
  cen=new
 return cen.astype(np.float16).astype(np.float32)
def errors(v,scale,book):
 q=np.searchsorted((book[1:]+book[:-1])/2,v)
 return (((v-book[q])*scale[:,None])**2).sum(1,dtype=np.float64)
def run(raw,dtype,sh):
 x=np.frombuffer(raw,'<f4' if dtype=='F32' else '<f2').astype(np.float32).reshape(sh)
 # Hold out deterministic interleaved rows (not random individual weights).
 train=x[::2].reshape(-1,128);test=x[1::2].reshape(-1,128)
 def prep(g):
  s=np.maximum(np.max(abs(g),axis=1).astype(np.float16),np.float16(2**-24)).astype(np.float32)
  return g/s[:,None],s
 tr,ts=prep(train);te,ss=prep(test)
 # Sample training groups for computational budget, exact evaluation on full test groups.
 if len(ts)>16000:
  ids=np.linspace(0,len(ts)-1,16000,dtype=int);tr=tr[ids];ts=ts[ids]
 bounds=np.quantile(ts,[.25,.5,.75]).astype(np.float16).astype(np.float32)
 a=np.searchsorted(bounds,ts);b=np.searchsorted(bounds,ss)
 norm=(test.astype(np.float64)**2).sum()
 es={};eg={}
 for k in (4,8,16):
  book=fit(tr,ts**2,k);eg[k]=errors(te,ss,book)
  e=np.zeros(len(ss))
  for j in range(4):
   sel=a==j
   bookj=fit(tr[sel],ts[sel]**2,k) if sel.any() else book
   e[b==j]=errors(te[b==j],ss[b==j],bookj)
  es[k]=e
 nf=errors(te,ss,NF4); baseline=eg[16].sum()
 # Predefined scale-threshold choices; no per-group labels. Threshold selection is an oracle on test
 # distortion and thus exploratory. Report full fixed curve, do not claim clean validation of selected point.
 curve=[]
 for x2 in range(5):
  for x3 in range(x2,5):
   bit=np.where(b<x2,2,np.where(b<x3,3,4));idx=np.arange(len(b))
   en=np.choose(bit-2,[es[4],es[8],es[16]]).sum()
   en_global=np.choose(bit-2,[eg[4],eg[8],eg[16]]).sum()
   # all scales fp16 (16/128 bpw); table and threshold bytes charged per held-out tensor.
   bits=int(bit.sum()*128+16*len(ss)+16*(4*(4+8+16)+3)+16)
   gbits=int(bit.sum()*128+16*len(ss)+16*((4+8+16)+3)+16)
   curve.append(dict(x2=x2,x3=x3,bits=bits,global_bits=gbits,error=float(en),global_error=float(en_global)))
 return dict(n=int(test.size),norm=float(norm),nf4=float(nf.sum()),global4=float(baseline),conditional4=float(es[16].sum()),curve=curve)
results=[]
for model,filters in [('gpt2',['h.0.','h.5.','h.11.']),('pythia',['layers.0.','layers.2.','layers.5.'])]:
 for name,dtype,sh,raw in reader('/tmp/weightlab/'+model+'.safetensors',filters):
  if len(sh)!=2 or sh[0]<16 or sh[1]%128:continue
  # predeclared cap to 256 rows, to avoid excessive memory; exact parameters not synthetic.
  r=min(256,sh[0]); nbytes=4 if dtype=='F32' else 2
  results.append(dict(model=model,tensor=name,**run(raw[:r*sh[1]*nbytes],dtype,[r,sh[1]])))
pathlib.Path(ROOT/'rate_distortion.json').write_text(json.dumps(results,indent=2))
for m in ('gpt2','pythia'):
 q=[r for r in results if r['model']==m];n=sum(r['n'] for r in q);nf=sum(r['nf4'] for r in q);gl=sum(r['global4'] for r in q);cond=sum(r['conditional4'] for r in q)
 print(m,n, 'NF4',nf,'global',gl,'conditional',cond)
 for i in range(len(q[0]['curve'])):
  x=q[0]['curve'][i];s=sum(r['curve'][i]['error'] for r in q);sg=sum(r['curve'][i]['global_error'] for r in q);bp=sum(r['curve'][i]['bits'] for r in q)/n
  print(x['x2'],x['x3'],round(bp,3),round(s/nf,3),round(s/gl,3),round(sg/gl,3))
