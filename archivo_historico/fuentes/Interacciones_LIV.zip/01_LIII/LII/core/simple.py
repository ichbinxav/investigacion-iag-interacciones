"""Exploratory cheap reference. No bound without an extra spectral decay hypothesis."""
from recycle import *
out=[]
for idx,ds in enumerate(['SVHN','CIFAR','Fashion']):
 X=load(ds);n0=1000 if ds=='CIFAR' else 0
 rng=np.random.default_rng(9500+idx)
 for k in range(n0,len(X),500):
    x=dctn(X[k:k+500]/255.,axes=(1,2),norm='ortho').reshape(-1,N)[:,freq]
    h=len(x);noise=rng.uniform(-eps,eps,x.shape)
    for factor in [1,2,4]:
        cost=np.zeros(h,int);upper=np.zeros(h);err=np.zeros(h)
        for t in cuts:
            q=np.linalg.norm(x[:,t-R:t]+noise[:,t-R:t],axis=1)/np.sqrt(R)
            u=np.sqrt((t*eps**2+(N-t)*(factor*(q+eps))**2)/N)
            sel=(u<=.05)&(cost==0)
            cost[sel]=t;upper[sel]=u[sel]
            err[sel]=np.sqrt(((x[sel,t:]**2).sum(1)+(noise[sel,:t]**2).sum(1))/N)
        assert cost.min()>0
        out.append(pd.DataFrame(dict(dataset=ds,i=np.arange(k,k+h),factor=factor,cost=cost,upper=upper,error=err,bad=err>.05,breach=err>upper)))
a=pd.concat(out);a.to_csv('simple.csv.gz',index=False)
print(a.groupby(['dataset','factor']).agg(cost=('cost','mean'),wrong=('bad','sum'),fail=('breach','sum')))
print(a.groupby('factor').agg(cost=('cost','mean'),wrong=('bad','sum'),fail=('breach','sum')))
