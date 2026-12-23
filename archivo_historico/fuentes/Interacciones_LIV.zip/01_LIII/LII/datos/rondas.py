"""Charge complete rounds. Only selected batches expose their y values."""
exec(open('lotes.py').read().split('def replay(')[0])
oracle=np.zeros((N,10),int);np.add.at(oracle,(X.ravel(),Y.ravel()),1)
def rounds(step,seed):
 start=time.perf_counter();rng=np.random.default_rng(seed)
 rem=tot.copy();counts=np.zeros((N,10),int)
 pending=np.ones(N,bool);booked=np.zeros(B,bool)
 tie=rng.random(B)*1e-5
 j=0
 while pending.any():
    merit=G@pending.astype(float)+tie
    merit[booked]=-1
    t=np.argsort(-merit)[:min(step,B-sum(booked))]
    assert len(t)
    booked[t]=True;j+=1;z=X[t].ravel()
    np.add.at(rem,z,-1);np.add.at(counts,(z,Y[t].ravel()),1)
    vals=counts*16-np.arange(10)
    p=np.partition(vals,-2,axis=1)
    pending=p[:,-1]-p[:,-2]<=16*rem
 duration=time.perf_counter()-start
 assert np.array_equal(counts.argmax(1),oracle.argmax(1))
 return [step,seed,j,booked.sum(),duration,(B-booked.sum())*1.50]
records=[rounds(s,r) for s in (16,32,64,128,256,512) for r in range(52,57)]
res=pd.DataFrame(records,columns='block seed rounds batches seconds diff_usd'.split())
res.to_csv('rounds.csv',index=False)
print(res.groupby('block').mean())
