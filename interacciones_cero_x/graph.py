"""Implicaciones binarias entre grupos. Vértices numerados en orden topológico."""
import numpy as np,itertools,json,time
from pathlib import Path
def solve(n,edges,read,order):
    up=[[] for _ in range(n)];down=[[] for _ in range(n)]
    for i,j in edges:
        assert 0<=i<j<n
        up[i].append(j);down[j].append(i)
    state=bytearray([2])*n;c=0
    for i in order:
        if state[i]!=2:continue
        v=read(i);c+=1
        adj=up if v else down
        work=[i];state[i]=v
        while work:
            for j in adj[work.pop()]:
                if state[j]==2:state[j]=v;work.append(j)
                else:assert state[j]==v
    assert 2 not in state
    needed=sum(not any(state[j]==v for j in (down if v else up)[i]) for i,v in enumerate(state))
    return state,c,needed
rng=np.random.default_rng(29)
for _ in range(150):
    n=7;E=[(i,j) for i in range(n) for j in range(i+1,n) if rng.random()<.25]
    valid=[bytes(x) for x in itertools.product(range(2),repeat=n) if all(x[i]<=x[j] for i,j in E)]
    x=valid[rng.integers(len(valid))]
    ans,c,k=solve(n,E,x.__getitem__,range(n))
    brute=next(m for m in range(n+1) if any(all(any(x[i]!=y[i] for i in s) for y in valid if y!=x) for s in itertools.combinations(range(n),m)))
    assert ans==x and k==brute<=c
# Cuadrícula conectada con fronteras irregulares.
n=1024
def edges():
    for i in range(n*n):
        if i%n<n-1:yield i,i+1
        if i<n*(n-1):yield i,i+n
def order():
    for r in range(n):
        stack=[(0,n)]
        while stack:
            a,b=stack.pop()
            if a>=b:continue
            m=(a+b)//2
            yield r*n+m
            stack.extend([(a,m),(m+1,b)])
boundary=np.sort(rng.integers(0,n+1,n))[::-1]
x=(np.arange(n)[None,:]>=boundary[:,None]).astype('u1').tobytes()
t=time.perf_counter();ans,c,k=solve(n*n,edges(),x.__getitem__,order())
assert ans==x
res=dict(vertices=n*n,edges=2*n*(n-1),queries=c,minimum=k,seconds=time.perf_counter()-t)
print(res);Path('graph.json').write_text(json.dumps(res,indent=2))
def staircase(n,read):
    j=n-1;c=0;rows=[]
    for i in range(n):
        while j>=0:
            c+=1
            if not read(i*n+j):break
            j-=1
        rows.append(bytes(j+1)+bytes([1])*(n-j-1))
    return b''.join(rows),c
out,count=staircase(n,x.__getitem__)
assert out==x and k<=count<=2*n-1
res['staircase']=count
Path('graph.json').write_text(json.dumps(res,indent=2))
