"""Reutilizar exclusivamente el residuo del bloque anterior, sin pedir otra lectura."""
from pathlib import Path
import numpy as np,sys,json
src=Path(sys.argv[1]);sys.path.insert(0,str(src))
from minimo import classify
x=np.load(src/'potencia.npy');z=np.load(src/'certificado.npz')
valid=np.ones(int(z['size']),bool);valid[z['gaps']]=False
w=int(z['w'])
avg_count=len(z['n'])
def run(h):
    left=None;cost=[0,0];err=0
    for j,(n,s,q) in enumerate(zip(z['n'],z['s'],z['q'])):
        n,s,q=map(int,(n,s,q))
        if n==0:left=None;continue
        idx=j*w+np.flatnonzero(valid[j*w:(j+1)*w])
        seen={-1:s/n if left is None else left,n:s/n}
        ids=list(range(n));answers=[None]*n
        while classify(len(ids),s,q,h)==2:
            sign=1 if s<len(ids)*h else -1
            def score(i):
                a=max(k for k in seen if k<i);b=min(k for k in seen if k>i)
                return sign*((b-i)*seen[a]+(i-a)*seen[b])/(b-a)
            i=max(ids,key=score);v=int(x[idx[i]])
            cost[int(j>=avg_count//2)]+=1
            answers[i]=v>=h;seen[i]=v;ids.remove(i);s-=v;q-=v*v
        for i in ids:answers[i]=classify(len(ids),s,q,h)
        left=seen[n-1] if n-1 in seen else s/len(ids)
        err+=int(np.sum(answers!=(x[idx]>=h)))
    assert not err
    return dict(primera=cost[0],segunda=cost[1],total=sum(cost),errores=err)
r={h:run(h) for h in (8000,7000,9000)}
print(r);Path('continuidad.json').write_text(json.dumps(r,indent=2)+'\n')
