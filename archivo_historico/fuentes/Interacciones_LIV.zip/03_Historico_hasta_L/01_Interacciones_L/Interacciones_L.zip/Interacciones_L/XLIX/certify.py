import numpy as np,csv
from scipy.linalg import hadamard
def masks(q=16):
 H=hadamard(q*q).astype(int)
 ids=np.array([i^ (q+1) for i in range(q*q) if ((i//q)&(i%q)).bit_count()%2])
 ids.sort();A=H[ids];m=len(ids)
 assert ids[0]==0 and m==q*(q-1)//2
 assert np.max(abs(A.T@A-m*np.eye(q*q)))==q//2
 null=np.zeros(q*q);null[:q]=H[q+1,:q]
 assert np.all(A@null==0)
 return ids,A
if __name__=='__main__':
 for q in (4,8,16,32):
    ids,A=masks(q);print(q,len(A))
 ids,A=masks();np.savetxt('masks.csv',(A+1)//2,fmt='%i',delimiter=',')
 B=(A+1)/2;rng=np.random.default_rng(48)
 with open('noise.csv','w') as fp:
    w=csv.writer(fp);w.writerow(['k','bad','amplitude','count','detected','certified','required_l2','min_l2'])
    for k in [0,1,2,4,8,12,14,15,16]:
     for f in [0,1,2,4]:
      for amp in [1,8,64]:
        n=512
        x=np.zeros((n,256))
        idx=rng.random(x.shape).argsort(1)[:,:k]
        x[np.arange(n)[:,None],idx]=rng.choice([-amp,amp],(n,k))
        if k==16:x[:32]=amp*np.r_[A[0,:16]*hadamard(16)[1],np.zeros(240)]
        def sample(z):
            a=z@B.T+rng.uniform(-.25,.25,(n,len(B)))
            return np.round(a*2)/2
        y=sample(x)-sample(x*0)
        z=2*y-y[:,:1]
        bad=rng.random(z.shape).argsort(1)[:,:f]
        z[np.arange(n)[:,None],bad]=0
        # Known clean DC or failures after conversion. Reject H0 only after f+1 excursions.
        hit=(np.abs(z)>3).sum(1)>f
        lam=120*(16-k)/15-2*f*k
        bound=6*np.sqrt((120-2*f)/lam) if lam>0 else np.inf
        good=np.linalg.norm(x,axis=1)>bound
        assert np.all(hit[good]) and (k or not hit.any())
        w.writerow([k,f,amp,n,hit.sum(),good.sum(),bound,np.linalg.norm(x,axis=1).min()])
