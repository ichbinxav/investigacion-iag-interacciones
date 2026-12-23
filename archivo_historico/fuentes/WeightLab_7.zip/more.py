from frozen import *
m=Frozen();s=Model(70,'safe')
params=np.fromfile('groups.fix','<f2').astype('f').reshape(-1,2).repeat(128,0)
W=np.vstack([w for i,w in m.stream(K)]);R=np.vstack([w for i,w in s.stream(K)])[np.argsort(m.mapping)]
ids=np.vstack([np.load('cal.npy'),np.load('more.npy')])
stats=np.zeros((4,5,len(W)),float)
for j,b in enumerate(np.array_split(ids,8)):
 X=m.hidden(b);Y=s.hidden(b)
 for i in range(0,len(X),128):
  z=X[i:i+128]@W.T;z*=1+params[:,0];z+=params[:,1]
  z-=logsumexp(z,1,keepdims=True)
  e=Y[i:i+128]@R.T;e-=logsumexp(e,1,keepdims=True);e-=z
  p=np.exp(z);r=np.sqrt(p);z+=9
  for k,t in enumerate([r+.002,r+.0002,p+.00001,p+.0000001]):
   for l,d in enumerate([t,t*z,t*e,t*z*z,t*z*e]):stats[k,l]+=d.sum(0)
 print('part',j,flush=True)
 np.save('stats7',stats)
