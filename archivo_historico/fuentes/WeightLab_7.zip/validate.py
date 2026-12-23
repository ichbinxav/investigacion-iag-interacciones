from frozen import *
m=Frozen()
params=np.fromfile('groups.fix','<f2').astype('f').reshape(-1,2).repeat(128,0)
def load(k):
 z=np.zeros((50304,2),'f')
 if k!='zero':z[:48000]=np.fromfile(k+'.fix','i1').reshape(-1,2)/np.array([384.,64.])
 return z
def evaluate(name,choices):
 ids=np.load(name+'.npy');Y=m.mapping[ids[:,1:].ravel()]
 X=np.vstack([m.hidden(b) for b in np.array_split(ids,6 if len(ids)>10 else 1)])
 np.save(name+'States',X)
 W=np.vstack([w for i,w in m.stream(K)])
 acc=[];loss=[];C=[(load(k),a) for k,a in choices]
 for j in range(0,len(X),256):
  z=(X[j:j+256]@W.T)*(1+params[:,0])+params[:,1]
  v=Y[j:j+256];ii=np.arange(len(v));z-=logsumexp(z,1,keepdims=True)
  d=[];h=[]
  for t,a in C:
   u=z+np.float32(a)*((z+9)*t[:,0]+t[:,1])
   d.append(logsumexp(u,1)-u[ii,v]);h.append(u.argmax(1)==v)
  loss.append(np.array(d));acc.append(np.array(h))
 L=np.concatenate(loss,1);A=np.concatenate(acc,1);np.save(name+'refined',np.stack([L,A]))
 for c,r,h in zip(choices,L,A):print(name,c,np.exp(r.mean()),h.mean(),flush=True)
 return choices[np.argmin(L.mean(1))]
c=evaluate('dev',[('zero',0)]+[(k,a) for k in ['mse','root','kl'] for a in [.25,.5,1.]])
print('picked',c,flush=True)
evaluate('hold',[('zero',0),c])
