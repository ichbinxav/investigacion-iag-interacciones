from motor import resolver,product
from sklearn.datasets import load_digits,load_sample_images
import numpy as np
from pathlib import Path
import matplotlib

def ensayo(t,x,f=0,flip=-1):
    pos=0
    def read(a):
        nonlocal pos
        b=any(x[slice(*a)]) if isinstance(a,tuple) else x[a]
        pos+=1
        return int(b)^(pos-1==flip)
    r=resolver(t,read,f)
    if 'or' in t: y=tuple(x)
    elif 'tabla' in t:y=t['salidas'][t['tabla'].index(x)]
    else:y=tuple(int(sum(int(x[i]) for i in g)>=k) for g,k in t['umbrales'])
    assert y==r['salida'] and pos==len(r['registro'])
    return r

def check():
    count=0
    for t in [dict(n=3,umbrales=[((0,1),1),((1,2),1)]),
              {'n':4,'or':lambda a:1 if a[1]-a[0]<=2 else 4},
              dict(n=5,umbrales=[(range(5),3)],costes=[4,2,1,7,3]),
              dict(n=7,umbrales=[(range(j,j+4),2) for j in range(4)])]:
        X=list(product((0,1),repeat=t['n']))
        for x in X:
            clean=ensayo(t,x,1)
            for i in range(-1,len(clean['registro'])):
                r=ensayo(t,x,1,i)
                for z in X:
                    if sum(int(any(z[slice(*a)]) if isinstance(a,tuple) else z[a])!=b for a,b in r['registro'])<=1:
                        truth=z if 'or' in t else tuple(int(sum(z[j] for j in g)>=k) for g,k in t['umbrales'])
                        assert truth==r['salida']
                count+=1
    print('registros verificados',count)
    for n in (1,2,3):
        X=list(product((0,1),repeat=n))
        ok=0
        for y in product((0,1),repeat=len(X)):
            t=dict(n=n,tabla=X,salidas=y)
            R=[ensayo(t,x) for x in X]
            ok+=R[0]['limite']==0
        print('minimo simultaneo',n,ok)
    for n in range(1,8):
        for k in range(1,n+1):
            t=dict(n=n,umbrales=[(range(n),k)],costes=[1+(j*7)%11 for j in range(n)])
            worst=0
            for x in product((0,1),repeat=n):
                r=ensayo(t,x)
                v=r['salida'][0]
                cert=sum(sorted(c for c,b in zip(t['costes'],x) if b==v)[:k if v else n-k+1])
                worst=max(worst,r['coste']-cert)
            assert worst==r['limite']
    print('umbrales ponderados',28)

def datos():
    z=np.load(Path(matplotlib.get_data_path())/'sample_data/jacksboro_fault_dem.npz')['elevation']
    yield 'relieve',abs(np.diff(z.astype(float),axis=1))>5
    for name,x in zip(['china','flower'],load_sample_images().images):
        yield name,x.astype(int).sum(axis=2)>=384
    yield 'digits',load_digits().data>=8

if __name__=='__main__':
    check()
    for name,A in datos():
        n=A.shape[1]
        t=dict(n=n,umbrales=[(range(j,j+16),8) for j in range(n-15)])
        u=dict(n=n,umbrales=[(range(n),n//2+1)],costes=[1+(j*7)%11 for j in range(n)])
        q=c=rob=clean=0
        for x in A:
            q+=ensayo(t,x)['coste']
            c+=ensayo(u,x)['coste']
            rob+=ensayo(t,x,1,0)['coste']
            clean+=ensayo(t,x,1)['coste']
        assert clean==2*q
        print(name,A.size,len(A)*(n-15),q,c,rob,clean)
    bits=(load_digits().data>=8).ravel()
    rules=[(range(j+i,j+i+4),2) for j in range(0,len(bits),6) for i in range(3)]
    r=ensayo(dict(n=len(bits),umbrales=rules),bits)
    assert r['limite']==2*(len(bits)//6)
    print('componentes',len(bits)//6,len(rules),r['coste'],r['limite'])
