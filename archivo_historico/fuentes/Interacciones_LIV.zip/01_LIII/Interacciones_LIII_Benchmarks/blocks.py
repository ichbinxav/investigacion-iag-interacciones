import sys
sys.path.insert(0,'../Interacciones_LIII_Core')
from recycle import *
from control import alarm
from sklearn.datasets import load_digits
out=[]
ref=pd.read_csv('../LII/core/peak.csv.gz')
for tag in ['digits','CIFAR','Fashion','SVHN']:
 if tag=='digits':
    X=np.kron(load_digits().images/16,np.ones((4,4))).reshape(-1,N)
    Q=design(np.random.default_rng(530))
    x=dctn(X.reshape(-1,32,32),axes=(1,2),norm='ortho').reshape(-1,N)[:,freq]
    no=np.random.default_rng(531).uniform(-eps,eps,x.shape)
    costs,u,y=run(lambda sel,l,r:x[sel]@Q[:,l:r]+no[sel,l:r],len(x),.05)
    errs=np.sqrt(((x-y@Q.T)**2).mean(1));assert (errs<=u).all()
 else:
    X=load(tag).reshape(-1,N)[1000 if tag=='CIFAR' else 0:]
    a=ref[ref.dataset==tag].sort_values('i');costs=a.signed.to_numpy();errs=a.rmse.to_numpy()
    assert np.array_equal(a.positive.to_numpy(),X.max(1)>=(.9 if tag=='digits' else 230))
 for b in [1,16,64,256,1024]:
    hit=X.reshape(len(X),-1,b).max(2)>=(.9 if tag=='digits' else 230)
    calls=np.where(hit.any(1),hit.argmax(1)+1,N//b)
    for i in range(0,len(X),53):
        ans,t=alarm(N,lambda l,r:X[i,l:r].max(),b,.9 if tag=='digits' else 230)
        assert ans==hit[i].any() and t==calls[i]
    out.append(pd.DataFrame(dict(tag=tag,i=np.arange(len(X)),b=b,proj=costs,error=errs,calls=calls,wrong=hit.any(1)!=(X.max(1)>=(.9 if tag=='digits' else 230)))))
a=pd.concat(out);a.to_csv('blocks.csv.gz',index=False)
a['total']=a.calls+a.proj
print(a.groupby(['tag','b']).agg({'total':'mean','calls':'mean','wrong':'sum','error':'max'}))
print(a[a.tag!='digits'].groupby('b')[['proj','calls','total']].sum())
