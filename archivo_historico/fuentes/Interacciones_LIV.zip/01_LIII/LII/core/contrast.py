"""Exploratory baselines constructed after the transfer run, not controllers tuned on the future."""
from recycle import *
from scipy.stats import beta as law
tolerance=.05
df=pd.read_csv('recycled.csv.gz').query("method=='recycle' and tol==.05")
rows=[]
for idx,ds in enumerate(['SVHN','CIFAR','Fashion']):
 X=load(ds);n0=1000 if ds=='CIFAR' else 0
 rng=np.random.default_rng(5152+idx)
 peak=np.zeros(N+1)
 data=df[df.dataset==ds].sort_values('i')
 for k in range(n0,len(X),500):
    x=dctn(X[k:k+500]/255.,axes=(1,2),norm='ortho').reshape(-1,N)[:,freq]
    h=len(x)
    errors=rng.uniform(-eps,eps,x.shape)
    prefix=np.c_[np.zeros(h),np.cumsum(errors**2,axis=1)]
    tail=np.c_[np.cumsum(x[:,::-1]**2,axis=1)[:,::-1],np.zeros(h)]
    rmse=np.sqrt((prefix+tail)/N)
    first=(rmse<=tolerance).argmax(1)
    peak=np.maximum(peak,rmse.max(0))
    pairs=np.arange(h)
    cost=data.iloc[k-n0:k-n0+h].cost.to_numpy()
    step=np.zeros(h,int)
    nc=np.zeros(h,int)
    ne=np.zeros(h)
    for t,m in enumerate(S,1):
        sel=np.linalg.qr(rng.standard_normal((N-m,R)),mode='reduced')[0]
        z=rng.uniform(-eps,eps,(h,R));true=x[:,m:]@sel
        accept=(certify(true+z,m,N,eps,alpha)<=tolerance)&(step==0)
        step[accept]=t;nc[accept]=m+t*R
        ne[accept]=np.sqrt(np.maximum(0,(prefix[:,m]+tail[:,m]-(true**2).sum(1)+(z**2).sum(1))/N))[accept]
    nc[step==0]=N+len(S)*R;ne[step==0]=rmse[step==0,-1]
    rows.append(pd.DataFrame(dict(dataset=ds,i=np.arange(k,k+h),min_DCT=first,matched_rmse=rmse[pairs,cost],cost=cost,no_reuse=nc,no_reuse_error=ne)))
 print(ds,"least common DCT empirical",np.flatnonzero(peak<=tolerance)[0]);np.savetxt(ds+"_maxima.csv",peak,delimiter=",")
d=pd.concat(rows);d.to_csv('contrast.csv.gz',index=False)
for ds,g in d.groupby('dataset'):
 print(ds,'min fixed DCT on evaluated sample',g.min_DCT.max(),'individual oracle',g.min_DCT.mean(),'cost',g.cost.mean(),'matched above',sum(g.matched_rmse>tolerance),'no reuse',g.no_reuse.mean(),sum(g.no_reuse_error>tolerance))
print('all',len(d),d.cost.sum(),1-d.cost.mean()/N,'stopped',sum(d.cost<N),'noreuse',d.no_reuse.mean(),'vs no reuse',1-d.cost.sum()/d.no_reuse.sum(),'break-even multiplier',N/d.cost.mean(),'matched above',sum(d.matched_rmse>tolerance))
print('MAE upper',df.upper.max(),'worst',df.rmse.max(),'mean',df.rmse.mean(),'cost full if signed pairs',1-2*d.cost.mean()/N)
print(df.groupby(['dataset','cost']).size())
