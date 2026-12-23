from core import *
from risk import bound
import pandas as pd
def mul(a,b,p,d):
 z=0
 for i in range(d):
    if (b>>i)&1:z^=a
    a*=2
    if a>=2**d:a^=(2**d+rules[p,d])
 return z
for d in [5,6,7,8]:
 # binary multiplication by any nonzero element permutes the field
 assert all(len({mul(a,b,2,d) for b in range(2**d)})==2**d for a in range(1,2**d))
for d in [2,3]:assert not any((i**d-rules[7,d])%7==0 for i in range(7))
rng=np.random.default_rng(49)
for name,(a,D,k,f) in catalog().items():
 for _ in range(200):
    b=a[rng.choice(len(a),len(a)-2*f,replace=False)][:,rng.choice(256,k,replace=False)]
    assert np.linalg.matrix_rank(b)==k
 print(name,'passed')
M=rng.integers(7,size=(32,256))/6
x=np.linalg.svd(M,full_matrices=True)[2][-1];x*=16/np.max(abs(x))
assert np.max(abs(M@x))<1e-10
np.savez('counterexample.npz',M=M,x=x)
a=pd.read_csv('stress.csv');z=np.load('samples.npz')
assert ((z['critical']>1).sum(1)==a.alarm).all()
print(a.groupby('name')[['n','alarm','certificate']].sum())
n=pd.read_csv('neural.csv')
print(n.groupby('method').mean(numeric_only=True))
print(n.pivot(index='scene',columns='method',values='AP').apply(lambda r:r.XLVIII>r['PyOD-AE'],axis=1).sum())
print(n[(n.method=='XLVIII')&n.scene.str.contains('urban')].auc.mean())
print(pd.read_csv('physical.csv').groupby(['set','method']).rmse.mean())
print(pd.read_csv('cs.csv').groupby(['matrix','method'])[['relative_error','support_exact']].mean())
print(plan(Instrument(levels=7),15,4,16))
