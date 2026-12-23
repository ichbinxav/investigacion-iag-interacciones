"""Reproducible, exploratory retrospective measurement benchmark.
All readings simulated by revealing coordinates of recorded spectra.
No test spectrum used in training/calibration. No physical instrument.
"""
import os
for v in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:
    os.environ[v]='1'
import numpy as np
import pandas as pd
from scipy.io import loadmat
from scipy.linalg import qr
from sklearn.model_selection import KFold
from sklearn.datasets import load_wine, load_digits
from pathlib import Path
import math
BASE=Path(__file__).parent
def init_predict(z,ix):
    T=z[:,ix]
    H=np.linalg.solve(T.T@T+.01*np.eye(len(ix)),T.T)
    hat=T@H@z
    e=np.max(abs((z-hat)/(1-np.diag(T@H))[:,None]),axis=0)
    return H@z,e
def gaussian_path(x,C,th,initial,policy,steps):
    # conditional Gaussian with numerical ridge, exact revealed values
    p=len(x)
    obs=np.zeros(p,dtype=bool);mu=np.zeros(p);V=C.copy()
    initial=list(initial)
    def observe(j):
        nonlocal V,mu
        c=V[:,j].copy()
        d=max(V[j,j],1e-14)
        mu=mu+c*(x[j]-mu[j])/d
        V=V-np.outer(c,c)/d
        obs[j]=True
        mu[obs]=x[obs];V[obs,:]=0;V[:,obs]=0
    for j in initial:observe(j)
    states=[]
    for t in range(steps+1):
        sd=np.sqrt(np.maximum(np.diag(V),1e-14))
        score=np.max(np.where(obs,0,abs(x-mu)/sd))
        states.append((mu.copy(),sd.copy(),obs.copy(),score))
        if t==steps:break
        risk=np.abs(mu-th)/sd
        if policy=='max_variance':
            choice=sd.copy()
        elif policy=='integrated_variance':
            choice=np.einsum('ij,ij->j',V,V)/(sd*sd)
        elif policy=='closest_threshold':
            choice=-risk
        elif policy=='targeted_variance':
            w=np.exp(-np.minimum(risk,12)**2/2)/(sd*sd)
            w[obs]=0
            choice=np.einsum('i,ij,ij->j',w,V,V)/(sd*sd)
        else:raise ValueError(policy)
        choice[obs]=-np.inf
        observe(int(np.argmax(choice)))
    return states
def qlevel(err,alpha):
    k=math.ceil((len(err)+1)*(1-alpha))
    return np.inf if k>len(err) else np.sort(err)[k-1]
def evaluate_states(states,q,x,th,limit=2):
    # Prospective stopping: if at most two ambiguous coordinates, verify them
    # directly, or otherwise take the prespecified path to its final state.
    for mu,sd,obs,_ in states:
        ambiguous=(np.abs(mu-th)<=q*sd)&~obs
        if ambiguous.sum()<=limit or states[-1][2].sum()==obs.sum():break
    ask=obs|ambiguous
    pred=np.where(ask,x,mu)>=th
    truth=x>=th
    return ask.sum(),int(np.sum(truth&~pred)),int(np.sum(~truth&pred))
def run(name,X,folds=5):
    rows=[]
    n,p=X.shape
    k=min(8,max(2,p//5))
    maxextra=min(12,p-k-1)
    for f,(train,test) in enumerate(KFold(folds,shuffle=True,random_state=2026).split(X)):
        rng=np.random.default_rng(202600+f)
        train=rng.permutation(train)
        # 24 calibration examples minimum; holds within each dataset/instrument.
        ncal=max(24,len(train)//3)
        cal=train[:ncal];fit=train[ncal:]
        mean=X[fit].mean(0);sd=X[fit].std(0);sd[sd<1e-12]=1
        z=(X[fit]-mean)/sd;ca=(X[cal]-mean)/sd;te=(X[test]-mean)/sd
        th=np.quantile(z,.90,axis=0)
        fixed=np.linspace(0,p-1,k,dtype=int)
        qridx=qr(z.T.T, pivoting=True,mode='economic')[2][:k]
        cov=z.T@z/max(len(fit)-1,1)+1e-4*np.eye(p)
        for label,ix in [('XXI_empirico',fixed),('QR_empirico',qridx)]:
            B,e=init_predict(z,ix)
            for i,x in zip(test,te):
                mu=x[ix]@B;ask=abs(mu-th)<=e;ask[ix]=True
                pred=np.where(ask,x,mu)>=th;target=x>=th
                rows.append([name,f,i,label,ask.sum(),sum(target&~pred),sum(~target&pred),np.nan])
        for label,ix in [('UMBRAL_fijo_uniforme',fixed),('UMBRAL_fijo_QR',qridx)]:
            B,e=init_predict(z,ix);e=np.maximum(e,1e-6)
            obs=np.zeros(p,dtype=bool);obs[ix]=True
            cscore=np.max(np.where(obs,0,np.abs(ca-ca[:,ix]@B)/e),axis=1)
            q=qlevel(cscore,.05)
            for i,x in zip(test,te):
                mu=x[ix]@B;ask=obs|(abs(mu-th)<=q*e)
                pred=np.where(ask,x,mu)>=th;target=x>=th
                rows.append([name,f,i,label,ask.sum(),sum(target&~pred),sum(~target&pred),q])
        for policy in ['max_variance','integrated_variance','closest_threshold','targeted_variance']:
            calpaths=[gaussian_path(x,cov,th,fixed,policy,maxextra) for x in ca]
            q=qlevel([max(s[3] for s in path) for path in calpaths],.05)
            for i,x in zip(test,te):
                path=gaussian_path(x,cov,th,fixed,policy,maxextra)
                a,fn,fp=evaluate_states(path,q,x,th)
                rows.append([name,f,i,policy,a,fn,fp,q])
        print(name,f,flush=True)
    return rows
if __name__=='__main__':
    d=loadmat(BASE/'corn.mat',simplify_cells=True)
    rows=[]
    for machine in ['m5','mp5','mp6']:
        rows+=run('corn_'+machine,d[machine+'spec']['data'])
    # Real external datasets with independent variables and different structure.
    rows+=run('wine',load_wine().data)
    # Subset of digits selected before fitting, sample split deterministic.
    X=load_digits().data
    rows+=run('digits',X[np.random.default_rng(2026).choice(len(X),240,replace=False)])
    r=pd.DataFrame(rows,columns=['dataset','fold','sample','method','reads','FN','FP','q'])
    r.to_csv(BASE/'results.csv',index=False)
    r['failed']=(r.FN+r.FP)>0
    s=r.groupby(['dataset','method']).agg(samples=('sample','size'),mean_reads=('reads','mean'),median_reads=('reads','median'),worst_reads=('reads','max'),FN=('FN','sum'),FP=('FP','sum'),failed_samples=('failed','sum')).reset_index()
    s.to_csv(BASE/'summary.csv',index=False)
    print(s.to_string(index=False))
