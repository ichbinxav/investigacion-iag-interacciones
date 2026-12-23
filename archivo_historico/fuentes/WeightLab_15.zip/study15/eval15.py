from fit import *
from itertools import permutations
wait(prefix+'l27.npz');wait(prefix+'scales.json')
def fresh(i):return np.load(prefix+f'l{i}.npz')['x'][:,24:]
n=144
Y=ids[1:,1:].ravel()
assert len(Y)==n
a,b=fresh(27)
w=read('model.norm.weight').astype('f')
z=np.load('study13/multi.npz')
X=np.hstack([unit(fresh(i)[1]) for i in z['layers']])
delta=((X/np.sqrt(X.shape[1]))@z['A'].astype('f').T)@z['Z'].astype('f')
features15=[features(np.vstack([old(i)[1,:M],fresh(i)[1]])) for i in range(28)]
par=np.load(prefix+'fit.npz');scales=json.load(open(prefix+'scales.json'))
V=np.load(prefix+'V.npy').astype('f')
outputs={'GPTQ':unit(a)*w,'base':unit(b)*w,'WL14':unit(unit(b)+delta)*w}
for k,s in scales.items():
 K=kernel(features15,par[k+'W'])
 C=par[k]
 outputs[k]=np.ascontiguousarray(coeff(K,C)[M:].astype('f')@V*s)
outputs['constant']=np.tile(par['fisher'].mean(0)@V*scales['fisher'],(n,1))
outputs['constant_kl']=np.tile(par['kl'].mean(0)@V*scales['kl'],(n,1))
F=np.stack(list(outputs.values()));L=len(F);names=list(outputs)
den=np.full((L,n),-np.inf);hit=np.full_like(den,np.nan);mx=den.copy();pred=den.copy()
cross=np.zeros((L,6,6));teacher=den[0].copy();expected=np.zeros_like(den)
for j in range(19):
 h=np.memmap('H'+str(j),'<f2','r').reshape(-1,D)
 for i in range(0,len(h),2048):
  start=j*8192+i;H=h[i:i+2048].astype('f')
  Z=np.concatenate([F[0]@H.T,F[1:].reshape(-1,D)@quant(H).T]).reshape(L,n,-1)
  den=np.logaddexp(den,logsumexp(Z,axis=2))
  p=np.exp(Z[0]-den[0][:,None]).astype('f')
  expected=expected*np.exp(teacher-den[0])[None]+np.einsum('ijk,jk->ij',Z,p)
  teacher=den[0].copy()
  sel=np.where((Y>=start)&(Y<start+len(H)))[0];hit[:,sel]=Z[:,sel,Y[sel]-start]
  for pos in sel:cross[:,:,pos//T]+=Z[:,pos%T::T,Y[pos]-start]/T
  pred=np.where(Z.max(2)>mx,Z.argmax(2)+start,pred);mx=np.maximum(mx,Z.max(2))
 print(j,flush=True)
loss=den-hit;kl=den-expected-(den[0]-expected[0])
assert np.isfinite(loss).all() and kl.min()>-1e-4
np.savez(prefix+'scores15.npz',names=names,ids=ids,loss=loss,kl=kl,pred=pred,cross=cross)
out={}
for i,k in enumerate(names):
 vals=np.array([cross[i,list(p),range(6)].mean() for p in permutations(range(6))])
 out[k]=dict(ppl=float(np.exp(loss[i].mean())),kl=float(kl[i].mean()),correct=int(sum(pred[i]==Y)),match=int(sum(pred[i]==pred[0])),gain=float(vals[0]-vals[1:].mean()),wins14=int(sum((loss[i]-loss[2]).reshape(-1,T).mean(1)<0)))
 print(k,out[k])
json.dump(out,open(prefix+'results.json','w'),indent=2)
