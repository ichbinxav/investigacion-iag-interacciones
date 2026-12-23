from core26 import *
def build(target):
 name='wl'+str(int(target*100))
 full=cache(Model(70,'fp'));src=Chosen('negative');out=Writer(70,name)
 order=np.argsort(src.mapping);out.add('_order',0,[0],z(order.astype('<u2').tobytes()))
 delta=target-2.5
 def hook(k,w,x):
  seed=Path(k+'.q').read_bytes()[1]
  plan=e8.factor(rotation(x,seed),.025)
  budget=int(w.size*(3.92+delta)/8)
  b=b'W'+bytes([seed])+e8.matrix(rotation(w,seed),plan,budget-2)[0]
  out.add(k,0,list(w.shape),b)
  return w
 x=full.hidden(np.load('cal.npy'),hook)
 u=np.linalg.eigh(x.T@x)[1][:,-1:].T.copy()
 plan=e8.factor(x,.05)
 for k,arr in full.idx.items():
  if 'layers' in k and len(arr[0][1])==2:continue
  if 'embed' not in k:
   w=full.weight(k);out.add(k,0,list(w.shape),b'F'+w.astype('<f2').tobytes());continue
  orig=np.vstack([w for i,w in full.stream(k)])[order]
  for i,sh,off,n in src.idx[k]:
   w=orig[i:i+sh[0]];n+=int(w.size*delta/8)
   if k.startswith('gpt'):
    b=b'E'+e8.matrix(w,None,n-1,True)[0]
   else:
    a=w@u.T;res=w-a@u
    prefix=b'P'+frame(u.tobytes())+frame(a.tobytes())+b'E'
    b=prefix+e8.matrix(res,plan,n-len(prefix),True)[0]
   assert len(b)<=n
   out.add(k,i,sh,b)
 out.finish();assert out.n==full.total and os.stat(out.name).st_size*8/out.n<=target
 return name
if __name__=='__main__':
 for target in map(float,sys.argv[1:]):
  name=build(target);m=cache(Fresh(name))
  for ds in ('dev','hold'):score(m,name,ds)
  del m
