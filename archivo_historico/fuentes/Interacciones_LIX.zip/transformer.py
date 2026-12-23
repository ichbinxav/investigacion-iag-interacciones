import numpy as np,pandas as pd,time
from sklearn.datasets import load_digits
from scipy.special import softmax
r=np.random.default_rng(59)
X,y=load_digits(return_X_y=True)
X=X.reshape(-1,8,8)/16;Y=np.eye(10)[y]
def init(n,m):return r.normal(size=(n,m))*np.sqrt(1/n)
P=[init(8,32),init(8,32),init(32,32),init(32,32),init(32,32),init(32,64),init(64,32),init(32,10)]
M=[0]*8;V=M.copy()
def forward(x,target=None):
 global step
 E,L,Q,K,W,F,G,H=P
 u=x@E+L;q=u@Q;k=u@K;v=u@W
 a=softmax(q@k.transpose(0,2,1)/np.sqrt(32),-1)
 b=u+a@v;h=np.maximum(b@F,0);o=(b+h@G).mean(1)
 p=softmax(o@H,1)
 if target is None:return p,[(u,Q),(b,F),(h,G)]
 def outer(x,y):return x.reshape(-1,x.shape[-1]).T@y.reshape(-1,y.shape[-1])
 t=(p-target)/len(p);do=np.broadcast_to((t@H.T)[:,None,:]/8,b.shape)
 dh=(do@G.T)*(h>0);db=do+dh@F.T
 dv=a.transpose(0,2,1)@db;da=db@v.transpose(0,2,1)
 ds=a*(da-(a*da).sum(-1,keepdims=True))/np.sqrt(32)
 dq=ds@k;dk=ds.transpose(0,2,1)@q
 du=db+dq@Q.T+dk@K.T+dv@W.T
 step+=1
 for i,g in enumerate([outer(x,du),du.sum(0),outer(u,dq),outer(u,dk),outer(u,dv),outer(b,dh),outer(h,do),o.T@t]):
    M[i]=.9*M[i]+.1*g;V[i]=.999*V[i]+.001*g*g
    P[i]-=.003*M[i]/(1-.9**step)/(np.sqrt(V[i]/(1-.999**step))+1e-8)
step=0
for epoch in range(25):
 for j in np.array_split(r.permutation(1400),22):forward(X[j],Y[j])
p,ops=forward(X[1400:]);print('accuracy',np.mean(p.argmax(1)==y[1400:]),flush=True)
np.savez('weights.npz',*P)
rows=[]
def quant(x):return np.rint(127*x/abs(x).max())
for task,(U,W) in zip(['Q','FF1','FF2','HPC'],ops+[(init(1024,1024),init(1024,1024))]):
 A=quant(U.reshape(-1,U.shape[-1]));B=quant(W);n,d=len(A),B.shape[1];T=A@B
 for seed in range(12):
  for mode in ['clean','isolated','pairs','hidden','burst']:
   C=T.copy();i=r.choice(n,16,False);j=r.integers(0,d-2,16)
   if mode=='isolated':C[i[0],j[0]]+=1
   if mode=='pairs':C[i,j]+=3;C[i,j+1]-=3
   if mode=='burst':C[:32,:16]+=5
   if mode=='hidden':C[i,j]+=1;C[i,j+1]-=2;C[i,j+2]+=1
   for method in r.permutation(['full','proj','detect','sign16','columns','moments']):
    Z=C.copy();start=time.perf_counter_ns()
    if method=='full':Z=A@B
    elif method=='columns':
        R=r.integers(65536,size=(1,n)).astype(float);bad=np.flatnonzero(R@Z!=(R@A)@B)
        if len(bad):Z[:,bad]=A@B[:,bad]
    else:
        if method=='moments':R=np.stack([np.ones(d),np.arange(d)],1)
        elif method=='sign16':R=r.integers(2,size=(d,16)).astype(float)
        else:R=r.integers(65536,size=(d,1)).astype(float)
        bad=np.flatnonzero(np.any(Z@R!=A@(B@R),axis=1))
        if len(bad):
            if method=='detect':Z=A@B
            else:Z[bad]=A[bad]@B
    ms=(time.perf_counter_ns()-start)/1e6
    rows.append([task,seed,mode,method,ms,int(not np.array_equal(Z,T))])
a=pd.DataFrame(rows,columns='task seed mode method ms wrong'.split());a.to_csv('compute.csv',index=False)
print(a.groupby(['task','method']).ms.median().unstack());print(a.groupby('method').wrong.sum())
