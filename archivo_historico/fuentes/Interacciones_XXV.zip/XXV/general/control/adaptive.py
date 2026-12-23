"""Experimental ambiguity-focused acquisition with a prospective cost stop.
95% split-conformal envelope over the full planned path (exchangeable samples).
"""
from benchmark import *
from scipy.special import ndtr
def path(x,U,th,initial,maxextra):
    n,p=U.shape
    M=np.eye(n);a=np.zeros(n);seen=np.zeros(p,dtype=bool);delta=1e-4
    def observe(j):
        nonlocal M,a
        u=U[:,j];v=M@u;den=u@v+delta
        a=a+v*(x[j]-u@a)/den
        M=M-np.outer(v,v)/den
        seen[j]=True
    for j in initial:observe(j)
    states=[]
    for t in range(maxextra+1):
        mu=U.T@a;mu[seen]=x[seen]
        MU=M@U
        sd=np.sqrt(np.maximum(np.einsum('ij,ij->j',U,MU)+delta,1e-14))
        sd[seen]=0
        score=np.max(np.where(seen,0,abs(x-mu)/np.maximum(sd,1e-14)))
        if t==maxextra:
            states.append((mu,sd,seen.copy(),score,None));break
        ratio=abs(mu-th)/np.maximum(sd,1e-14)
        # decision-focused weighted posterior variance reduction
        w=np.exp(-np.minimum(ratio/2,12)**2/2)/np.maximum(sd**2,1e-14);w[seen]=0
        gram=(U*w)@U.T
        v=np.einsum('ij,ij->j',MU,gram@MU)/np.maximum(sd**2,1e-14)
        # include diagonal regularization and direct value of the measured channel
        v+=(2*delta*np.einsum('ij,ij->j',U,MU)+delta*delta)*w/np.maximum(sd**2,1e-14)
        v[seen]=-np.inf
        j=int(np.argmax(v))
        shift=(U.T@MU[:,j])/sd[j];shift[j]=sd[j];shift[seen]=0
        states.append((mu,sd,seen.copy(),score,(j,shift)))
        observe(j)
    return states
def decide(states,q,x,th,truth_x=None):
    for mu,sd,seen,score,nextpoint in states:
        mask=(abs(mu-th)<=q*sd)&~seen
        if nextpoint is None or mask.sum()<=1:break
        j,shift=nextpoint
        post=np.sqrt(np.maximum(sd**2-shift**2,0));s=np.maximum(abs(shift),1e-12)
        prob=ndtr((th+q*post-mu)/s)-ndtr((th-q*post-mu)/s)
        prob[(seen)|(np.arange(len(x))==j)]=0
        # If expected decrease does not pay for one more reading, directly measure
        # all remaining uncertain channels and stop.
        gain=mask.sum()-prob.sum()
        if gain<=1:break
    ask=seen|mask
    pred=np.where(ask,x,mu)>=th;target=(x if truth_x is None else truth_x)>=th
    return ask.sum(),sum(target&~pred),sum(~target&pred)
def run_new(name,X):
    rows=[]
    for f,(train,test) in enumerate(KFold(5,shuffle=True,random_state=2026).split(X)):
        rng=np.random.default_rng(202600+f);train=rng.permutation(train)
        ncal=max(24,len(train)//3);cal=train[:ncal];fit=train[ncal:]
        mean=X[fit].mean(0);sd=X[fit].std(0);sd[sd<1e-12]=1
        z=(X[fit]-mean)/sd;ca=(X[cal]-mean)/sd;te=(X[test]-mean)/sd;th=np.quantile(z,.90,axis=0)
        U=z/np.sqrt(max(1,len(fit)-1))
        for k in sorted(set([min(4,max(2,X.shape[1]//5)),min(8,max(2,X.shape[1]//5))])):
            ix=np.linspace(0,X.shape[1]-1,k,dtype=int);extra=min(16,X.shape[1]-k-1)
            q=qlevel([max(s[3] for s in path(x,U,th,ix,extra)) for x in ca],.05)
            for i,x in zip(test,te):
                a,fn,fp=decide(path(x,U,th,ix,extra),q,x,th)
                rows.append([name,f,i,'adaptive_cost_'+str(k),a,fn,fp,q])
        print(name,f,flush=True)
    return rows
if __name__=='__main__':
    d=loadmat(BASE/'corn.mat',simplify_cells=True);rows=[]
    for machine in ['m5','mp5','mp6']:rows+=run_new('corn_'+machine,d[machine+'spec']['data'])
    rows+=run_new('wine',load_wine().data)
    X=load_digits().data;rows+=run_new('digits',X[np.random.default_rng(2026).choice(len(X),240,replace=False)])
    r=pd.DataFrame(rows,columns=['dataset','fold','sample','method','reads','FN','FP','q'])
    r.to_csv(BASE/'adaptive.csv',index=False)
    r['failed']=(r.FN+r.FP)>0
    s=r.groupby(['dataset','method']).agg(samples=('sample','size'),mean_reads=('reads','mean'),median_reads=('reads','median'),worst_reads=('reads','max'),FN=('FN','sum'),FP=('FP','sum'),failed_samples=('failed','sum')).reset_index()
    s.to_csv(BASE/'adaptive_summary.csv',index=False)
    print(s.to_string(index=False))
