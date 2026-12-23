from path11 import *
from gemm11 import dot
from reader11 import read_tiny
def score(split):
 with np.load(R/(split+'.npz')) as file:
  assert int(file['l'])==27
  cs=file['candidates'];x=file['x'];assert len(x)==len(cs)
 cy=ids[6:,1:] if split=='main' else np.load('extra.npy')[:8,1:]
 y=cy.ravel()
 w=read_tiny(out,27)['model.norm.weight']
 for i in range(len(x)):x[i]=norm(x[i],w,1e-6)
 shape=x.shape[:2];assert shape[1]==N
 mx=np.full(shape,-np.inf);den=np.zeros(shape);hit=np.full(shape,np.nan);pred=np.zeros(shape,'i')
 for j in range(19):
  s=j*8192;h=e8.recover((out/f'H{j}.e8').read_bytes(),(min(V-s,8192),D))
  sel=np.where((y>=s)&(y<s+len(h)))[0]
  for i in range(0,len(cs),3):
   g=slice(i,i+3)
   z=dot(x[g].reshape(-1,D),h.T).reshape(len(x[g]),N,len(h))
   hit[g,sel]=z[:,sel,y[sel]-s]
   cur=z.max(2);pred[g]=np.where(cur>mx[g],z.argmax(2)+s,pred[g]);new=np.maximum(mx[g],cur)
   z-=cur[:,:,None];np.exp(z,out=z)
   den[g]=den[g]*np.exp(mx[g]-new)+z.sum(2,dtype='d')*np.exp(cur-new);mx[g]=new
   del z
  print(split,j,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
  del h
 loss=mx-hit+np.log(den)
 assert np.isfinite(loss).all()
 np.savez('sweep_'+split+'.npz',candidates=cs,labels=y,pred=pred,loss=loss,acc=pred==y,conf=1/den)
 print('Mean NLL',loss.mean(1),'PPL',np.exp(loss.mean(1)),'hits',(pred==y).sum(1),flush=True)
if __name__=='__main__':score(sys.argv[1] if len(sys.argv)>1 else 'main')
