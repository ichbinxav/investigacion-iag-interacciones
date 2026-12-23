"""Simulated noisy measurements of recorded corn spectra, clean labels as truth.
Calibration remains clean. Full measurement reference gets identical noise.
"""
from adaptive import *
def stress(name,X):
    rows=[]
    for f,(train,test) in enumerate(KFold(5,shuffle=True,random_state=2026).split(X)):
        rng=np.random.default_rng(202600+f);train=rng.permutation(train)
        ncal=24;cal=train[:ncal];fit=train[ncal:]
        mean=X[fit].mean(0);sd=X[fit].std(0);sd[sd<1e-12]=1
        z=(X[fit]-mean)/sd;ca=(X[cal]-mean)/sd;te=(X[test]-mean)/sd;th=np.quantile(z,.90,axis=0)
        U=z/np.sqrt(len(fit)-1)
        ix=np.linspace(0,X.shape[1]-1,4,dtype=int);extra=16
        q=qlevel([max(s[3] for s in path(x,U,th,ix,extra)) for x in ca],.05)
        for i,x in zip(test,te):
            rng2=np.random.default_rng(88000+int(i))
            eps=rng2.standard_normal(len(x))
            for noise in [0,.001,.005,.02]:
                noisy=x+noise*eps
                a,fn,fp=decide(path(noisy,U,th,ix,extra),q,noisy,th,x)
                full=noisy>=th;truth=x>=th
                rows.append([name,f,i,noise,a,fn,fp,sum(truth&~full),sum(~truth&full)])
    return rows
if __name__=='__main__':
    d=loadmat(BASE/'corn.mat',simplify_cells=True);rows=[]
    for machine in ['m5','mp5','mp6']:rows+=stress('corn_'+machine,d[machine+'spec']['data'])
    r=pd.DataFrame(rows,columns=['dataset','fold','sample','noise_std','reads','FN','FP','full_FN','full_FP'])
    r.to_csv(BASE/'stress.csv',index=False)
    print(r.groupby('noise_std').agg(mean_reads=('reads','mean'),FN=('FN','sum'),FP=('FP','sum'),full_FN=('full_FN','sum'),full_FP=('full_FP','sum')).to_string())
