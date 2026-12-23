"""Verificación sobre la cabeza completa de la referencia safe de WeightLab 7."""
import numpy as np
import sys,os,zlib,hashlib,time,json
from pathlib import Path

def resolver(lo,hi,leer):
    # Desempate determinista por menor índice.
    lo=lo.copy();hi=hi.copy()
    k=0
    while True:
        j=int(np.argmax(lo))
        old=hi[j];hi[j]=-np.inf
        rival=int(np.argmax(hi))
        hi[j]=old
        if (lo[j],-j)>=(hi[rival],-rival):return j,k
        # Si el líder por cota superior ya está resuelto, refinar el rival.
        i=int(np.argmax(hi))
        if hi[i]==lo[i]:i=rival
        v=leer(i)
        if not lo[i]<=v<=hi[i]:raise ArithmeticError()
        lo[i]=hi[i]=v;k+=1

def prueba(W,X):
    # Valores binary32 convertidos exactamente a binary64.
    assert W.shape==(50304,512) and X.shape[1]==512
    assert np.isfinite(W).all() and np.isfinite(X).all()
    assert abs(W).max()<256 and abs(X).max()<256
    scale=np.max(np.abs(W),axis=1).astype('d')/127
    scale[scale==0]=1.
    codes=np.rint(W/scale[:,None]).astype('i1')
    proxy=codes*scale[:,None]
    radius=np.linalg.norm(W-proxy,axis=1)
    errors=base=queries=direct=worst=minimum=optimal=0
    exact=W.astype('d')
    for start in range(0,len(X),32):
        batch=X[start:start+32].astype('d')
        # Mantener una envolvente conservadora también para el redondeo.
        approx=batch@proxy.T
        truth=batch@exact.T
        for x,z,gold in zip(batch,approx,truth):
            margin=np.linalg.norm(x)*radius+1e-4
            i,n=resolver(z-margin,z+margin,lambda j:x@W[j].astype('d'))
            queries+=n;worst=max(n,worst);direct+=n==0
            # Auditoría posterior. La referencia usa el mismo producto por fila
            # para los candidatos cercanos a un empate numérico.
            close=np.flatnonzero(gold>=gold.max()-1e-4)
            for j in close:gold[j]=x@W[j].astype('d')
            assert np.all(abs(gold-z)<=margin)
            # Mínimo a posteriori en el modelo de intervalos independientes.
            g=int(gold.argmax())
            u=z+margin;l=z-margin
            rivals=np.arange(len(z))!=g
            earlier=np.arange(len(z))<g
            def needed(values,threshold):
                return int(np.count_nonzero(rivals&((values>threshold)|((values==threshold)&earlier))))
            best=1+needed(u,gold[g])
            if not needed(gold,l[g]):best=min(best,needed(u,l[g]))
            assert n>=best
            minimum+=best;optimal+=int(n==best)
            errors+=int(g!=i);base+=int(z.argmax()!=g)
    assert errors==0
    return dict(estados=len(X),filas=len(W),columnas=W.shape[1],sin_refinar=int(direct),
                minimo_intervalos=minimum,casos_optimos=optimal,refinamientos=queries,maximo=worst,errores_proxy=base,errores_finales=errors,
                evaluaciones_proxy=len(W)*len(X),bytes_proxy=codes.nbytes+scale.nbytes+radius.nbytes)
if __name__=='__main__':
    dest=Path.cwd()
    os.chdir(sys.argv[1]);sys.path.insert(0,str(Path.cwd()))
    from model import Model
    m=Model(70,'safe')
    W=np.vstack([w for i,w in m.stream('embed_out.weight')]).astype('f')
    raw=W.tobytes()
    # Compresión reversible por planos de bytes. Incluye la forma y el formato.
    blob=b'IC02'+np.array(W.shape,dtype='<u4').tobytes()+zlib.compress(W.astype('<f4').view('u1').reshape(-1,4).T.tobytes(),6)
    back=np.frombuffer(zlib.decompress(blob[12:]),dtype='u1').reshape(4,-1).T.copy().view('<f4').reshape(tuple(np.frombuffer(blob[4:12],'<u4')))
    assert back.tobytes()==raw
    result=dict(bytes_fp32=len(raw),bytes_sin_perdida=len(blob),bytes_bloques_WL7=sum(n for i,sh,o,n in m.idx['embed_out.weight']),
        hash_matriz=hashlib.sha256(raw).hexdigest())
    del back,blob,raw
    for p in ['devStates','70teacher']:
        result[p]=prueba(W,np.load(p+'.npy'))
    (dest/'pesos.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)
