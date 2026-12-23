"""Diagnóstico de cotas en 63 estados. No se usa para decidir en producción."""
from init import *
D=W.astype('d')
d=u.astype('d');d/=np.linalg.norm(d)
m=D.mean(0)
a=(D-m)@d
R=D-m-a[:,None]*d
states=[]
for f in ['fresh','audit']:
    for seq in np.load(iv/(f+'.npy')):
        for i,j in enumerate(seq[64:80]):x=red.step(j,i)
        states.append(x)
X=np.stack(states).astype('d')
v=X-(X@d)[:,None]*d
truth=D@X.T
floor=np.partition(truth,-3,axis=0)[-3]
initial=m@X.T+np.outer(a,X@d)
U=np.linalg.eigh(R.T@R)[1][:,::-1]
A=R@U;B=v@U
results={}
for k in (0,32,64,128,192,256,320,384):
    prefix=initial+A[:,:k]@B[:,:k].T
    for b in (1,8,32):
        def norms(z):return np.linalg.norm(z[:,k:].reshape(len(z),b,-1),axis=2)
        upper=prefix+norms(A)@norms(B).T+1e-6
        assert np.all(upper>=truth)
        mask=upper<floor
        results[f'{k}-{b}']=int(mask.sum())
r=dict(total=int(truth.size),eliminated=results)
print(r);(base/'geometria.json').write_text(json.dumps(r,indent=2))
# Emulación. La función recibe una cota por fila y solo accede al control por read.
def online(upper,read):
    best=[];opened=0
    for i in range(0,len(upper),256):
        threshold=best[2][0] if best else -np.inf
        idx=i+np.flatnonzero(upper[i:i+256]>=threshold)
        best=sorted(best+[(s,-j) for j,s in zip(idx,read(idx))],reverse=True)[:3]
        opened+=len(idx)
    return [-j for s,j in best],opened
control=np.argsort(-truth,axis=0,kind='stable')[:3]
r['online']={}
for k in (0,128,256,320,384):
    for b in (1,32):
        upper=initial+A[:,:k]@B[:,:k].T+norms(A)@norms(B).T+1e-6
        opened=0
        for j in range(len(X)):
            ids,c=online(upper[:,j],lambda idx:truth[idx,j])
            assert np.array_equal(ids,control[:,j])
            opened+=c
        r['online'][f'{k}-{b}']=opened
print(r['online']);(base/'geometria.json').write_text(json.dumps(r,indent=2))
