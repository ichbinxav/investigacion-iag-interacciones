"""Mismo recorrido, mismas secuencias, sin solapar las mediciones."""
import sys,os,ctypes as ct,json,time,gc,hashlib
import numpy as np
from pathlib import Path
base=Path(__file__).resolve().parent
iv=base.parent/'interacciones_cero_iv';iii=base.parent/'interacciones_cero_iii'
sys.path[:0]=[str(Path(sys.argv[1]).resolve()),str(iv),str(iii)]
os.chdir(sys.argv[1])
from model import Model
from modelo import Red
from formato import decode
from entrada import Entrada
from empaquetar import pack
from capas import reducir
lib=ct.CDLL(str(base/'prioridad.so'))
lib.elegir.argtypes=[ct.c_int]+[ct.c_void_p]*9
lib.directo.argtypes=[ct.c_int,ct.c_void_p,ct.c_void_p]
def ptr(x):return x.ctypes.data
def recorrido(version,ids):
    start=time.perf_counter()
    m=Model(70,'safe')
    red=Red(m,entrada=Entrada(m) if version!='directa' else None)
    if version=='V':reducir(red)
    if version=='directa':
        W=np.vstack([w for _,w in m.stream('embed_out.weight')])
        def ask(x):return lib.directo(len(W),ptr(W),ptr(x))
    else:
        u,q,meta,sums,h=decode(Path(os.environ.get('IC03',iii/'salida.ic03')).read_bytes())
        assert h=='33af236a0cdc8a027684b0e5153ee3f7a0e877cd986b7e6bd817ca19428a865a'
        b,off,col,delta=pack(q);del q
        st=np.zeros(2,dtype='i4')
        args=[ptr(a) for a in (b,meta,sums,off,col,delta,st)]
        def ask(x):return lib.elegir(len(b),ptr(u),ptr(x),*args)
    m.file.close()
    ready=time.perf_counter();out=[];hidden=[]
    for p in ids:
        for i in range(16):x=red.step(p[i],i)
        for t in range(32):
            y=ask(x);out.append(y);hidden.append(x)
            if t<31:x=red.step(y,16+t)
    end=time.perf_counter()
    return dict(carga=ready-start,generar=end-ready,total=end-start,huella=hashlib.sha256(np.array(out).tobytes()).hexdigest(),
                estados=hashlib.sha256(np.stack(hidden).tobytes()).hexdigest())
res={}
for f,order in [('fresh',['directa','IV','V']),('audit',['V','IV','directa'])]:
    ids=np.load(iv/(f+'.npy'));res[f]={}
    for v in order:
        gc.collect()
        r=recorrido(v,ids);res[f][v]=r
        print(f,v,r,flush=True)
    assert len({d['huella'] for d in res[f].values()})==1
    assert len({d['estados'] for d in res[f].values()})==1
    (base/'comparativa.json').write_text(json.dumps(res,indent=2)+'\n')
