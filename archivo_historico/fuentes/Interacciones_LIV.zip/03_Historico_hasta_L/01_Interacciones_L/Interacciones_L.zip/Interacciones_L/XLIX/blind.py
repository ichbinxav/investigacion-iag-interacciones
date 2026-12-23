from math import comb
import csv,numpy as np
def miss(m,f):
 return sum(comb(m,i) for i in range(min(m,2*f)+1))/2**m
def need(delta,f):
 assert 0<delta<1
 return next(i for i in range(1,10000) if miss(i,f)<=delta)
def check(y,eps,f,delta):
 h=int((np.abs(y)>eps).sum())
 if h>f:return 'change'
 return 'no large change at requested risk' if miss(len(y),f)<=delta else 'abstain'
if __name__=='__main__':
 rng=np.random.default_rng(4901)
 with open('blind.csv','w') as f:
    w=csv.writer(f);w.writerow(['m','f','miss_bound','n','missed'])
    for faults in [0,1,2,4,8]:
        print(faults,[need(d,faults) for d in [1e-3,1e-6,1e-9,1e-6/4096]])
        for m in [16,23,32,48,56,64]:
            # Exact worst-tail construction: a fixed +8/-8 pair and independent Bernoulli tests
            hit=rng.binomial(m,.5,100000)
            w.writerow([m,faults,miss(m,faults),len(hit),int((hit<=2*faults).sum())])
            if faults==4:print(m,miss(m,4))
