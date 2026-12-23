from model import *
s=Model(1000,'ref');m=Model(1000,'mix');K='embed_out.weight'
def size(m):return sum(r[3] for r in m.idx[K])
meta=json.dumps(s.idx[K]).encode()
print('upper bpw',8*(m.bytes-size(m)+size(s)+len(meta)+100000)/m.total,flush=True)
X=np.load('1000plain.npy')[512:];D=np.load('1000dist.npy')[512:];y=np.vstack([np.load('dev.npy')[:3],np.load('hold.npy')[::4][:8]])[:,1:].ravel()
den=np.full((2,len(X)),-np.inf);truth=np.zeros_like(den)
for i,w in s.stream(K):
 for l,H in enumerate([X,D]):
  z=H@w.T;ix=np.where((y>=i)&(y<i+len(w)))[0]
  truth[l,ix]=z[ix,y[ix]-i];den[l]=np.logaddexp(den[l],logsumexp(z,1))
a=(den-truth).reshape(2,-1,128).mean(2);print(np.exp(a[:,:3].mean(1)),np.exp(a[:,3:].mean(1)),flush=True);np.save('hybrid',a)
