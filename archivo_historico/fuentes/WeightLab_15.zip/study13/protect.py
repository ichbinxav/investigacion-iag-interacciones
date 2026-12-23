from lab import *
from scipy.special import logsumexp
def unit(a):return a/np.sqrt((a*a).mean(-1,keepdims=True)+1e-6)
def half(a):return a.astype('f2').astype('f')
w=read('model.norm.weight').astype('f')
ref,base=unit(np.load('layer27.npz')['x'][[0,6]])
r=ref[:M]-base[:M]
V=half(np.linalg.svd(r,full_matrices=False)[2])
z=np.load('study13/multi.npz');X=np.hstack([unit(np.load(f'layer{i}.npz')['x'][6]) for i in z['layers']])
delta=((X/np.sqrt(X.shape[1]))@z['A'].astype('f').T)@z['Z'].astype('f')
signals={'base':base,'multi':unit(base+delta)}
for k in [1,4,16]:
 v=V[:k];signals['learn'+str(k)]=unit(base+(delta@v.T)@v)
signals['teacher']=ref
names=list(signals);L=len(names);X=np.stack(list(signals.values()))*w
s=np.vstack([np.memmap('H'+str(j),'<f2','r').reshape(-1,D)[::64] for j in range(19)]).astype('f')
err=((s-quant(s))**2).mean(0)
score=err*(X[-1,:M]**2).mean(0)
ix=np.argsort(-score)[:144];random=np.random.default_rng(42).choice(D,144,replace=False)
np.save('study13/keep.npy',ix.astype('u2'))
y=ids[2:,1:].ravel();n=len(y)
keys=['protected_'+k for k in names]+['random_multi'];den=np.full((L+1,n),-np.inf);hit=np.full_like(den,np.nan);mx=den.copy();pred=den.copy()
xx=X[:,M:].reshape(-1,D)
for j in range(19):
 t=np.memmap('H'+str(j),'<f2','r').reshape(-1,D)
 for i in range(0,len(t),2048):
  start=j*8192+i;h=t[i:i+2048].astype('f');head=quant(h)
  Z=(xx@head.T).reshape(L,n,-1)
  rand=Z[1]+X[1,M:][:,random]@(h[:,random]-head[:,random]).T
  Z+=(xx[:,ix]@(h[:,ix]-head[:,ix]).T).reshape(Z.shape)
  a=np.concatenate([Z,rand[None]])
  den=np.logaddexp(den,logsumexp(a,axis=2))
  sel=np.where((y>=start)&(y<start+len(h)))[0];hit[:,sel]=a[:,sel,y[sel]-start]
  v=a.max(2);pred=np.where(v>mx,a.argmax(2)+start,pred);mx=np.maximum(mx,v)
 print(j,flush=True)
loss=den-hit;assert np.isfinite(loss).all()
out={}
for i,k in enumerate(keys):
 out[k]=dict(ppl=float(np.exp(loss[i].mean())),correct=int(sum(pred[i]==y)),windows=loss[i].reshape(-1,T).mean(1).tolist())
 print(k,out[k]['ppl'],out[k]['correct'])
np.savez('study13/protected.npz',loss=loss,names=keys,pred=pred,y=y)
json.dump(out,open('study13/protected.json','w'),indent=2)
