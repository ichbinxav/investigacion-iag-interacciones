import numpy as np,pandas as pd,os
from scipy.linalg import hadamard
H=hadamard(256)
def check(path):
 ids=np.loadtxt(path,dtype=int);A=H[ids]
 assert len(ids)==len(set(ids))
 d=int((len(ids)-abs(A.sum(0)[1:]).max())//2)
 assert d>=9
 # Count rows in four sign classes for each independent pair of contrasts
 S=A.sum(0);M=np.arange(1,256)
 i,j=np.triu_indices(255,1);u=M[i];v=M[j]
 counts=np.asarray([(len(ids)+a*S[u]+b*S[v]+a*b*S[u^v])//4 for a in [-1,1] for b in [-1,1]])
 assert (np.sort(counts,axis=0)[:2].sum(0)>=9).all()
 print(path,d,counts.min(),np.sum(counts.min(0)<9))
 if counts.min()<9:
    a,b=np.unravel_index(counts.argmin(),counts.shape)
    l,r=[(-1,-1),(-1,1),(1,-1),(1,1)][a]
    y=A[:,[0,u[b],v[b],u[b]^v[b]]]@np.array([1,l,r,l*r])
    assert np.count_nonzero(y)<9
    print('four-point witness',0,u[b],v[b],u[b]^v[b],'values',1,l,r,l*r,'rows',np.count_nonzero(y))
for p in ['minrows.txt','joint32.txt','joint42.txt','joint56.txt']:
 check(p)
if os.path.getsize('rows26.txt'):check('rows26.txt')
r=pd.read_csv('shared.csv');assert len(r)==13*74*2*3
for m in [41,42,45,46,56]:
 a=r[r.m==m];print(m,a.groupby('method').d.first().to_dict(),a.groupby(['ch','method']).loss.mean().to_dict())
print('repeats',pd.read_csv('cal.csv').shape)
