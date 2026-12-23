from core26 import *
def tables():
 src=Chosen('negative');full=cache(Model(70,'fp'))
 order=np.argsort(src.mapping);x=np.load('fp_hidden.npy')
 u=np.linalg.eigh(x.T@x)[1][:,-1:].T.copy()
 plan=e8.factor(x,.05)
 for k in ('gpt_neox.embed_in.weight','embed_out.weight'):
  orig=np.vstack([w for i,w in full.stream(k)])[order]
  for i,sh,off,n in src.idx[k]:
   w=orig[i:i+sh[0]]
   if k.startswith('gpt'):
    b=b'E'+e8.matrix(w,None,n-1,True)[0]
   else:
    # Preserve the dominant direction of the teacher exactly up to float rounding.
    a=w@u.T;res=w-a@u
    prefix=b'P'+frame(u.tobytes())+frame(a.tobytes())+b'E'
    b=prefix+e8.matrix(res,plan,n-len(prefix),True)[0]
   assert len(b)<=n and np.isfinite(unpack(sh,b)).all()
   Path(k+str(i)+'.q').write_bytes(b)
   if i%5120==0:print(k,i,len(b),n,flush=True)
if __name__=='__main__':
 tables()
 full=Model(70,'fp');src=Chosen('negative')
 write('orig26',full,src)
 m=cache(Fresh('orig26'))
 for ds in ['dev','hold']:score(m,'orig26',ds)
