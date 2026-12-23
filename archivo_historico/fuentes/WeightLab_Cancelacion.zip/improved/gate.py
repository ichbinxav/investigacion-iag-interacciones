from apply6 import *
m=Chosen();b=Model(70,'c124');ids=np.load('dev.npy')
X=m.hidden(ids);y=m.mapping[ids[:,1:].ravel()]
grid=np.array([-1,-.5,-.25,0,.25,.5,1])
den=np.full((len(grid),len(y)),-np.inf);truth=np.zeros_like(den)
for (i,w),(j,a) in zip(m.stream(K),b.stream(K)):
 assert i==j
 r=X@a.T;z=X@(w-a).T;ix=np.where((y>=i)&(y<i+len(w)))[0]
 for l,v in enumerate(grid):
  u=r+np.float32(v)*z;truth[l,ix]=u[ix,y[ix]-i];den[l]=np.logaddexp(den[l],logsumexp(u,1))
print('grid',grid,'ppl',np.exp((den-truth).mean(1)),flush=True)
