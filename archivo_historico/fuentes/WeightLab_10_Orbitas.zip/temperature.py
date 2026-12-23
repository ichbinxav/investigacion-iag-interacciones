import os
os.environ['OPENBLAS_NUM_THREADS']='2'
os.environ['OMP_NUM_THREADS']='1'
from scoring import *
from scipy.optimize import brentq
import sys
def fit():
 h=get('state.npz')[2]
 x=normalize(h)
 y=tokens()[:,1:].ravel()
 pp=patch.load(out/'output.npz')
 fpath=out/'tempcal.bin'
 z=np.memmap(fpath,mode='w+',dtype='f',shape=(M,V))
 for j in range(19):
  s=j*8192;d=min(V-s,8192);sl=slice(s,s+d)
  w=e8.recover((out/f'H{j}.e8').read_bytes(),(d,D))
  z[:,sl]=(x[:M]@w.T)+patch.apply(x[:M],pp,sl)
 z.flush()
 hit=z[np.arange(M),y[:M]].astype('d')
 def deriv(beta):
  total=0.
  for i in range(0,M,96):
   w=z[i:i+96].astype('d')
   q=w*beta;q-=q.max(1,keepdims=True)
   np.exp(q,out=q)
   total+=(np.einsum('ij,ij->i',q,w)/q.sum(1)).sum()
  v=(total-hit.sum())/M
  print('slope',beta,v,flush=True)
  return v
 b=0 if deriv(0)>=0 else (2 if deriv(2)<=0 else brentq(deriv,0,2,xtol=1.e-6))
 assert b>0
 np.array([b],'<f4').tofile('beta.f32')
 del z
 fpath.unlink()
def evaluate():
 from analyze import boot
 beta=float(np.fromfile('beta.f32','<f4')[0])
 x=normalize(np.vstack([get('state.npz')[2,M:],get('replay.npz')[1,:P]]))
 y=np.vstack([tokens()[6:,1:],np.load('extra.npy')[:8,1:]]).ravel()
 pp=patch.load(out/'output.npz')
 den=np.full((2,len(y)),-np.inf);hit=np.full(len(y),np.nan)
 pred=np.full(len(y),-1);mx=np.full(len(y),-np.inf)
 for j in range(19):
  s=j*8192;d=min(V-s,8192);sl=slice(s,s+d)
  w=e8.recover((out/f'H{j}.e8').read_bytes(),(d,D))
  z=x@w.T+patch.apply(x,pp,sl)
  sel=np.where((y>=s)&(y<s+d))[0];hit[sel]=z[sel,y[sel]-s]
  top=z.max(1)
  pred=np.where(top>mx,z.argmax(1)+s,pred);mx=np.maximum(top,mx)
  for ib,b in enumerate([1.,beta]):
   v=np.exp((z-top[:,None])*b).sum(1,dtype='d')
   den[ib]=np.logaddexp(den[ib],top.astype('d')*b+np.log(v))
 L=den-np.array([1.,beta])[:,None]*hit
 summaries={'beta':beta}
 for split,t in zip(['main','extra'],np.split(L,2,axis=1)):
  r=np.load('score_'+split+'.npz');tags=r['names'].tolist()
  p=tags.index('patch')
  ref=np.max(np.abs(t[0]-r['loss'][p]))
  assert ref<2e-4
  a=dict(ppl=float(np.exp(t[1].mean())),max_unscaled_loss_diff=float(ref))
  for k in ['patch','matched','nominal','acc']:
   if k in tags:a[k]=boot((t[1]-r['loss'][tags.index(k)]).reshape(8,T).mean(1))
  summaries[split]=a
 print(summaries,flush=True)
 json.dump(summaries,open('beta.json','w'),indent=2)
 np.savez('beta_scores.npz',nll=L,pred=pred,labels=y)
if __name__=='__main__':
 if '--eval' not in sys.argv:fit()
 if '--fit' not in sys.argv:evaluate()
