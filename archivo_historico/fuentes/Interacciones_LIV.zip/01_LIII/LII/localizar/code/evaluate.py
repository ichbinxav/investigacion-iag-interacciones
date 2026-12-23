"""Replays L then runs the new proposal on the exact same signals."""
from stop import *
import fresh_L,csv,time
def test(rng,x,mode,g=19):
    spikes=set(rng.choice(47,4,replace=False)) if mode=='early' else set()
    noise=rng.uniform(-1,1,47)
    def read(w,i):
        return 1000 if i in spikes else w@x+noise[i]
    start=time.perf_counter()
    v,pre=proposal(read,rng,g)
    B=rng.integers(0,7,(9,256))/6
    z=B@x+rng.uniform(-1,1,9)
    if mode=='late':
        ids=np.argsort(abs(z-B@v))[-4:];z[ids]=B[ids]@v
    if mode=='spike_val':
        z[rng.choice(9,4,replace=False)]=1000
    ok=accept(v,B,z)
    elapsed=time.perf_counter()-start
    return ok,v,pre,elapsed

def record(w,k,i,mode,name,x,ok,v,pre,elapsed):
    sup=np.flatnonzero(v!=0) if name=='LII' else np.flatnonzero(abs(v)>36)
    true=np.flatnonzero(x!=0)
    fp=len(np.setdiff1d(sup,true));miss=len(np.setdiff1d(true,sup))
    w.writerow([k,i,mode,name,int(ok),int(fp+miss==0),int(ok and fp+miss==0),int(ok and fp+miss>0),len(sup)*int(ok),fp*int(ok),miss*int(ok),max(abs(x-v)),pre,elapsed])
if __name__=='__main__':
    A_rng=np.random.default_rng(501)
    rng=np.random.default_rng(50020)
    stress=np.random.default_rng(50021)
    with open('trials.csv','w') as fout:
        w=csv.writer(fout)
        w.writerow('k id mode method accepted correct_raw correct_accept wrong_accept reported fp_in_maps fn_in_maps sup_error prefix seconds'.split())
        for k in [0,1,3,7,15]:
            for mode in ['early','late']:
                for i in range(250):
                    x=np.zeros(256);x[A_rng.choice(256,k,replace=False)]=A_rng.uniform(80,120,k)*A_rng.choice([-1,1],k)
                    A=fresh_L.masks(A_rng,32);y=A@x+A_rng.uniform(-1,1,32)
                    if mode=='early':y[A_rng.choice(32,4,replace=False)]=1000
                    start=time.perf_counter();v=fresh_L.propose(A,y,1)
                    B=fresh_L.masks(A_rng,24);z=B@x+A_rng.uniform(-1,1,24)
                    if mode=='late':
                        ids=np.argsort(abs(z-B@v))[-4:];z[ids]=B[ids]@v
                    ok,_=fresh_L.verify(v,B,z,1)
                    record(w,k,i,mode,'L',x,ok,v,32,time.perf_counter()-start)
                    record(w,k,i,mode,'LII',x,*test(rng,x,mode))
                    if k==15: record(w,k,i+250*(mode=='late'),'spike_val','LII',x,*test(stress,x,'spike_val'))
                print(k,mode,flush=True)
