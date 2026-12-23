from lxvii import umbral,ventanas,limite
import numpy as np
from sklearn.datasets import load_sample_images, load_digits
import matplotlib
from collections import deque
from time import perf_counter

def fuentes():
    with np.load(matplotlib.get_data_path()+'/sample_data/jacksboro_fault_dem.npz') as data:
        yield 'relieve',abs(np.diff(data['elevation'].astype(float),axis=1))>5
    for name,x in zip(['china','flower'],load_sample_images().images):
        yield name,x.astype(int).sum(axis=2)>=384
    yield 'digits',load_digits().images.reshape(-1,64)>=8

def certificado(x,y,w,k):
    libres=[deque(),deque()]
    usados=[deque(),deque()]
    total=0
    for j,b in enumerate(x):
        libres[int(b)].append(j)
        for q in libres+usados:
            while q and q[0]<=j-w:q.popleft()
        if j<w-1:continue
        v=int(y[j-w+1])
        need=k if v else w-k+1
        while len(usados[v])<need:
            usados[v].append(libres[v].pop())
            total+=1
        # Al añadir varios testigos simultáneos se restaura el orden.
        if len(usados[v])>1: usados[v]=deque(sorted(usados[v]))
    return total

def run(x,w,k):
    seen=set()
    def read(i):
        assert i not in seen and 0<=i<len(x)
        seen.add(i)
        return x[i]
    out=list(ventanas(len(x),w,k,read))
    assert out[-1][1]==len(seen)
    return [v for v,q in out],len(seen)

def medida(name,a):
    n=len(a[0])
    w,k=16,8
    t=perf_counter()
    Q=C=M=W=U=H=B=0
    cost=[1+(i*7)%11 for i in range(n)]
    h=n//2+1
    bound=sum(sorted(cost)[-1-max(n-h,h-1):-1])
    for x in a:
        ref=np.convolve(x.astype(int),np.ones(w,dtype=int),'valid')>=k
        y,q=run(x,w,k)
        yr,m=run(x[::-1],w,k)
        assert np.array_equal(y,ref) and np.array_equal(yr[::-1],ref)
        c=certificado(x,ref,w,k)
        assert c<=min(q,m) and max(q,m)<=c+limite(n,w,k)
        Q+=q
        C+=c
        M+=m
        seen=[]
        def read(i):
            seen.append(i)
            return x[i]
        v,cert=umbral(cost,h,read)
        assert v==int(sum(map(int,x))>=h) and len(set(seen))==len(seen)
        need=h if v else n-h+1
        assert len(cert)==need and all(x[i]==v for i in cert)
        opt=sum(sorted(cost[i] for i in range(n) if x[i]==v)[:need])
        paid=sum(cost[i] for i in seen)
        assert opt==sum(cost[i] for i in cert) and 0<=paid-opt<=bound
        W+=paid
        U+=opt
        B+=len(seen)
        counts=[0,0]
        for j,b in enumerate(x):
            H+=cost[j]
            counts[int(b)]+=1
            if counts[1]>=h or counts[0]>=n-h+1:break
    print(name,a.size,len(a)*(n-w+1),Q,C,M,len(a),B,W,U,H,round(perf_counter()-t,3),sep=',')
if __name__=='__main__':
    print('fuente,bits,ventanas,lecturas,certificado,reflejo,filas,consultas_umbral,coste_umbral,cert_umbral,coste_natural,segundos_banco')
    for name,a in fuentes(): medida(name,a)
