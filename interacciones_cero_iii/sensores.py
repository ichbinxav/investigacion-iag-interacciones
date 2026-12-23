import sys,json
import numpy as np
from pathlib import Path
src=Path(sys.argv[1])
sys.path.insert(0,str(src))
from minimo import classify,shortest
x=np.load(src/'potencia.npy');z=np.load(src/'certificado.npz')
valid=np.ones(int(z['size']),bool);valid[z['gaps']]=False
w=int(z['w']);avg=z['s']/np.maximum(z['n'],1)
def pedir(n,s,q,h,left,leer,mode):
    pending=list(range(n));seen={-1:left,n:s/n};ans=[None]*n
    while classify(len(pending),s,q,h)==2:
        sign=1 if s<len(pending)*h else -1
        def score(i):
            a=max(j for j in seen if j<i);b=min(j for j in seen if j>i)
            linear=sign*((b-i)*seen[a]+(i-a)*seen[b])/(b-a)
            spread=min(b-i,i-a)
            if mode=='II':return linear
            if mode=='bordes':return (-min(i,n-1-i),linear)
            if mode=='extremos':return (i==0 or i==n-1,linear)
            if mode=='desde_fin':return (i==n-1,linear)
            if mode=='desde_inicio':return (i==0,linear)
            if mode=='cercano':return (sign*(seen[a] if i-a<b-i else seen[b]),-spread,linear)
            if mode=='interior':return (linear,spread)
            if mode=='salto2':return linear+abs(seen[a]-seen[b])*.5
            if mode=='doble':return (abs(linear-sign*s/len(pending)),linear)
            if mode=='centro':return (spread,linear)
            if mode=='mitad':return (linear if max(i-a,b-i)<=2 else sign*(s/len(pending)))+spread*100
            if mode=='salto':return (abs(seen[a]-seen[b])*spread,linear)
            if mode=='alterno':return (spread,linear) if len(pending)%2 else (0,linear)
            if mode=='puente':
                m=len(pending);std=(max(m*q-s*s,0)**.5)/m
                return linear+std*((i-a)*(b-i)/(b-a))**.5
            raise ValueError()
        i=max(pending,key=score)
        v=leer(i);seen[i]=v;s-=v;q-=v*v;pending.remove(i);ans[i]=int(v>=h)
    for i in pending:ans[i]=classify(len(pending),s,q,h)
    return ans,n-len(pending)

def test(h):
    modes=['II','centro','mitad','salto','alterno','puente','bordes','extremos','desde_fin','desde_inicio','cercano','interior','salto2','doble']
    parts=[dict.fromkeys(modes+['opt','bloques','positivos','validos'],0) for _ in range(2)]
    cut=len(avg)//2
    for j,(n,s,q) in enumerate(zip(z['n'],z['s'],z['q'])):
        if j==cut:chosen=min(modes,key=parts[0].get)
        m=parts[int(j>=cut)]
        n,s,q=map(int,(n,s,q))
        if not n:continue
        side=classify(n,s,q,h)
        idx=j*w+np.flatnonzero(valid[j*w:(j+1)*w])
        m['validos']+=n
        outputs=[]
        if side!=2:outputs.append([side]*n)
        else:
            m['bloques']+=1
            for mode in (modes if j<cut else sorted({'II',chosen})):
                ans,c=pedir(n,s,q,h,avg[max(0,j-1)],lambda i:int(x[idx[i]]),mode)
                m[mode]+=c;outputs.append(ans)
            m['opt']+=len(shortest(x[idx].tolist(),h))
        truth=x[idx]>=h
        for ans in outputs:assert np.array_equal(ans,truth)
        m['positivos']+=int(truth.sum())
    return dict(orden=chosen,primera=parts[0],segunda={k:v for k,v in parts[1].items() if v},errores=0)
assert np.array_equal(valid,x>=0)
res={h:test(h) for h in (8000,7000,9000)}
print(res);Path('sensores.json').write_text(json.dumps(res,indent=2)+'\n')
