import numpy as np
from pathlib import Path
import sys,json
from sklearn.datasets import load_digits

def imagenes():
    X,y=load_digits(return_X_y=True)
    X=X.astype('i8')
    # Diez plantillas enteras fijadas con los primeros 1200 ejemplos.
    P=np.stack([np.rint(X[:1200][y[:1200]==j].mean(0)).astype('i8') for j in range(10)])
    # Maximizar 2 p.x - p.p. Cada píxel es un entero de 0 a 16.
    a=2*(P[:,None,:]-P[None,:,:])
    lower=np.minimum(0,16*a)
    order=np.argsort(-np.ptp(P,axis=0),kind='stable')
    def decidir(leer):
        scores=-(P*P).sum(1)
        rem=lower.sum(2)
        for k in range(65):
            gap=scores[:,None]-scores[None,:]+rem
            ok=np.all(gap>=(np.arange(10)[:,None]>np.arange(10)[None,:]),axis=1)
            if ok.any():return int(ok.argmax()),k
            i=order[k];scores+=2*P[:,i]*leer(i);rem-=lower[:,:,i]
        raise AssertionError()
    def validar(Z,labels=None):
        out=[decidir(x.__getitem__) for x in Z]
        h,k=np.array(out).T
        gold=(2*Z@P.T-(P*P).sum(1)).argmax(1)
        assert np.array_equal(h,gold)
        return dict(n=len(Z),lecturas=int(k.sum()),posibles=Z.size,maximo=int(k.max()),
            errores_extra=int((h!=gold).sum()),errores_clasificador=None if labels is None else int((gold!=labels).sum()))
    return dict(reserva=validar(X[1200:],y[1200:]),
                ruido=validar(np.random.default_rng(23).integers(0,17,(1000,64))))

def sensores(path):
    sys.path.insert(0,str(path.resolve()))
    from minimo import shortest,classify
    x=np.load(path/'potencia.npy')
    z=np.load(path/'certificado.npz')
    valid=np.ones(int(z['size']),bool);valid[z['gaps']]=False
    assert np.array_equal(valid,x>=0)
    w=int(z['w']);mean=z['s']/np.maximum(z['n'],1)
    def resolver(n,s,q,h,left,right,leer,adapt):
        r=list(range(n));values={-1:left,n:right};ans=[None]*n
        while classify(len(r),s,q,h)==2:
            if adapt:
                # Si buscamos una excepción alta, empezar junto al vecino alto.
                sign=1 if s<len(r)*h else -1
                def prioridad(i):
                    a=max(j for j in values if j<i);b=min(j for j in values if j>i)
                    return sign*((b-i)*values[a]+(i-a)*values[b])/(b-a)
                i=max(r,key=prioridad)
            else:i=r[0]
            v=leer(i);values[i]=v;s-=v;q-=v*v;r.remove(i);ans[i]=int(v>=h)
        for i in r:ans[i]=classify(len(r),s,q,h)
        return ans,n-len(r)
    result={}
    for h in (8000,9000,7000):
        base=adapt=causal=retro=extra=amb=pos=0
        for j,(n,s,q) in enumerate(zip(z['n'],z['s'],z['q'])):
            n,s,q=map(int,(n,s,q))
            if n==0:continue
            ids=j*w+np.flatnonzero(valid[j*w:(j+1)*w])
            side=classify(n,s,q,h)
            if side==2:
                amb+=1
                params=(n,s,q,h,mean[max(0,j-1)],mean[min(j+1,len(mean)-1)],lambda i:int(x[ids[i]]))
                old,count=resolver(*params,False);base+=count
                ans,count=resolver(*params,True);adapt+=count
                causal_params=(*params[:5],s/n,params[-1])
                online,count=resolver(*causal_params,True);causal+=count
                assert old==ans==online
                retro+=len(shortest(x[ids].tolist(),h))
            else:ans=[side]*n
            truth=x[ids]>=h
            extra+=int(np.sum(ans!=truth));pos+=int(truth.sum())
        assert extra==0
        result[h]=dict(ambiguos=amb,positivos=pos,secuencial=base,vecinos=adapt,solo_pasado_y_bloque=causal,retrospectivo=retro,errores=extra)
    return result
if __name__=='__main__':
    r=dict(imagenes=imagenes(),sensores=sensores(Path(sys.argv[1])))
    print(r);Path('datos.json').write_text(json.dumps(r,indent=2)+'\n')
