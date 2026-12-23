from rowfit import *
m=Model(70,'v4c');R=original();order=np.argsort(m.mapping)
ids=np.load('new.npy')[:4];x=np.load('v4cnew.npy')[:512]
Y=Model(70,'fp').hidden(ids);y=m.mapping[ids[:,1:].ravel()]
o=Chosen();assert np.array_equal(o.mapping,m.mapping)
print('direct',o.eval(ids)['ppl'],flush=True)
names=['zero','head','joint','reverse','base']
G=np.zeros((len(names),len(Y),5));den=np.full((len(names),len(Y)),-np.inf);truth=np.zeros_like(den)
P,S,Q=factors('head')
for j,((i,w),(i2,updated),(i3,originalW)) in enumerate(zip(((i,restored(u,a,b,sh)) for i,u,a,b,sh in blocks(m)),o.stream(K),m.stream(K))):
 assert i==i2==i3
 ref=Y@R[order[i:i+len(w)]].astype('f').T
 z=x@w.T;err=(z-ref).astype(float);ix=np.where((y>=i)&(y<i+len(w)))[0]
 corr=x@updated.T-z;local=(x@P.astype('f'))@(Q[i:i+len(w)]*S[j].astype('f')).T
 for l,v in enumerate([np.zeros_like(z),local,corr,-corr,x@originalW.T-z]):
  r=z+v;truth[l,ix]=r[ix,y[ix]-i];den[l]=np.logaddexp(den[l],logsumexp(r,1))
  h=v.astype(float)
  G[l]+=np.stack([(err*err).sum(1),(h*h).sum(1),(h*err).sum(1),err.sum(1),h.sum(1)],1)
for n,g,d in zip(names,G,den-truth):
 a,b,c,u,v=g.T;a-=u*u/V;b-=v*v/V;c-=u*v/V
 print(n,'ppl',np.exp(d.mean()),'reduced',np.sum(2*c+b<0),'squared change %',100*(2*c+b).sum()/a.sum(),'cross',2*c.sum()/a.sum(),'cost',b.sum()/a.sum(),flush=True)
