from bypass import *
from scipy.special import logsumexp
wait('s27.npz')
o=build();names=list(o);L=len(names)
F=np.stack(list(o.values()));y=ids[M//T:,1:].ravel();nn=len(y)
ss=np.array([.25,.5,.75,1,1.25,1.5,2],dtype='f')
den=np.full((L,nn),-np.inf);hit=np.full_like(den,np.nan);mx=den.copy();pred=den.copy()
expected=np.zeros_like(den);old=den[0].copy()
d2=np.full((len(ss),L,nn),-np.inf)
for j in range(19):
 p='H'+str(j);wait(p);t=np.memmap(p,'<u2','r').reshape(-1,D)
 for i in range(0,len(t),2048):
  start=j*8192+i;h=bf(t[i:i+2048])
  Z=np.concatenate([F[0]@h.T,F[1]@quant(h,4).T,F[2:].reshape(-1,D)@quant(h,3).T]).reshape(L,nn,-1)
  assert np.isfinite(Z).all()
  den=np.logaddexp(den,logsumexp(Z,axis=2))
  for r,s in enumerate(ss):d2[r]=np.logaddexp(d2[r],logsumexp(s*Z,axis=2))
  p0=np.exp(Z[0]-den[0][:,None]).astype('f')
  expected=expected*np.exp(old-den[0])[None]+np.einsum('ijk,jk->ij',Z,p0)
  old=den[0].copy()
  sel=np.where((y>=start)&(y<start+len(h)))[0];hit[:,sel]=Z[:,sel,y[sel]-start]
  v=Z.max(2);pred=np.where(v>mx,Z.argmax(2)+start,pred);mx=np.maximum(mx,v)
 print(j,flush=True)
assert np.isfinite(hit).all()
# select inverse temperatures from 48 development tokens by KL
div=d2-ss[:,None,None]*expected-(den[0]-expected[0])
choice=div[:,:,:48].mean(2).argmin(0);choice[:2]=3
loss=d2-ss[:,None,None]*hit
acc=pred==y
np.savez('scores16.npz',ids=ids,names=names,choice=choice,scales=ss,loss=loss,div=div,pred=pred)
out={}
for i,k in enumerate(names):
 q=choice[i];l=loss[q,i];test=l[48:]
 out[k]=dict(scale=float(ss[q]),devKL=float(div[q,i,:48].mean()),KL=float(div[q,i,48:].mean()),ppl=float(np.exp(test.mean())),raw=float(np.exp(loss[3,i,48:].mean())),correct=int(sum(acc[i,48:])),windows=test.reshape(6,T).mean(1).tolist())
 print(k,out[k],flush=True)
json.dump(out,open('results16.json','w'),indent=2)
