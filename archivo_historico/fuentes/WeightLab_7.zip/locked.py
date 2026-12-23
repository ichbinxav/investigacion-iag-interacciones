from inference import *
m=Candidate();W=np.vstack([w for i,w in m.stream(K)])
t=np.fromfile('scale.fix','<f4')[0]
for k in ['hold','fresh','blind']:
 X=np.load(k+'States.npy');y=m.mapping[np.load(k+'.npy')[:,1:].ravel()]
 loss=[];acc=[]
 for j in range(0,len(X),256):
  z=X[j:j+256]@W.T;z*=1+m.groups[:,0];z+=m.groups[:,1]
  z-=logsumexp(z,1,keepdims=True)
  z+=(z+9)*m.token[:,0]+m.token[:,1]
  z=np.ascontiguousarray(z,dtype=float);v=y[j:j+256];ii=np.arange(len(v))
  u=z*t;loss.append(np.stack([logsumexp(z,1)-z[ii,v],logsumexp(u,1)-u[ii,v]]));acc.append(z.argmax(1)==v)
 L=np.hstack(loss);A=np.concatenate(acc)
 np.savez('locked_'+k,loss=L,acc=A)
 print(k,np.exp(L.mean(1)),A.mean(),flush=True)
