from lab import *
from scipy.special import logsumexp
from itertools import permutations
def unit(a):return a/np.sqrt((a*a).mean(-1,keepdims=True)+1e-6)
ref,base=unit(np.load('layer27.npz')['x'][[0,6]])
z=np.load('study13/multi.npz');X=np.hstack([unit(np.load(f'layer{i}.npz')['x'][6]) for i in z['layers']])
delta=((X/np.sqrt(X.shape[1]))@z['A'].astype('f').T)@z['Z'].astype('f')
w=read('model.norm.weight').astype('f')
A=np.stack([base,unit(base+delta),ref])[:,M:]*w
ix=np.load('study13/keep.npy')
y=ids[2:,1:]
tgt=np.unique(y);h=np.empty((len(tgt),D),'f')
for j in range(19):
 sel=tgt//8192==j
 if sel.any():h[sel]=np.memmap('H'+str(j),'<f2','r').reshape(-1,D)[tgt[sel]%8192]
head=quant(h);protected=head.copy();protected[:,ix]=h[:,ix]
res={}
for k,x,m in [('GPTQ',A[2],h),('base',A[0],head),('multi',A[1],head),('protected_multi',A[1],protected),('teacher',A[2],head)]:
 scores=(x@ m.T).reshape(4,T,-1)
 vals=[]
 for p in permutations(range(4)):
  vals.append(float(np.take_along_axis(scores[list(p)],np.searchsorted(tgt,y)[:,:,None],axis=-1).mean()))
 # each assignment uses every context once, so the log normalizers cancel exactly
 res[k]=dict(gain_nats=vals[0]-np.mean(vals[1:]),rank=1+sum(v>vals[0] for v in vals[1:]),scores=vals)
 print(k,res[k]['gain_nats'],res[k]['rank'])
json.dump(res,open('study13/context.json','w'))
