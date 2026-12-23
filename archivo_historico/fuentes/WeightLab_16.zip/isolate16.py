from bypass import *
from scipy.special import logsumexp
wait('s27.npz')
w=np.load('norm.npy')
x=unit(get(27)[:,-144:])*w
tgt=ids[-6:,1:].ravel()
names=['bf16','bf16_body_head3','q4_body_bf16head','protected_body_bf16head','protected_body_head3']
den=np.full((5,144),-np.inf);hit=np.full_like(den,np.nan)
for j in range(19):
 wait('H'+str(j))
 a=np.memmap('H'+str(j),'<u2','r').reshape(-1,D)
 for i in range(0,len(a),2048):
  start=j*8192+i;h=bf(a[i:i+2048]);q=quant(h,3)
  z=np.stack([x[0]@h.T,x[0]@q.T,x[1]@h.T,x[3]@h.T,x[3]@q.T])
  den=np.logaddexp(den,logsumexp(z,axis=2))
  sel=np.where((tgt>=start)&(tgt<start+len(h)))[0];hit[:,sel]=z[:,sel,tgt[sel]-start]
 print(j,flush=True)
l=den-hit;assert np.isfinite(l).all()
r=dict(zip(names,np.exp(l.mean(1)).tolist()))
print(r);json.dump(r,open('isolated16.json','w'))
