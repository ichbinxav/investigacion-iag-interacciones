from run14 import *
from scipy.special import logsumexp
from itertools import permutations
wait('study14/l27.npz')
states=np.load('study14/l27.npz')['x'];teacher=states[0];base=states[1]
names=['GPTQ','base','local4','local48','predict4','final4','final48','multi','constant']
branches=list(states)
for k in (4,48):
 z,A,V=restore(base,teacher,k,base);branches.append(z)
 np.savez(f'study14/final{k}.npz',A=A,V=V)
z=np.load('study13/multi.npz')
X=np.hstack([unit(np.load(f'study14/l{l}.npz')['x'][1]) for l in z['layers']])
delta=((X/np.sqrt(X.shape[1]))@z['A'].astype('f').T)@z['Z'].astype('f')
branches.append(unit(base)+delta)
branches.append(np.tile(unit(teacher[:M]).mean(0),(N,1)))
w=read('model.norm.weight').astype('f')
F=np.stack([unit(b)*w for b in branches]);y=ids[:,1:].ravel()
L=len(names);den=np.full((L,N),-np.inf);hit=np.full_like(den,np.nan);mx=den.copy();pred=den.copy()
cross=np.zeros((L,8,8))
for j in range(19):
 t=np.memmap('H'+str(j),'<f2','r').reshape(-1,D)
 for i in range(0,len(t),2048):
  start=j*8192+i;h=t[i:i+2048].astype('f')
  logits=np.concatenate([F[0]@h.T,F[1:].reshape(-1,D)@quant(h).T]).reshape(L,N,-1)
  den=np.logaddexp(den,logsumexp(logits,axis=2))
  sel=np.where((y>=start)&(y<start+len(h)))[0];hit[:,sel]=logits[:,sel,y[sel]-start]
  for pos in sel[sel>=M]:
   cross[:,:,(pos-M)//T]+=logits[:,M+pos%T::T,y[pos]-start]/T
  v=logits.max(2);pred=np.where(v>mx,logits.argmax(2)+start,pred);mx=np.maximum(mx,v)
 print(j,flush=True)
loss=(den-hit).reshape(L,B,T);acc=(pred==y).reshape(L,B,T)
assert np.isfinite(loss).all()
np.savez('study14/results.npz',ids=ids,loss=loss,acc=acc,cross=cross,names=names)
out={}
for i,k in enumerate(names):
 out[k]={}
 for label,start in [('old',2),('new',6)]:
  c=cross[i,start-2:start+2,start-2:start+2]
  vals=[float(c[list(p),range(4)].mean()) for p in permutations(range(4))]
  a=loss[i,start:start+4]
  out[k][label]=dict(ppl=float(np.exp(a.mean())),correct=int(acc[i,start:start+4].sum()),windows=a.mean(1).tolist(),rank=1+sum(v>vals[0]+1e-6 for v in vals),gain=vals[0]-np.mean(vals[1:]))
 print(k,[(round(v['ppl'],3),v['correct'],round(v['gain'],3)) for v in out[k].values()])
json.dump(out,open('study14/results.json','w'),indent=2)
