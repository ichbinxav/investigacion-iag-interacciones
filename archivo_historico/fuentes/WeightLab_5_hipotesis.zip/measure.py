from variants import *
def measure(tag,i,ref):
 y=np.load(tag+'.npy')[i*4:i*4+4,1:].ravel()
 m=Model(70,'safe' if ref else 'v4c')
 if hasattr(m,'mapping'):y=m.mapping[y]
 h=load(m.mode,tag,i)
 names=['safe'] if ref else ['base','cross','geom','joint','haar','kl','combo']
 H=[h] if ref else [apply(k,h) for k in names]
 den=np.full((len(H),len(y)),-np.inf);truth=np.zeros_like(den);best=den.copy();pred=truth.copy()
 for j,w in m.stream('embed_out.weight'):
  sel=np.where((y>=j)&(y<j+len(w)))[0]
  for k,x in enumerate(H):
   z=x@w.T;truth[k,sel]=z[sel,y[sel]-j]
   den[k]=np.logaddexp(den[k],logsumexp(z,1))
   mx=z.max(1);pred[k]=np.where(mx>best[k],j+z.argmax(1),pred[k]);best[k]=np.maximum(best[k],mx)
 for k,n in enumerate(names):
  sz=m.bytes+ (0 if n in ['safe','base'] else os.stat(n+'.patch').st_size)+(5120 if n=='combo' else 0)
  print(tag,i,n,sz,*((den[k]-truth[k]).reshape(4,-1).mean(1)),int((pred[k]==y).sum()),flush=True)
if __name__=='__main__':
 for tag in ['dev','test','extra']:
  for i in range(len(np.load(tag+'.npy'))//4):
   for r in [True,False]:measure(tag,i,r)
