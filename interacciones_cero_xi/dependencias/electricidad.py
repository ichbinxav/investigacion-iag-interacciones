"""Reproducir alarmas binarias a partir de OR solapados y lecturas individuales."""
import io,json,time,zipfile,sys
from pathlib import Path
import numpy as np
from capas import preparar,ejecutar,brecha


def ultima(y):
    # Estado = 2 * OR(grupo anterior) + OR(prefijo de este grupo).
    def transicion(s,b):
        nuevo=(s&1)|b
        return 2*nuevo if y is None or (s>>1)|nuevo==y else -1
    return tuple(tuple(transicion(s,b) for b in (0,1)) for s in range(4))


def compilar(resumen):
    continuar=tuple((s,s|1) for s in range(4))
    cierre=(ultima(0),ultima(1))
    tablas=[continuar]*3+[ultima(None)]
    for bit in resumen:
        tablas.extend((continuar,continuar,continuar,cierre[bit]))
    return tablas


def auditar(x,resumen):
    # Alternativa independiente. Reconstrucción mínima específica para OR.
    f=x.reshape(-1,4)
    fijas=np.zeros(len(f),bool)
    fijas[:-1]|=~resumen
    fijas[1:]|=~resumen
    num=f.sum(1)
    unico=num[:-1]+num[1:]==1
    solo=np.zeros(len(f),bool)
    solo[:-1]|=unico;solo[1:]|=unico
    return int(x.size-4*fijas.sum()-np.sum(solo&(num==1)))


if __name__=='__main__':
    ruta=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[2]/'archivo_historico/originales/Interacciones_IX.zip'
    with zipfile.ZipFile(ruta) as z:
        a=np.load(io.BytesIO(z.read('potencia.npy')))
    x=a[a>=0]>=3000
    assert len(x)==2049280
    g=x.reshape(-1,4).any(1)
    h=g[:-1]|g[1:]
    entrada=x.astype('u1').tobytes()
    t=time.perf_counter()
    tablas=compilar(h.astype('u1').tobytes())
    ok=preparar(tablas,range(4));t1=time.perf_counter()
    reconstruida,c=ejecutar(tablas,ok,entrada.__getitem__);t2=time.perf_counter()
    assert reconstruida==entrada
    d=brecha(tablas,ok,reconstruida);t3=time.perf_counter()
    assert c-d==auditar(x,h)
    gmax=brecha(tablas,ok);t4=time.perf_counter()
    assert d<=gmax
    res=dict(n=len(x),positivas=int(x.sum()),bits_resumen=len(h),consultas=c,
             minimo=c-d,exceso=d,exceso_maximo_prefijo=gmax,bits_sin_protocolo=len(h)+c,
             segundos=dict(preparar=t1-t,consultar=t2-t1,minimo=t3-t2,garantia=t4-t3))
    print(res)
    Path(__file__).with_name('electricidad.json').write_text(json.dumps(res,indent=2)+'\n')
