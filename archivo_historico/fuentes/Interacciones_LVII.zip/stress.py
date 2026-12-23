from exact import *
with open('stress.csv','w') as f:
 w=csv.writer(f);w.writerow(['seed','method','abstain','wrong','ms'])
 for i in range(120):
    r=np.random.default_rng(99000+i);A=r.integers(2,size=(111,256)).astype(float);x=np.zeros(256);x[:14]=[80,-80]*7
    y=A@x+np.where(A[:,14]>0,1,-1)
    ids=np.argsort(A[:,14]-A[:,0])[-4:];y[ids]+=400
    t=time.perf_counter();m,s=locate(A,y);w.writerow([i,m,int(s is None),int(s is not None and s!=set(range(14))),1000*(time.perf_counter()-t)])
