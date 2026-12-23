from ranking import solve,minimum
import itertools as it,numpy as np,random,json,sys,zipfile,io
from pathlib import Path
rng=random.Random(23)
hist=[0]*4
for _ in range(2000):
    n=rng.randint(3,7);k=rng.randint(1,3)
    l=[rng.randrange(6) for i in range(n)]
    u=[v+rng.randrange(5) for v in l]
    x=[rng.randint(a,b) for a,b in zip(l,u)]
    def rank(y):return sorted(range(n),key=lambda i:(-y[i],i))[:k]
    ids,c,e=solve(np.array(l),np.array(u),x.__getitem__,k)
    assert ids==rank(x)
    b=sum((u[i],-i)>(x[ids[-1]],-ids[-1]) for i in range(n) if i not in ids)+minimum(l,u,x,ids,e)
    def valid(S):
        return all(rank(y)==ids for y in it.product(*[([x[i]] if i in S else [l[i],u[i]]) for i in range(n)]))
    brute=next(j for j in range(n+1) if any(valid(S) for S in it.combinations(range(n),j)))
    assert brute==b and 0<=c-b<=k
    hist[c-b]+=1
with zipfile.ZipFile(sys.argv[1]) as z:
    a=np.load(io.BytesIO(z.read('potencia.npy')))
a=a[a>=0].astype(int)
assert max(a)<16384
def packets(idx):
    dp=[0];prev=[]
    for j,end in enumerate(idx):
        cost,i=min((dp[i]+32+8*(end-idx[i]+1),i) for i in range(j,max(-1,j-64),-1) if end-idx[i]<64)
        dp.append(cost);prev.append(i)
    j=len(idx);out=[]
    while j:
        i=prev[j-1];out.append((idx[i],idx[j-1]+1));j=i
    return out,dp[-1]
h=[7000,8000,9000];lo=a//256*256
idx=np.flatnonzero(np.searchsorted(h,lo,side='right')!=np.searchsorted(h,lo+255,side='right')).tolist()
out,cost=packets(idx)
v=lo.copy()
for i,j in out:v[i:j]+=a[i:j]%256
for t in h:assert np.array_equal(a>=t,v>=t)
res=dict(hist=hist,n=len(a),required=len(idx),packets=len(out),read=sum(j-i for i,j in out),base=14*len(a),initial=6*len(a),bits=6*len(a)+cost)
print(res);Path('pruebas.json').write_text(json.dumps(res,indent=2))
