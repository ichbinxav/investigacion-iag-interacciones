"""Variable prefix and online audit at equal global measurement cap."""
from stop import *
import csv,collections
def delta(m,t):
    return sum(comb(m,j)*6**j for j in range(5+t))/7**m
def policy(rng,x,mode,n):
    spikes=set(rng.choice(n,4,replace=False)) if mode=='early' else set()
    noise=rng.uniform(-1,1,n)
    def read(w,i):
        return 1000 if i in spikes else w@x+noise[i]
    v,pre=proposal(read,rng,budget=n)
    m=56-n;t=4
    B=rng.integers(0,7,(m,256))/6
    z=B@x+rng.uniform(-1,1,m)
    if mode=='late':
        ids=np.argsort(abs(z-B@v))[-4:];z[ids]=B[ids]@v
    if mode=='spike_val':
        z[rng.choice(m,4,replace=False)]=1000
    success=0;bad=0;ok=False
    for j in range(m):
        if abs(z[j]-B[j]@v)<=5.6:success+=1
        else:bad+=1
        if success>=m-t:ok=True;break
        if bad>t:break
    return (n+j+1,ok,v)
if __name__=='__main__':
    new=np.random.default_rng(5152)
    s=collections.defaultdict(lambda:np.zeros(6))
    with open('flexible.csv','w') as f:
        w=csv.writer(f)
        w.writerow('fit audit mode id count accepted correct_raw correct_accept wrong_accept'.split())
        for i in range(500):
            x=np.zeros(256);x[new.choice(256,15,replace=False)]=new.uniform(80,120,15)*new.choice([-1,1],15)
            for n in (42,32):
                for mode in ('early','late','spike_val'):
                    N,ok,v=policy(new,x,mode,n)
                    true=np.array_equal(x!=0,v!=0)
                    a=[N,int(ok),int(true),int(ok and true),int(ok and not true)]
                    w.writerow([n,56-n,mode,i,*a]);s[n,mode]+=[1,*a]
    for (n,mode),a in s.items():
        print(n,mode,'risk',delta(56-n,4),'trials',a[0],'mean',a[1]/a[0],'accepted,correct_raw,correct_accepted,wrong_accepted',a[2:])
