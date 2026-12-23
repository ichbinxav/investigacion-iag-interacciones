"""Conjunto de k máximos, solo consultas de puntos. Las claves ya resuelven empates."""
import itertools as it,json,sys
from pathlib import Path
import numpy as np
import matplotlib
def choose(lo,hi,k,ask):
    n=len(lo)
    assert 0<k<n
    if k>n-k:
        s,q=choose([-v for v in hi],[-v for v in lo],n-k,lambda i:-ask(i))
        return set(range(n))-s,q
    # Retirar las posiciones con pertenencia decidida sin medir.
    lower=sorted(lo,reverse=True)[k-1]
    upper=sorted(hi,reverse=True)[k]
    fixed={i for i in range(n) if lo[i]>upper}
    free=[i for i in range(n) if i not in fixed and hi[i]>=lower]
    if len(fixed)==k:return fixed,0
    if len(free)==k-len(fixed):return fixed|set(free),0
    if len(free)<n:
        sub,c=choose([lo[i] for i in free],[hi[i] for i in free],k-len(fixed),lambda j:ask(free[j]))
        return fixed|{free[i] for i in sub},c
    lo=list(lo);hi=list(hi);q=0
    queue=iter(sorted((i for i in range(n) if lo[i]!=hi[i]),key=hi.__getitem__,reverse=True))
    while True:
        winners=sorted(range(n),key=lo.__getitem__,reverse=True)[:k]
        cutoff=lo[winners[-1]]
        picked=set(winners)
        if all(i in picked or u<cutoff for i,u in enumerate(hi)):return picked,q
        i=next(queue);v=ask(i);assert lo[i]<=v<=hi[i]
        lo[i]=hi[i]=v;q+=1

def cert(lo,hi,v,k):
    win=sorted(range(len(v)),key=v.__getitem__,reverse=True)
    a,b=win[:k],win[k:]
    floor,ceil=v[a[-1]],v[b[0]]
    return min(sum(lo[i]<t for i in a)+sum(hi[i]>=t for i in b)
               for t in [floor]+[lo[i] for i in a if ceil<lo[i]<=floor])
def check(l,h,v,k,brute=False):
    a,q=choose(l,h,k,v.__getitem__)
    assert a==set(sorted(range(len(v)),key=v.__getitem__,reverse=True)[:k])
    c=cert(l,h,v,k)
    if brute:
        b=set(range(len(v)))-a
        def ok(t):
            return min(v[i] if i in t else l[i] for i in a)>max(v[i] if i in t else h[i] for i in b)
        assert c==next(j for j in range(len(v)+1) if any(ok(t) for t in it.combinations(range(len(v)),j)))
    assert c<=q<=c+min(k,len(v)-k)
    return c,q
def keys(a):return [int(x)*len(a)-i for i,x in enumerate(a)]
def controls():
    counts=[0,0,0]
    for arr in it.product(it.combinations_with_replacement(range(3),3),repeat=4):
        l,v,h=map(keys,zip(*arr))
        for k in (1,2,3):
            c,q=check(l,h,v,k,True);counts[q-c]+=1
    return counts
def benchmark(a,step,n,k):
    pairs=[]
    for j in range(0,len(a)-n+1,n):
        v=a[j:j+n].astype('i8');l=(v//step)*step
        pairs.append(check(keys(l),keys(l+step-1),keys(v),k))
    c,q=np.array(pairs).T
    return dict(n=n,k=k,resolucion=step,registros=len(pairs)*n,bloques=len(pairs),consultas=int(q.sum()),
                minimo=int(c.sum()),optimos=int(sum(c==q)),exceso_maximo=int(max(q-c)),errores=0)
if __name__=='__main__':
    a=np.load(Path(sys.argv[1])/'estaciones.npz')
    r={'controles':controls()}
    for name in a.files:r[name]=benchmark(a[name][:,3],10,144,5)
    elev=np.load(Path(matplotlib.get_data_path())/'sample_data/jacksboro_fault_dem.npz')['elevation']
    r['jacksboro']=benchmark(elev.ravel(),10,256,8)
    from PIL import Image
    image=np.asarray(Image.open(Path(matplotlib.get_data_path())/'sample_data/grace_hopper.jpg').convert('L'))
    r['foto']=benchmark(image.ravel(),16,256,8)
    print(r);Path('topk.json').write_text(json.dumps(r,indent=2)+'\n')
