"""Exploratory: use an initial blind round, then touch only live assignments.
Final sweep unless all outcomes are already fixed. All queries in a round are billable."""
exec(open('lotes.py').read().split('def replay(')[0])
oracle=np.zeros((N,10),int);np.add.at(oracle,(X.ravel(),Y.ravel()),1)
def go(p,step,seed):
 start=time.perf_counter();rng=np.random.default_rng(seed)
 rem=tot.copy();counts=np.zeros((N,10),int)
 pending=np.ones(N,bool);booked=np.zeros(B,bool)
 trace=[]
 while pending.any():
    merit=G@pending.astype(float)
    eligible=np.flatnonzero((merit>0)&(~booked))
    assert len(eligible)
    tie=rng.random(B)
    size=step if trace else int(p*B)
    t=eligible[np.argsort(-merit[eligible]-tie[eligible])[:size]]
    booked[t]=True;z=X[t].ravel()
    np.add.at(rem,z,-1);np.add.at(counts,(z,Y[t].ravel()),1)
    vals=counts*16-np.arange(10)
    v=np.partition(vals,-2,axis=1)
    pending=v[:,-1]-v[:,-2]<=16*rem
    trace.append(len(t))
 duration=time.perf_counter()-start
 assert np.array_equal(counts.argmax(1),oracle.argmax(1))
 return [p,step,seed,len(trace),booked.sum(),duration,(B-booked.sum())*1.50,' '.join(map(str,trace))]
res=pd.DataFrame([go(p,s,r) for p in [.65,.75,.85,.9] for s in [32,64,128,256,2571] for r in range(52,57)],columns='pilot block seed rounds batches seconds diff_usd sizes'.split())
res.to_csv('front.csv',index=False)
print(res.groupby(['pilot','block']).mean(numeric_only=True))
