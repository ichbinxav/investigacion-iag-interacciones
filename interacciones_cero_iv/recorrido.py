"""Recorrido separado, con preparación. No carga la otra cabeza en el mismo camino."""
from pathlib import Path
import numpy as np,sys,os,json,time,ctypes as ct,hashlib
from modelo import Red
base=Path(__file__).resolve().parent
sys.path[:0]=[str(Path(sys.argv[1]).resolve()),str(base.parent/'interacciones_cero_iii')]
os.chdir(sys.argv[1])
from model import Model
from formato import decode
def ptr(a):return a.ctypes.data
def pack(q):
    from empaquetar import pack
    return pack(q)
def run(method,ids):
    start=time.perf_counter()
    m=Model(70,'safe')
    red=Red(m)
    kernel=ct.CDLL(str(base/('prioridad.so' if method=='prioridad' else 'cascada.so')))
    P=ct.c_void_p
    if method=='directa':
        W=np.ascontiguousarray(np.vstack([w for _,w in m.stream('embed_out.weight')]),dtype='f')
        kernel.directo.argtypes=[ct.c_int,P,P]
        def ask(x):return kernel.directo(len(W),ptr(W),ptr(x))
    else:
        u,q,meta,sums,h=decode(Path(os.environ.get('IC03',base.parent/'interacciones_cero_iii/salida.ic03')).read_bytes())
        assert h=='33af236a0cdc8a027684b0e5153ee3f7a0e877cd986b7e6bd817ca19428a865a'
        b,off,col,delta=pack(q);del q
        st=np.zeros(2,dtype='i4')
        args=[ptr(a) for a in (b,meta,sums,off,col,delta,st)]
        kernel.elegir.argtypes=[ct.c_int]+[P]*9
        def ask(x):return kernel.elegir(len(b),ptr(u),ptr(x),*args)
    m.file.close()
    ready=time.perf_counter()
    seq=[]
    for p in ids:
        for i in range(16):x=red.step(p[i],i)
        for t in range(32):
            y=ask(x);seq.append(y)
            if t<31:x=red.step(y,16+t)
    end=time.perf_counter()
    return seq,dict(carga=ready-start,generar=end-ready,total=end-start,huella=hashlib.sha256(np.array(seq).tobytes()).hexdigest())
import gc
res={}
for f in ['fresh','audit']:
    ids=np.load(base/(f+'.npy'));res[f]={}
    for method in (['directa','cascada','prioridad'] if f=='fresh' else ['prioridad','cascada','directa']):
        gc.collect()
        seq,t=run(method,ids)
        res[f][method]=t
        print(f,method,t,flush=True)
    assert len({v['huella'] for v in res[f].values()})==1
(base/'recorrido.json').write_text(json.dumps(res,indent=2)+'\n')
