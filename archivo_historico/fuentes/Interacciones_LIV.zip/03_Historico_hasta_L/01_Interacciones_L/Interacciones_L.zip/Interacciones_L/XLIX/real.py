import numpy as np,zipfile,csv,time,resource
from sklearn.datasets import load_svmlight_file
from sklearn.linear_model import orthogonal_mp, Lasso
from scipy.linalg import qr
def design(C,k,name):
 n=len(C);taken=[]
 for _ in range(k):
    gain=np.diag(C) if name=='variance' else (C*C).sum(0)/(C.diagonal()+1e-4)
    gain=gain.copy();gain[taken]=-np.inf
    i=gain.argmax();taken.append(i)
    C=C-np.outer(C[i],C[i])/(C[i,i]+1e-4)
 return np.array(taken)
def run(w,tag,a,b):
 m=a.mean(0);s=a.std(0).clip(1e-6);a=(a-m)/s;b=(b-m)/s
 C=a.T@a/len(a);d=len(C);k=d//4
 for method in ['uniform','QR','variance','trace']:
    t=time.perf_counter()
    if method=='uniform':ids=np.arange(0,d,4)
    elif method=='QR':ids=qr(C,pivoting=True)[2][:k]
    else:ids=design(C,k,method)
    W=np.linalg.solve(C[ids][:,ids]+1e-4*np.eye(k),C[ids])
    elapsed=time.perf_counter()-t
    pred=b[:,ids]@W;err=np.sqrt(((pred-b)**2).mean(1))
    w.writerows((tag,i,method,len(a),d,k,e,elapsed) for i,e in enumerate(err))
with open('physical.csv','w') as f:
 w=csv.writer(f);w.writerow(['set','id','method','train','d','k','rmse','design_s'])
 x=np.load('ecg.dat')['ecg'][:421*256].reshape(-1,256).astype(float);run(w,'ECG',x[:250],x[250:])
 with zipfile.ZipFile('gas.zip') as z:
    g=[load_svmlight_file(z.open('Dataset/batch%d.dat'%i),n_features=128,zero_based=False)[0].toarray() for i in range(1,11)]
 run(w,'Gas',np.vstack(g[:6]),np.vstack(g[6:]))
# challenge on 64 identical signed measurements for all decoders with same known sparsity cap
rng=np.random.default_rng(349)
with open('cs.csv','w') as f:
 w=csv.writer(f);w.writerow(['matrix','k','method','id','relative_error','support_exact','sec'])
 for key in ['random64','Had64','hybrid64','regular64']:
    M=np.load('designs.npz')[key]
    A=2*M-1;scale=np.linalg.norm(A,axis=0);A=A/scale
    rng=np.random.default_rng(349)
    for k in [4,8,15]:
        n=100;X=np.zeros((256,n));idx=rng.random(X.shape).argsort(0)[:k]
        X[idx,np.arange(n)]=rng.choice([-1.,1.],idx.shape)
        Y=A@X+rng.normal(0,.01,(64,n))
        for method in ['OMP','Lasso','IHT','HTP']:
            t=time.perf_counter()
            if method=='OMP':P=orthogonal_mp(A,Y,n_nonzero_coefs=k)
            elif method=='Lasso':P=Lasso(alpha=.0005,max_iter=20000,fit_intercept=False).fit(A,Y).coef_.T
            else:
                P=np.zeros_like(X)
                for _ in range(12):
                    R=P+A.T@(Y-A@P)*(1.0/np.linalg.norm(A,2)**2 if method=='IHT' else 1)
                    ids=np.argpartition(-abs(R),k,axis=0)[:k];P.fill(0)
                    if method=='IHT':P[ids,np.arange(n)]=R[ids,np.arange(n)]
                    else:
                        for i,j in enumerate(ids.T):P[j,i]=np.linalg.lstsq(A[:,j],Y[:,i],rcond=None)[0]
            elapsed=time.perf_counter()-t
            for i in range(n):w.writerow([key,k,method,i,np.linalg.norm(P[:,i]-X[:,i])/np.sqrt(k),int(set(abs(P[:,i]).argsort()[-k:])==set(idx[:,i])),elapsed])
