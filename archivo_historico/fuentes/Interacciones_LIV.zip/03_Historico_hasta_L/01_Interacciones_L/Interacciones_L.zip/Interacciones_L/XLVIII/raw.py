from certify import masks
import numpy as np,csv
rng=np.random.default_rng(480)
ids,A=masks();B=(A+1)/2
# 119 nonconstant + 9 total-flux readings. Reference and current acquired separately.
B=np.vstack([B[1:],np.ones((9,256))])
def sample(x):
 return np.round((x@B.T+rng.uniform(-.25,.25,(len(x),128)))*2)/2
def signed(y):
 dc=np.median(y[:,119:],axis=1,keepdims=True)
 return np.column_stack((dc,2*y[:,:119]-dc))
with open('raw.csv','w') as f:
 w=csv.writer(f);w.writerow(['k','faults','amp','style','n','detected','eligible','bound'])
 for b in range(5):
    for k in [0,1,2,4,6,7,8,10,12,13,14,15,16]:
     for amp in [1,8,64]:
        n=256;x=np.zeros((n,256));i=np.arange(n)[:,None]
        idx=rng.random(x.shape).argsort(1)[:,:k]
        x[i,idx]=rng.choice([-amp,amp],(n,k))
        base=rng.integers(100,300,(n,256)).astype(float)
        u=sample(base);v=sample(base+x)
        for style in ['dc','stuck','erase']:
            l=u.copy();r=v.copy()
            if style=='dc':l[:,119:119+b]=1e6;r[:,119:119+b]=-1e6
            if style=='stuck':l[:,:b]=r[:,:b]=0
            if style=='erase':
                j=np.abs(signed(v)-signed(u))[:,1:].argsort(1)[:,::-1][:,:b]
                r[i,j]=l[i,j]+(np.median(v[:,119:],1)-np.median(u[:,119:],1))[:,None]/2
            hit=(np.abs(signed(r)-signed(l))>3).sum(1)>b
            lam=8*(16-k)-2*b*k
            bound=6*np.sqrt((120-2*b)/lam) if lam>0 else np.inf
            eligible=np.linalg.norm(x,axis=1)>bound
            assert np.all(hit[eligible]) and (k or not hit.any())
            w.writerow([k,b,amp,style,n,hit.sum(),eligible.sum(),bound])
