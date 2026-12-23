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
rank=np.argsort(-score)
mu=ref[:M].mean(0)
mixed=signals['multi']
xx=np.stack([ref,unit(mu+.25*(mixed-mixed[:M].mean(0))),unit(mu+.5*(mixed-mixed[:M].mean(0))),np.tile(mu,(N,1))])[:,M:]*w
keys=['res3_teacher','res3_multi','res3_base','res3_constant','res3_blend','res3_last']
ix=rank[:768]
last=np.load('study13/last.npz')
lastpred=unit(base+((base/np.sqrt(D))@last['A'].astype('f').T)@last['Z'].astype('f'))
xx=np.stack([ref,mixed,base,np.tile(mu,(N,1)),unit(mu+.5*(mixed-mixed[:M].mean(0))),lastpred])[:,M:]*w
y=ids[2:,1:].ravel();n=len(y)
den=np.full((len(keys),n),-np.inf);hit=np.full_like(den,np.nan);mx=den.copy();pred=den.copy()
for j in range(19):
 t=np.memmap('H'+str(j),'<f2','r').reshape(-1,D)
 for i in range(0,len(t),2048):
  start=j*8192+i;h=t[i:i+2048].astype('f');head=quant(h)
  head[:,ix]+=quant(np.ascontiguousarray(h[:,ix]-head[:,ix]),3)
  a=(xx.reshape(-1,D)@head.T).reshape(len(keys),n,-1)
  den=np.logaddexp(den,logsumexp(a,axis=2))
  sel=np.where((y>=start)&(y<start+len(h)))[0];hit[:,sel]=a[:,sel,y[sel]-start]
  v=a.max(2);pred=np.where(v>mx,a.argmax(2)+start,pred);mx=np.maximum(mx,v)
 print(j,flush=True)
loss=den-hit;assert np.isfinite(loss).all()
out={}
for i,k in enumerate(keys):
 out[k]=dict(ppl=float(np.exp(loss[i].mean())),correct=int(sum(pred[i]==y)),windows=loss[i].reshape(-1,T).mean(1).tolist())
 print(k,out[k]['ppl'],out[k]['correct'])
np.savez('study13/residual.npz',loss=loss,names=keys,pred=pred,y=y)
json.dump(out,open('study13/residual.json','w'),indent=2)
