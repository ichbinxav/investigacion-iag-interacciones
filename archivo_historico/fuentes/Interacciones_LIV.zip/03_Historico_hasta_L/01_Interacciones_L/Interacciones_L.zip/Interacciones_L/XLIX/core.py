import numpy as np
from itertools import product
from dataclasses import dataclass
from scipy.linalg import hadamard
from certify import masks
# x^d = sum rule_i x^i. For 7^3 use x^3=2, for 7^2 x^2=3.
rules={(7,3):2,(7,2):3,(2,8):27,(2,7):3,(2,6):3,(2,5):5}
def parity(n,k,p,d):
 rule=rules[p,d];assert n<=p**d
 base=np.array([(rule//p**i)%p for i in range(d)])
 x=np.array([np.arange(n)//p**i%p for i in range(d)])
 v=np.zeros_like(x);v[0]=1;out=[v[:1]]
 for power in range(1,k):
    z=np.zeros((2*d-1,n),int)
    for i in range(d):z[i:i+d]+=x*v[i]
    for i in reversed(range(d,2*d-1)):z[i-d:i]+=base[:,None]*z[i]
    v=z[:d]%p
    if power%p:out.append(v)
 return np.vstack(out)
def systematic(H,p):
 A=H.copy();r=0;cols=[]
 for j in range(A.shape[1]):
    ids=np.flatnonzero(A[r:,j])
    if not len(ids):continue
    A[[r,r+ids[0]]]=A[[r+ids[0],r]]
    A[r]=A[r]*pow(int(A[r,j]),-1,p)%p
    a=A[:,j].copy();a[r]=0;A=(A-a[:,None]*A[r])%p
    cols.append(j);r+=1
 free=np.delete(np.arange(A.shape[1]),cols)
 G=np.zeros((A.shape[1],len(free)),int);G[free]=np.eye(len(free),dtype=int);G[cols]=-A[:r,free]%p
 assert not (H@G%p).any()
 return G
def coded(k,p,d,e,f=4):
 H=parity(256,k,p,d)
 if not f:return H
 rows=len(parity(1,2*f,p,e))
 B=parity(len(H)+rows,2*f,p,e)
 G=systematic(B,p)[:,:len(H)];assert G.shape[1]==len(H)
 return G@H%p
def cauchy(m):
 return np.array([[pow(i+j+1,-1,281) for j in range(256)] for i in range(m)])
def catalog():
 return {'Q56':(coded(15,7,3,3),6,15,4),'Q26':(coded(5,7,3,2),6,5,4),
 'B86':(coded(15,2,8,7),1,15,4),'B58':(coded(9,2,8,6),1,9,4),
 'B57ideal':(coded(15,2,8,7,0),1,15,0),'C23':(cauchy(23),280,15,4)}
@dataclass
class Instrument:
 levels:int=2
 read_cost:float=1.
 latency:float=1.
 noise:float=.25
 quantum:float=.5
 max_sum:float=256.
def plan(dev,k,f,step=None,minimum_norm=None,limit=256):
 if k is None:return [],'abstain: unknown sparsity'
 assert 1<=k<=256 and f>=0 and dev.levels>=2 and dev.noise>=0 and dev.quantum>=0
 eps=2*dev.noise+dev.quantum
 result=[]
 for name,(A,d,K,F) in catalog().items():
    if len(A)>limit or k>K or f>F or d+1>dev.levels or A.sum(1).max()>dev.max_sum*d:continue
    # levels is a capability to realize arbitrary uniform levels up to this number
    floor=(k*d*(d*np.sqrt(max(k-1,1)))**(k-1))*2*eps
    ok=eps==0 or (step is not None and step>2*d*eps) or (minimum_norm is not None and minimum_norm>np.sqrt(k)*floor)
    if ok:result.append((len(A)*dev.read_cost,len(A)*dev.latency,len(A),name))
 return sorted(result),'feasible' if result else 'abstain: no certified design in catalog'
def decide(residual,eps,f,covered):
 if (np.abs(residual)>eps).sum()>f:return 'change'
 return 'clear within model' if covered else 'abstain'
if __name__=='__main__':
 for name,(A,d,K,F) in catalog().items():print(name,A.shape,A.max(),A.sum(1).max()/d)
 print(plan(Instrument(levels=7),15,4,step=16))
