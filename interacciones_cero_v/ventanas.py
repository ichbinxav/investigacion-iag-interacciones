"""Certificado mínimo simultáneo con dos momentos exactos y múltiples umbrales."""
import itertools as it,json,time,sys,math,random
import numpy as np
from bisect import bisect_right
from pathlib import Path
H=(7000,8000,9000)
def suficiente(r,s,q,probe,h):
    if r<2:return True
    D=(r-1)*(r*q-s*s)
    i=bisect_right(h,probe)
    return (not i or (s>=r*h[i-1] and (s-r*h[i-1])**2>=D)) and (i==len(h) or (s<r*h[i] and (r*h[i]-s)**2>D))
def ocultar(vals,h):
    a=sorted(range(len(vals)),key=vals.__getitem__)
    left=s=q=start=end=0
    for j,k in enumerate(a):
        v=vals[k];s+=v;q+=v*v
        while not suficiente(j-left+1,s,q,v,h):
            z=vals[a[left]];s-=z;q-=z*z;left+=1
        if j+1-left>end-start:start,end=left,j+1
    return a[start:end]
def ref(vals,h):
    for k in range(len(vals),0,-1):
        for sub in it.combinations(vals,k):
            s=sum(sub);q=sum(v*v for v in sub);d=(k-1)*(k*q-s*s)
            if all((k*t>s and (k*t-s)**2>d) or (k*t<=s and (k*t-s)**2>=d) for t in h):return k
    return 0
def check(a,h):
    ids=ocultar(a,h);v=[a[i] for i in ids]
    assert len(v)==ref(a,h) and ref(v,h)==len(v)
def real(src):
    z=np.load(src/'certificado.npz');x=np.load(src/'potencia.npy')
    w=int(z['w']);blocks=[]
    for i,(r,s,q) in enumerate(zip(z['n'].tolist(),z['s'].tolist(),z['q'].tolist())):
        if not r:continue
        row=x[w*i:w*(i+1)]
        vals=row[row>=0].tolist()
        assert len(vals)==r and sum(vals)==s and sum(v*v for v in vals)==q
        if not suficiente(r,s,q,vals[0],H):blocks.append(vals)
    # Oráculo de IV, buscando solo dentro de cada banda.
    def previo(a):
        g=[[] for _ in range(len(H)+1)]
        for v in a:g[bisect_right(H,v)].append(v)
        best=0
        for group in sorted(g,key=len,reverse=True):
            if len(group)>best:best=max(best,ref(group,H))
        return len(a)-best
    times={};results=[]
    for name,f in [('IV',previo),('V',lambda a:len(a)-len(ocultar(a,H)))]:
        t=time.perf_counter();results.append([f(a) for a in blocks]);times[name]=time.perf_counter()-t
    assert results[0]==results[1] and sum(results[1])==11093
    return dict(ambiguos=len(blocks),minimo=sum(results[1]),segundos=times)
if __name__=='__main__':
    count=0
    for n in range(1,9):
        for a in it.combinations_with_replacement(range(6),n):
            for h in [(1,3,5),(2,4),(1,5),(0,1,2,3,4,5)]:
                check(a,h);count+=1
    rng=random.Random(23)
    for _ in range(1000):
        v=[rng.randrange(-20,21) for i in range(rng.randint(1,11))]
        check(v,sorted(rng.sample(range(-24,25),rng.randint(1,8))))
    result=dict(exhaustivos=count,aleatorios=1000,electricidad=real(Path(sys.argv[1])))
    series=np.load(Path(sys.argv[1])/'potencia.npy');a=series[series>=0].tolist()
    t=time.perf_counter();idx=ocultar(a,H)
    result['un_bloque_sintetico']=dict(n=len(a),ocultos=len(idx),segundos=time.perf_counter()-t)
    print(result);Path('ventanas.json').write_text(json.dumps(result,indent=2)+'\n')
