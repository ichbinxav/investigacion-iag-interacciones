import os,sys,time,json,hashlib,ctypes as ct
from pathlib import Path
import numpy as np
base=Path(__file__).resolve().parent
iv=base.parent/'interacciones_cero_iv';iii=base.parent/'interacciones_cero_iii'
sys.path[:0]=[str(Path(sys.argv[1]).resolve()),str(iv),str(iii)]
os.chdir(sys.argv[1])
from model import Model
from modelo import Red
from entrada import Entrada
from empaquetar import pack
from formato import decode
from capas import reducir
lib=ct.CDLL(str(base/'prioridad.so'));lib.elegir.argtypes=[ct.c_int]+[ct.c_void_p]*9
def ptr(a):return a.ctypes.data
start=time.perf_counter()
m=Model(70,'safe')
red=Red(m,entrada=Entrada(m))
layers=reducir(red)
assert len(layers)==24
u,q,meta,sums,digest=decode(Path(os.environ.get('IC03',iii/'salida.ic03')).read_bytes())
assert digest=='33af236a0cdc8a027684b0e5153ee3f7a0e877cd986b7e6bd817ca19428a865a'
b,off,col,delta=pack(q);del q
st=np.zeros(2,dtype='i4')
args=[ptr(a) for a in (b,meta,sums,off,col,delta,st)]
setup=time.perf_counter()-start
mem=dict(entrada=red.emb.nbytes,capas=sum(a.nbytes for a in red.weights.values()),salida=sum(a.nbytes for a in (u,b,meta,sums,off,col,delta)))
r=dict(overhead_s=setup,arrays=mem,bytes=sum(mem.values()),base=m.total*4,kv=red.cache.nbytes,matrices=layers)
print(mem,flush=True)
for name in ['fresh','audit']:
    ids=np.load(iv/(name+'.npy'))
    out=[];counts=np.zeros(2,'i8')
    start=time.perf_counter()
    for seq in ids:
        for i in range(16):x=red.step(seq[i],i)
        for t in range(32):
            y=lib.elegir(len(b),ptr(u),ptr(x),*args);counts+=st;out.append(y)
            if t<31:x=red.step(y,16+t)
    elapsed=time.perf_counter()-start
    h=hashlib.sha256(np.array(out).tobytes()).hexdigest()
    ok=h==json.loads((iv/'recorrido.json').read_text())[name]['directa']['huella']
    assert ok
    r[name]=dict(segundos=elapsed,huella=h,igual=ok,tokens=len(out),refinamientos=counts.tolist())
    print(name,r[name],flush=True)
    (base/'integrado.json').write_text(json.dumps(r,indent=2)+'\n')
