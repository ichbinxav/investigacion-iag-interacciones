import numpy as np, itertools, csv
from scipy.special import softmax
from sklearn.datasets import load_digits
def radius(e):
 return np.maximum(np.maximum(e,0).sum(0),np.maximum(-e,0).sum(0))
def joint(x):
 a=np.floor(x);p=x-a
 ix=np.argsort(-p,axis=0)
 f=np.take_along_axis(p,ix,axis=0)
 P=np.vstack((np.zeros((1,x.shape[1])),np.cumsum(1-f,axis=0)))
 N=f.sum(0)-np.vstack((P[0],np.cumsum(f,axis=0)))
 r=np.maximum(P,N).argmin(0)
 return a+(np.argsort(ix,axis=0)<r)
def verify():
 count=0
 for n in range(1,8):
    choices=np.array(list(itertools.product([0,1],repeat=n))).T
    for v in itertools.combinations_with_replacement(range(6),n):
        x=np.array(v)[:,None]/5
        assert abs(radius(joint(x)-x)[0]-radius(choices-x).min())<1e-10
        count+=1
    x=np.full((n,1),((n+1)//2)/(n+1))
    assert abs(radius(joint(x)-x)[0]-((n+1)**2//4)/(n+1))<1e-10
 print('checks',count)
def model(P,X):
 E,L,Q,K,V,F,G,H=P
 u=X@E+L
 a=softmax((u@Q)@(u@K).transpose(0,2,1)/np.sqrt(32),-1)
 b=u+a@(u@V); h=np.maximum(b@F,0);o=(b+h@G).mean(1)
 return softmax(o@H,1),[X,None,u,u,u,b,h,o]
def quant(W,x,bits,name):
 delta=np.ptp(W,axis=0)/(2**bits-1);lo=W.min(0)
 Z=np.clip((W-lo)/delta,0,2**bits-1)
 R=joint(Z) if name.startswith('joint') else np.rint(Z)
 if name=='sum':
    a=np.floor(Z);p=Z-a;R=a+(np.argsort(np.argsort(-p,axis=0),axis=0)<np.rint(p.sum(0)))
 if name.endswith('fit'):
    X=x.reshape(-1,len(W))
    B=(X*delta.mean()).T@(X*delta.mean())
    err=B@(R-Z)
    for _ in range(4):
     for i in range(len(W)):
        d=np.clip(np.rint(R[i]-err[i]/max(B[i,i],1e-15)),0,2**bits-1)-R[i]
        R[i]+=d;err+=B[:,i,None]*d
 return lo+delta*R
if __name__=='__main__':
 verify()
 X,y=load_digits(return_X_y=True);X=X.reshape(-1,8,8)/16
 P=list(np.load('weights.npz').values());ref,_=model(P,X[1400:])
 with open('joint.csv','w') as f:
    w=csv.writer(f);w.writerow('bits method seed accuracy logloss maxsubset mse'.split())
    for bits,method in itertools.product([2,3,4,8],['near','joint','nearfit','jointfit']):
        for seed in range(5 if method.endswith('fit') else 1):
            _,acts=model(P,X[np.random.default_rng(seed).choice(1400,128,False)])
            T=[quant(W,x,bits,method) if x is not None else W for W,x in zip(P,acts)]
            p,_=model(T,X[1400:]);e=np.hstack([radius(t-u) for t,u in zip(T,P)])
            w.writerow([bits,method,seed,np.mean(p.argmax(1)==y[1400:]),-np.log(p[np.arange(len(p)),y[1400:]]).mean(),e.max(),np.mean((p-ref)**2)])
 import pandas as pd
 print(pd.read_csv('joint.csv').groupby(['bits','method']).mean())
