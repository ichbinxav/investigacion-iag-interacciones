import numpy as np
rng=np.random.default_rng(42)
def basis(rows):
    B={}
    for x in rows:
        x=x.copy()
        for p,v in sorted(B.items()):
            if x[p]: x^=v
        nz=np.flatnonzero(x)
        if len(nz): B[int(nz[0])]=x
    return B
n,k,m,test=64,12,40,10000
# Hidden linear family, with independent latent coordinates, randomly permuted.
G=np.concatenate([np.eye(k,dtype=np.uint8),rng.integers(0,2,(k,n-k),dtype=np.uint8)],axis=1)[:,rng.permutation(n)]
X=(rng.integers(0,2,(m,k),dtype=np.uint8)@G)%2
B=basis(X); P=sorted(B); R=np.array([B[p] for p in P]); rank=len(P)
Y=(rng.integers(0,2,(test,k),dtype=np.uint8)@G)%2
obs=Y[:,P].copy(); pred=np.zeros_like(Y)
for i,p in enumerate(P):
    a=obs[:,i].copy(); pred^=a[:,None]*R[i]; obs^=a[:,None]*R[i,P]
errors=np.count_nonzero(np.any(pred!=Y,axis=1))
print(dict(rank=rank,errors=errors,training=m*n,test_cost=test*rank,total=m*n+test*rank,baseline=(m+test)*n,saving=1-(m*n+test*rank)/((m+test)*n),break_even=m*n/(n-rank)))
# Independent full scans detect distribution shift; not a universal certificate.
Z=Y.copy(); Z[:,next(i for i in range(n) if i not in P)]^=1
print('shift detected on full audits:',np.count_nonzero(np.any(pred!=Z,axis=1)))
