from pack import *
from sparse import sparse
def prior(m):
 f=np.load('freq.npy').astype(float)
 # smooth training counts by a rank prior for unseen items
 return f+1.5*(18000/(np.arange(len(f))+2000))**1.25
def buildmix(num,mode,body,protect,limit=2.5):
 raw=Model(num,'fp');base=Model(num,body);high=base
 out=Writer(num,mode);u=np.load(str(num)+'_dir.npy')
 f=prior(raw);order=np.argsort(-f,kind='stable') if 'rank' not in mode else np.arange(len(f))
 if 'rank' in mode:f=np.sort(f)[::-1]
 out.add('_order',0,[0],z(order.astype('<u2').tobytes()))
 for k,arr in base.idx.items():
  if 'embed' in k:continue
  top=False
  if 'layers.' in k:
   l=int(k.split('.')[2]);top=l<protect or l>=raw.layers-protect
  src=high if top else base
  for i,sh,o,n in src.idx[k]:
   src.file.seek(o);out.add(k,i,sh,src.file.read(n))
 cap=int(limit*raw.total/8)-out.f.tell()-5000
 import tempfile;payloads=tempfile.TemporaryFile(dir=".");total=0;plans=[]
 for k in ('gpt_neox.embed_in.weight','embed_out.weight'):
  end=k=='embed_out.weight'
  off=raw.idx[k][0][2]
  mat=np.memmap(raw.path,offset=off,dtype='<f2',mode='r',shape=(50304,raw.dim))
  for i in range(0,len(order),1024):
   ids=order[i:i+1024];w=mat[ids].astype('f')
   # estimate price-quality tradeoff using frequency prior and the actual measured distortion of each block
   if end:a=w@u.T;res=w-a@u
   else:res=w
   d=np.maximum(np.mean(res*res,axis=1),1e-10)
   wt=f[ids]**.78
   common=(b'P'+frame(u.tobytes())+frame(a.tobytes())) if end else b''
   p=[]
   levels=[2,3,4,8,16,20,25,30,35,40,45,50]
   if mode.startswith('tail'):
    levels=([-32,-8,2,3] if i>=20480 else [-8,2,3,4,8,16])
   for level in levels:
    from e8 import matrix
    b=common+(b'E'+matrix(res,None,int(res.size*level/80))[0] if level>=20 else nf4(res) if level==16 else sparse(res,-level) if level<0 else scalar(res,level))
    q=unpack(w.shape,b)
    loss=float((np.mean((q-w)**2,axis=1)/d*wt).sum())
    p.append((len(b),loss,level,payloads.tell()));payloads.write(b)
   plans.append((k,i,w.shape,p))
  del mat
 def choose(lamb):
  prefs=[min(p,key=lambda c:c[1]+lamb*c[0]) for k,i,sh,p in plans]
  return sum(c[0] for c in prefs),prefs
 lo,hi=0.,100.
 assert choose(hi)[0]<=cap,(cap,choose(hi)[0])
 for _ in range(60):
  mid=(lo+hi)/2
  if choose(mid)[0]<=cap:hi=mid
  else:lo=mid
 size,prefs=choose(hi)
 # use remaining budget only if the replacement improves empirical distortion
 while True:
  opts=[((old[1]-c[1])/(c[0]-old[0]),j,c) for j,((k,i,sh,p),old) in enumerate(zip(plans,prefs)) for c in p if old[0]<c[0]<=old[0]+cap-size and c[1]<old[1]]
  if not opts:break
  _,j,c=max(opts);size+=c[0]-prefs[j][0];prefs[j]=c
 info=[]
 for (k,i,sh,p),c in zip(plans,prefs):
  payloads.seek(c[3]);out.add(k,i,sh,payloads.read(c[0]));info.append((k,i,c[2],c[0],c[1]))
 json.dump(info,open(f'{num}_{mode}.plan','w'));out.finish()
 assert out.n==raw.total and os.stat(out.name).st_size*8<=limit*raw.total
if __name__=='__main__':
 buildmix(70,'v4c','v4b',0)
 evaluate(70,'v4c','test')
 evaluate(70,'v4c','extra')
