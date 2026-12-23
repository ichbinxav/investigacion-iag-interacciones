from math import comb
from dataclasses import dataclass
import numpy as np,csv,time
@dataclass
class Sensor:
 levels:int=7
 analog:float=.25
 quantum:float=.5
 cost:float=1.
 ms:float=1.
 capacity:int=256
 def eps(self):return 2*self.analog+self.quantum
def bound(m,f,L):
 return sum(comb(m,j)*(L-1)**j for j in range(min(m,2*f)+1))/L**m
def plan(sensor,A,f,delta,blocks=1,cap=256):
 assert 0<delta<1 and f>=0 and blocks>=1
 if sensor.capacity<256:return None
 opts=[]
 for L in range(2,sensor.levels+1):
    if A<=4*sensor.eps()*(L-1):continue
    for m in range(1,cap+1):
        p=blocks*bound(m,f,L)
        if p<=delta:
            opts.append((m*blocks*sensor.cost,m*blocks*sensor.ms,m,L,p));break
 return min(opts) if opts else None
def check(obs,sensor,f,L,A,delta,independent=False):
 if not np.all(np.isfinite(obs)):return 'abstain'
 if np.count_nonzero(np.abs(obs)>sensor.eps())>f:return 'change'
 if not independent or not 2<=L<=sensor.levels or A<=4*sensor.eps()*(L-1) or bound(len(obs),f,L)>delta:return 'abstain'
 return 'no large change within risk'
if __name__=='__main__':
 rng=np.random.default_rng(49)
 for blocks in [1,4096]:
    for L in [2,7]:print(blocks,L,plan(Sensor(L),32,4,1e-6,blocks))
 with open('risk.csv','w') as file:
    w=csv.writer(file);w.writerow(['m','L','k','n','miss','bound'])
    for m in [12,16,23,32]:
     for L in [2,7]:
      for k in [1,2,15,64,256]:
        # Only nonzero columns affect the difference. Erase the four strongest.
        n=2000;x=rng.uniform(-20,20,(n,k));x[:,0]=32
        if k==2:x[:,1]=-32
        M=rng.integers(0,L,size=(n,m,k),dtype=np.int8)
        y=np.einsum('ijk,ik->ij',M,x)/(L-1)
        w.writerow([m,L,k,n,int(((np.abs(y)>2).sum(1)<=8).sum()),bound(m,4,L)])
