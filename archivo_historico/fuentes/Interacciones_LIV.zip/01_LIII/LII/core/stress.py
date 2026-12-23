from recycle import *
from scipy.fft import idctn
# A bright isolated pixel may be lost at tiny RMSE. High frequencies hide from low-only masks.
x=np.zeros((100,1024));x[:,0]=16
for i in range(100):x[i,924+i]=.06*32
a=idctn(x[:,np.argsort(freq)].reshape((-1,32,32)),axes=(1,2),norm='ortho')
assert a.min()>=0 and a.max()<=1
Q=design(np.random.default_rng(952))
c,u,y=run(lambda sel,l,r:x[sel]@Q[:,l:r],len(x),.05)
error=np.sqrt(np.mean((x-y@Q.T)**2,axis=1))
assert (error<=u).all()
assert np.all(x[:,1:224]==0)
print('high frequency. simple 4x bound at 224',np.sqrt((224*eps**2+800*(4*eps)**2)/1024),'actual .06')
print('recycle',np.unique(c,return_counts=True),error.max())
p=np.zeros((1024,1024));p[np.arange(N),np.arange(N)]=1
y=dctn(p.reshape(-1,32,32),axes=(1,2),norm='ortho').reshape(-1,N)[:,freq]
c,u,z=run(lambda sel,l,r:y[sel]@Q[:,l:r],len(y),.05)
pred=idctn((z@Q.T)[:,np.argsort(freq)].reshape(-1,32,32),axes=(1,2),norm='ortho').reshape(-1,N)
e=np.sqrt(np.mean((pred-p)**2,axis=1))
assert (e<=u).all()
print('unit pixel, mean readings',c.mean(),'max rmse',e.max(),'miss at .9',sum(pred.max(1)<.9),'of',len(y))
# Hypothesis broken: fixed x selected after seeing the entire mask bank.
q=Q[:,-1];cost,bound,rec=run(lambda sel,l,r:(q@Q[:,l:r])[None,:],1,.01)
print('counterexample: signal selected after masks',cost,bound,np.linalg.norm(q-rec@Q.T)/32)
