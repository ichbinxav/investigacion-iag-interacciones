from variants import *
def compare(split,i):
 v=Model(70,'v4c');s=Model(70,'safe')
 y=np.load(split+'.npy')[i*4:i*4+4,1:].ravel()
 h=load('v4c',split,i)[:,-1];g=load('safe',split,i)
 order=np.argsort(v.mapping);y=v.mapping[y]
 # avoid retaining two output matrices in RAM
 path='head.tmp'
 R=np.memmap(path,dtype='f',mode='w+',shape=(50304,512))
 for j,w in s.stream('embed_out.weight'):R[j:j+len(w)]=w
 R.flush()
 den=np.full((4,len(y)),-np.inf);truth=np.zeros_like(den)
 gram=np.zeros((5,len(y)))
 for j,w in v.stream('embed_out.weight'):
  r=R[order[j:j+len(w)]];a=g@r.T;b=h@r.T;c=g@w.T;d=h@w.T
  sel=np.where((y>=j)&(y<j+len(w)))[0]
  for k,z in enumerate([a,b,c,d]):
   den[k]=np.logaddexp(den[k],logsumexp(z,1));truth[k,sel]=z[sel,y[sel]-j]
  u=(b-a).astype(float);t=(d-b).astype(float)
  gram+=np.array([(u*u).sum(1),(t*t).sum(1),(u*t).sum(1),u.sum(1),t.sum(1)])
 del R;os.remove(path)
 A,B,C,U,V=gram;A-=U**2/50304;B-=V**2/50304;C-=U*V/50304
 print(split,i,*np.exp((den-truth).mean(1)),(C>0).sum(),C.sum()/np.sqrt(A.sum()*B.sum()),np.mean(np.sqrt((A+B+2*C)/(A+B))),flush=True)
for t in ('test','extra'): compare(t,0)
