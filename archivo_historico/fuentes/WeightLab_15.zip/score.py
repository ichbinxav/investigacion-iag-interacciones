from lab import *
from scipy.special import logsumexp
wait('layer27.npz')
x=norm(np.load('layer27.npz')['x'],read('model.norm.weight').astype('f'),1e-6)
y=ids[:,1:].ravel();den=np.full((7,N),-np.inf);hit=np.full_like(den,np.nan);mx=den.copy();pred=den.copy()
for j in range(19):
 p='H'+str(j);wait(p);t=np.memmap(p,'<f2','r').reshape(-1,D)
 for i in range(0,len(t),2048):
  start=j*8192+i;w=t[i:i+2048].astype('f')
  z=np.concatenate([x[0]@w.T,x[1]@quant(w,2,0).T,x[2:].reshape(-1,D)@quant(w).T]).reshape(7,N,-1)
  assert np.isfinite(z).all()
  den=np.logaddexp(den,logsumexp(z,axis=2))
  sel=np.where((y>=start)&(y<start+len(w)))[0];hit[:,sel]=z[:,sel,y[sel]-start]
  v=z.max(2);pred=np.where(v>mx,z.argmax(2)+start,pred);mx=np.maximum(mx,v)
 print(j,flush=True)
assert np.isfinite(hit).all()
names=['GPTQ','uniform','geometry','mixed','shared','iter','sparse']
loss=(den-hit).reshape(7,B,T);acc=(pred==y).reshape(7,B,T)
np.savez('scores.npz',ids=ids,loss=loss,acc=acc)
r={}
for i,k in enumerate(names):
 r[k]=dict(ppl=float(np.exp(loss[i,2:].mean())),cal=float(np.exp(loss[i,:2].mean())),acc=float(acc[i,2:].mean()),window=loss[i,2:].mean(1).tolist())
 print(k,r[k],flush=True)
json.dump(r,open('results.json','w'),indent=2)
