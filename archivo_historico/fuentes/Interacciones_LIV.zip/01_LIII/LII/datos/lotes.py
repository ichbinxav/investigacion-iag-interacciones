"""Reproduce the exact class decision from entire real paid assignments. 
The order policy sees the assignment graph, never unrevealed answers."""
import os
for t in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[t]='1'
import pandas as pd,numpy as np,sys,time
from scipy.sparse import csr_matrix
a=pd.read_csv(sys.argv[1] if len(sys.argv)>1 else 'raw.zip',usecols=[0,2,6,8]).query('is_attn_check==0').sort_values('annotator_id',kind='stable')
assert a.groupby('annotator_id').size().eq(200).all() and not a.duplicated(['annotator_id','cifar10_test_test_idx']).any()
X=a.iloc[:,3].to_numpy().reshape(-1,200);Y=a.iloc[:,2].to_numpy().reshape(-1,200)
B=len(X);N=10000;r=np.arange(N)
G=csr_matrix((np.ones(X.size),(np.arange(B).repeat(200),X.ravel())),shape=(B,N))
tot=np.bincount(X.ravel());assert len(tot)==N and min(tot)>0 and B==2571
def replay(method,seed):
 start=time.perf_counter();rng=np.random.default_rng(seed)
 rem=tot.copy();counts=np.zeros((N,10),int)
 pending=np.ones(N,bool);score=np.ones(N)
 booked=np.zeros(B,bool);order=rng.permutation(B)
 weight=rng.random(B)*1e-5
 need=np.zeros(N);trace=[]
 def reveal(t):return Y[t]
 for batch in range(B):
    if method=='random':t=order[batch]
    else:
        if batch%8==0:
            s=G@(pending*score)+weight
        s[booked]=-1
        t=s.argmax()
    booked[t]=True;z=X[t]
    rem[z]-=1
    counts[z,reveal(t)]+=1
    vals=counts[z]*16-np.arange(10)
    p=np.partition(vals,-2,axis=1)
    margin=p[:,-1]-p[:,-2]
    pending[z]=margin<=16*rem[z]
    if method=='pressure':
        score[z]=1+(1-margin/(16*np.maximum(rem[z],1)))**2
    trace.append((method,seed,batch+1,t,int(pending.sum())))
    if not pending.any():break
 duration=time.perf_counter()-start
 # independent check against all responses, only after termination
 oracle=np.zeros_like(counts);np.add.at(oracle,(X.ravel(),Y.ravel()),1)
 assert np.array_equal(counts.argmax(1),oracle.argmax(1))
 return trace,[method,seed,len(trace),B-len(trace),duration,(B-len(trace))*1.5]
out=[];alltr=[]
for method in ['random','open','pressure']:
 for seed in range(52,57):
    tr,v=replay(method,seed);out.append(v);alltr+=tr;print(v,flush=True)
z=pd.DataFrame(out,columns='method seed batches avoided seconds reward_diff_USD'.split());z.to_csv('paid.csv',index=False)
pd.DataFrame(alltr,columns='method seed step assignment_index pending'.split()).to_csv('orders.csv.gz',index=False)
print(z.groupby('method').mean())
