"""Exploratory training-only optimization of start measurements.
Conformal calibration split is untouched during candidate selection."""
from benchmark import *
def predictor(z,ix,alpha):
    T=z[:,ix]
    H=np.linalg.solve(T.T@T+alpha*np.eye(len(ix)),T.T)
    hat=T@H@z
    leverage=np.sum(T*H.T,axis=1)
    loo=z-(z-hat)/np.maximum(1-leverage,1e-8)[:,None]
    return H@z,loo
def candidates(z):
    p=z.shape[1];m=min(20,p-1)
    q=qr(z,pivoting=True,mode='economic')[2][:m]
    C=z.T@z/max(len(z)-1,1)+1e-5*np.eye(p)
    best=[]
    for _ in range(m):
        diag=np.maximum(np.diag(C),1e-12)
        sc=np.einsum('ij,ij->j',C,C)/diag;sc[best]=-np.inf
        j=int(np.argmax(sc));best.append(j)
        C-=np.outer(C[:,j],C[:,j])/diag[j]
    for k in range(2,m+1):
        for kind,ix in [('uniform',np.linspace(0,p-1,k,dtype=int)),('QR',q[:k]),('variance',np.array(best[:k]))]:
            for alpha in [.0001,.01,.1]:
                B,loo=predictor(z,ix,alpha)
                for quant in [.5,.9,1.0]:
                    e=np.maximum(np.quantile(abs(z-loo),quant,axis=0),1e-6)
                    obs=np.zeros(p,dtype=bool);obs[ix]=True
                    scores=np.max(np.where(obs,0,abs(z-loo)/e),axis=1)
                    margin=qlevel(scores,.05)*e
                    th=np.quantile(z,.90,axis=0)
                    cost=np.mean(np.sum((abs(loo-th)<=margin)|obs,axis=1))
                    yield cost,kind,ix,alpha,quant,B,e
def optimize(name,X):
    rows=[]
    for f,(train,test) in enumerate(KFold(5,shuffle=True,random_state=2026).split(X)):
        rng=np.random.default_rng(202600+f);train=rng.permutation(train)
        ncal=max(24,len(train)//3);cal=train[:ncal];fit=train[ncal:]
        mean=X[fit].mean(0);sd=X[fit].std(0);sd[sd<1e-12]=1
        z=(X[fit]-mean)/sd;ca=(X[cal]-mean)/sd;te=(X[test]-mean)/sd
        th=np.quantile(z,.90,axis=0)
        cost,kind,ix,alpha,quant,B,e=min(candidates(z),key=lambda q:q[0])
        score=np.max(np.where(np.isin(np.arange(X.shape[1]),ix),0,abs(ca-ca[:,ix]@B)/e),axis=1)
        q=qlevel(score,.05)
        for i,x in zip(test,te):
            mu=x[ix]@B;ask=abs(mu-th)<=q*e;ask[ix]=True
            pred=np.where(ask,x,mu)>=th;target=x>=th
            rows.append([name,f,i,'optimized_initial',ask.sum(),sum(target&~pred),sum(~target&pred),q,kind,len(ix),alpha,quant,cost])
        print(name,f,kind,len(ix),cost,flush=True)
    return rows
if __name__=='__main__':
    d=loadmat(BASE/'corn.mat',simplify_cells=True);rows=[]
    for machine in ['m5','mp5','mp6']:rows+=optimize('corn_'+machine,d[machine+'spec']['data'])
    rows+=optimize('wine',load_wine().data)
    X=load_digits().data;rows+=optimize('digits',X[np.random.default_rng(2026).choice(len(X),240,replace=False)])
    r=pd.DataFrame(rows,columns=['dataset','fold','sample','method','reads','FN','FP','q','initial_method','k','alpha','residual_quantile','train_est_cost'])
    r.to_csv(BASE/'optimized.csv',index=False)
    r['failed']=(r.FN+r.FP)>0
    s=r.groupby(['dataset','method']).agg(samples=('sample','size'),mean_reads=('reads','mean'),median_reads=('reads','median'),worst_reads=('reads','max'),FN=('FN','sum'),FP=('FP','sum'),failed_samples=('failed','sum')).reset_index()
    s.to_csv(BASE/'optimized_summary.csv',index=False)
    print(s.to_string(index=False))
