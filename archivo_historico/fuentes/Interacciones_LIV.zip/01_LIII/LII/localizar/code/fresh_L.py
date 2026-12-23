"""One frozen candidate and one fresh holdout. Each row is a sum, in residual units."""
import numpy as np,math,csv
def risk(m=24,q=7,f=4):
    return sum(math.comb(m,j)*(q-1)**j for j in range(2*f+1))/q**m
def masks(rng,m):
    return rng.integers(0,7,(m,256))/6
def propose(A,y,eps):
    # Heuristic. No k from simulator. Refit after trimming 4 most discordant rows.
    ii=np.arange(len(y)); sel=[];x=np.zeros(A.shape[1])
    for step in range(15):
        r=y-A@x
        if sum(abs(r)>1.3*eps)<=4:break
        j=np.argsort(abs(r-np.median(r)))[:-4]
        Z=A[j]-A[j].mean(0)
        s=abs((r[j]-np.mean(r[j]))@Z)/np.maximum(np.linalg.norm(Z,axis=0),1e-8)
        s[sel]=-1;sel.append(np.argmax(s))
        for _ in range(4):
            x[sel]=np.linalg.lstsq(A[j][:,sel],y[j],rcond=None)[0]
            j=np.argsort(abs(y-A@x))[:-4]
    return x
def verify(xhat,B,z,eps):
    assert B.shape==(24,256) and z.shape==(24,) and xhat.shape==(256,)
    assert np.isfinite(eps) and eps>0 and np.isfinite(z).all() and np.isfinite(xhat).all()
    ok=sum(abs(z-B@xhat)>2*eps)<=4
    return ok,np.flatnonzero(abs(xhat)>36*eps) if ok else np.array([],int)
if __name__=='__main__':
    rng=np.random.default_rng(501)
    print('delta24',risk(),'delta56',risk(56),flush=True)
    with open('fresh.csv','w') as f:
        w=csv.writer(f);w.writerow(['k','fault','accepted','sup_error','reported','false','alarm'])
        for k in [0,1,3,7,15]:
            for mode in ['early','late']:
                count=np.zeros(4,int)
                for _ in range(250):
                    x=np.zeros(256);x[rng.choice(256,k,replace=False)]=rng.uniform(80,120,k)*rng.choice([-1,1],k)
                    A=masks(rng,32);y=A@x+rng.uniform(-1,1,32)
                    if mode=='early': y[rng.choice(32,4,replace=False)]=1000
                    pred=propose(A,y,1)
                    B=masks(rng,24);z=B@x+rng.uniform(-1,1,24)
                    if mode=='late':
                        ids=np.argsort(abs(z-B@pred))[-4:];z[ids]=B[ids]@pred
                    ok,idx=verify(pred,B,z,1)
                    alarm=sum(abs(np.r_[y,z])>1)>4
                    err=max(abs(x-pred));fp=sum(x[idx]==0)
                    count+=[ok,len(idx),fp,alarm]
                    w.writerow([k,mode,int(ok),err,len(idx),fp,int(alarm)])
                print(k,mode,count,flush=True)
