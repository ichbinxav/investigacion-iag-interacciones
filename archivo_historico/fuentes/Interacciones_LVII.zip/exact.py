"""Finite reference fallback, only practical for tiny systems."""
from itertools import combinations,product
from validate import *
def exhaustive(A,y,k=15):
 for s in range(k+1):
    for ids in combinations(range(A.shape[1]),s):
        for z in product([i*(82.5+5*j) for i in [-1,1] for j in range(8)],repeat=s):
            if np.count_nonzero(abs(y-A[:,ids]@np.array(z))>38.5)<=4:return set(ids)
 raise ValueError('incompatible input')
def locate(A,y,complete=False):
 assert A.shape==(111,256) and y.shape==(111,) and np.all((A==0)|(A==1))
 # Every ideal sum is in [-1800,1800]. Projection cannot hurt any valid reading.
 y=np.clip(y,-1801,1801)
 name,s=verify111(A.astype(float),y)
 return ('exact',exhaustive(A,y)) if s is None and complete else (name,s)
if __name__=='__main__':
 for seed in range(20):
    r=np.random.default_rng(seed);A=r.integers(2,size=(111,5));x=np.array([0,80,0,-120,0]);y=A@x+r.uniform(-1,1,111);y[:4]=2000
    assert exhaustive(A,y,2)=={1,3}
 for seed in range(20):
    A,y,j=sample(98000+seed,15,1);a=locate(A,y)[1];assert a is None or a==j
 print('20 tiny exact checks and 20 interface checks passed')
