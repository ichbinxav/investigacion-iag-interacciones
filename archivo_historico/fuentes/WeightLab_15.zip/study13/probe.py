from lab import *
from scipy.special import logsumexp
from scipy.linalg import svd
def unit(a):return a/np.sqrt((a*a).mean(-1,keepdims=True)+1e-6)
def half(a):return a.astype('f2').astype('f')
data=[np.load(f'layer{i}.npz')['x'][[0,6]] for i in range(28)]
w=read('model.norm.weight').astype('f')
ref,base=unit(data[-1]);r=ref-base
U,S,V=svd(r[:M],full_matrices=False)
signals={'base':base,'mean':np.tile(ref[:M].mean(0),(N,1))}
o={}
for k in (1,4,16,48):
 v=half(V[:k]);signals['oracle'+str(k)]=base+(r@v.T)@v
 signals['drop'+str(k)]=unit(base-(base@v.T)@v)
 o[str(k)]=[float(np.sum((g@v.T)**2)/np.sum(g*g)) for g in [r[:M],r[M:]]]
print('energy',o,flush=True)
signals['center']=unit(base+half(r[:M].mean(0)))
def fit(layers,name,shuffle=False):
 X=np.hstack([unit(data[i][1]) for i in layers])
 K=X[:M]@X[:M].T/X.shape[1];mid=np.linalg.inv(K+.1*np.eye(M))
 A=half(X[:M]/np.sqrt(X.shape[1]))
 Y=r[:M].copy()
 if shuffle:np.random.default_rng(42).shuffle(Y)
 Z=half(mid@Y)
 signals[name]=unit(base+((X/np.sqrt(X.shape[1]))@A.T)@Z)
 if not shuffle:np.savez('study13/'+name+'.npz',A=A.astype('f2'),Z=Z.astype('f2'),layers=layers)
fit([27],'last');fit([0,1,3,7,13,20,27],'multi');fit([0,1,3,7,13,20,27],'shuffle',True)
signals['teacher']=ref
names=list(signals);L=len(names);X=np.stack(list(signals.values()))[:,M:]*w
y=ids[2:,1:].ravel();n=len(y)
den=np.full((L,n),-np.inf);hit=np.full_like(den,np.nan);mx=den.copy();pred=den.copy()
for j in range(19):
 t=np.memmap('H'+str(j),'<f2','r').reshape(-1,D)
 for i in range(0,len(t),2048):
  start=j*8192+i;head=quant(t[i:i+2048].astype('f'))
  z=(X.reshape(-1,D)@head.T).reshape(L,n,-1)
  den=np.logaddexp(den,logsumexp(z,axis=2))
  sel=np.where((y>=start)&(y<start+len(head)))[0];hit[:,sel]=z[:,sel,y[sel]-start]
  v=z.max(2);pred=np.where(v>mx,z.argmax(2)+start,pred);mx=np.maximum(mx,v)
 print(j,flush=True)
loss=den-hit;assert np.isfinite(loss).all()
out={}
for i,k in enumerate(names):
 out[k]=dict(ppl=float(np.exp(loss[i].mean())),correct=int(sum(pred[i]==y)),windows=loss[i].reshape(-1,T).mean(1).tolist())
 print(k,out[k]['ppl'],out[k]['correct'])
np.savez('study13/test.npz',loss=loss,names=names,pred=pred,y=y)
json.dump(dict(energy=o,results=out),open('study13/report.json','w'),indent=2)
