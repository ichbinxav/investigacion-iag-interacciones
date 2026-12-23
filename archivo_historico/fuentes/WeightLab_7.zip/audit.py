from adaptive import *
def logs(m,x):
 ans=np.hstack([x@w.T for i,w in m.stream(K)])
 return ans-logsumexp(ans,1,keepdims=True)
s=Model(70,'safe');m=Sealed();W=np.vstack([w for i,w in m.stream(K)])
t=np.fromfile('adaptive.fix','<f4');fixed=np.fromfile('scale.fix','<f4')[0]
for k in ['audit','fresh','hold','blind']:
 ids=np.load(k+'.npy');Y=ids[:,1:].ravel();y=m.mapping[Y]
 if k=='audit':
  X=np.vstack([m.hidden(b) for b in np.array_split(ids,5)])
  r=[s.eval(b) for b in np.array_split(ids,5)]
  np.save('safeaudit',np.concatenate([a['loss'] for a in r]));print('ref',np.exp(np.mean(np.load('safeaudit.npy'))),flush=True)
 else:X=np.load(k+'States.npy')
 loss=[];acc=[]
 for i in range(0,len(X),128):
  z=base(m,X[i:i+128],W);u=features(z)@t
  raw=z[np.arange(len(z)),y[i:i+128]];acc.extend(z.argmax(1)==y[i:i+128])
  loss.append(np.stack([logsumexp(z*fixed,1)-fixed*raw,logsumexp(z*u.astype('f')[:,None],1)-u*raw]))
 a=np.hstack(loss).reshape(2,-1,128).mean(2);np.save(k+'_adaptive',a)
 print(k,np.exp(a.mean(1)),np.mean(acc),flush=True)
