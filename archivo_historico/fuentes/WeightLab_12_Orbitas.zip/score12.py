from eval12 import *
def score():
 with np.load(R/'latest.npz') as f:
  assert int(f['i'])==27 and str(f['key'])==hashlib.sha256(Path('plans12.json').read_bytes()).hexdigest()
  x=f['x']
 y=np.concatenate((np.load('test7.npy')[:8,1:],np.load('extra.npy')[:8,1:])).ravel()
 assert x.shape==(len(CODES),2048,D) and len(y)==2048
 loss,pred,conf=assess(x,y)
 np.savez('scores12.npz',names=CODES,labels=y,pred=pred,loss=loss,acc=pred==y,conf=conf)
 print('PPL main & extra',np.exp(loss.reshape(len(x),2,1024).mean(-1)),'hits',(pred==y).sum(1),flush=True)
def assess(x,y):
 w=read_tiny(out,27)['model.norm.weight'];x=norm(x,w,1e-6)
 shape=x.shape[:2];mx=np.full(shape,-np.inf);den=np.zeros(shape)
 hit=np.full(shape,np.nan);pred=np.zeros(shape,'i')
 for j in range(19):
  s=j*8192;h=e8.recover((out/f'H{j}.e8').read_bytes(),(min(V-s,8192),D))
  sel=np.where((y>=s)&(y<s+len(h)))[0]
  for i in range(len(x)):
   z=dot(x[i],h.T)
   hit[i,sel]=z[sel,y[sel]-s]
   cur=z.max(1);pred[i]=np.where(cur>mx[i],z.argmax(1)+s,pred[i]);new=np.maximum(mx[i],cur)
   z-=cur[:,None];np.exp(z,out=z)
   den[i]=den[i]*np.exp(mx[i]-new)+z.sum(1,dtype='d')*np.exp(cur-new);mx[i]=new
   del z
  print('head',j,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
  del h
 loss=mx-hit+np.log(den)
 assert np.isfinite(loss).all() and (loss>=0).all()
 return loss,pred,1/den
if __name__=='__main__':score()
