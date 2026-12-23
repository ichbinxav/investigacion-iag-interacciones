"""New reconstruction, not historical PHI source. Deterministic synthetic benchmarks."""
import numpy as np
from collections import deque
from time import perf_counter

def circuits():
    n=3; root=tuple(1<<i for i in range(n)); ops=[(i,j) for i in range(n) for j in range(n) if i!=j]
    def step(a,i,j):
        b=list(a); b[i]^=b[j]; return tuple(b)
    paths={root:()}; q=deque([root])
    while q:
        a=q.popleft()
        for i,j in ops:
            b=step(a,i,j)
            if b not in paths: paths[b]=paths[a]+((i,j),); q.append(b)
    for a,path in paths.items():
        b=root
        for i,j in path: b=step(b,i,j)
        assert b==a
    assert len(paths)==168
    return dict(states=len(paths),total_gates=sum(map(len,paths.values())),max_gates=max(map(len,paths.values())))

def differential():
    rng=np.random.default_rng(92); a=rng.integers(0,2,(64,128)); d=rng.integers(-10,11,128); truth=a@d
    alive=np.arange(len(a)); partial=np.zeros(len(a),dtype=int); unseen=np.ones(len(d),bool); queries=0
    for k in range(len(d)):
        partial+=a[:,k]*d[k]; unseen[k]=False; queries+=1
        j=alive[np.argmin(partial[alive])]; delta=a[alive]-a[j]; lower=partial[alive]-partial[j]-10*np.abs(delta[:,unseen]).sum(axis=1)
        alive=alive[lower<=0]
        if len(alive)==1: break
    assert truth[alive].min()==truth.min()
    return dict(queries=queries,full_queries=len(d),survivors=len(alive),optimal_cost=int(truth.min()))

def active():
    rng=np.random.default_rng(124); x=np.array([(a,b) for a in range(5) for b in range(5)]); h=np.array([(a,b,c) for a in range(5) for b in range(5) for c in range(5)]); p=(h[:,0,None]+h[:,1,None]*x[:,0]+h[:,2,None]*x[:,1])%5
    counts=[]
    for target in rng.integers(len(h),size=100):
        alive=np.arange(len(h)); count=0
        while len(alive)>1:
            scores=[len(alive)**2-sum(np.bincount(p[alive,k],minlength=5)**2) for k in range(len(x))]; k=int(np.argmax(scores)); assert scores[k]>0
            alive=alive[p[alive,k]==p[target,k]]; count+=1
        assert alive[0]==target; counts.append(count)
    return dict(trials=100,queries=sum(counts),max_queries=max(counts),hypotheses=len(h))

def hidden():
    rng=np.random.default_rng(150); n=3000; u=rng.normal(0,.3,n); x=np.zeros(n); z=0.
    for t in range(n-1): x[t+1]=.4*x[t]+z+.2*np.sin(x[t])+u[t]; z=.15*x[t]
    t=np.arange(1,n-1); X=np.column_stack([x[t],x[t-1],np.sin(x[t]),x[t]**3,u[t]]); y=x[t+1]; train=1500
    # exhaustive feature subset selection on training only
    import itertools
    best=None
    for k in range(1,6):
        for ids in itertools.combinations(range(5),k):
            v=X[:train,ids]; w=np.linalg.lstsq(v,y[:train],rcond=None)[0]; mse=np.mean((v@w-y[:train])**2); score=train*np.log(max(mse,1e-28))+k*np.log(train)
            if best is None or score<best[0]: best=(score,ids,w)
    _,ids,w=best; pred=X[train:,ids]@w
    return dict(features=[['x','lag','sin','cube','input'][i] for i in ids],coefficients=w.tolist(),test_rmse=float(np.sqrt(np.mean((pred-y[train:])**2))))

def main():
    out={}
    for f in (circuits,differential,active,hidden):
        t=perf_counter(); out[f.__name__]=f(); out[f.__name__]['seconds']=perf_counter()-t
    return out
