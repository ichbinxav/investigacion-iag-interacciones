import os,sys,time,json,hashlib,ctypes as ct
from pathlib import Path
import numpy as np
from modelo import Red
from entrada import Entrada
from empaquetar import pack
base=Path(__file__).resolve().parent
iii=base.parent/'interacciones_cero_iii'
sys.path[:0]=[str(Path(sys.argv[1]).resolve()),str(iii)]
os.chdir(sys.argv[1])
from model import Model
from formato import decode
def ptr(a):return a.ctypes.data
lib=ct.CDLL(str(base/'prioridad.so'))
lib.elegir.argtypes=[ct.c_int]+[ct.c_void_p]*9
start=time.perf_counter()
m=Model(70,'safe')
emb=Entrada(m)
red=Red(m,entrada=emb)
u,q,meta,sums,digest=decode(Path(os.environ.get('IC03',iii/'salida.ic03')).read_bytes())
assert digest=='33af236a0cdc8a027684b0e5153ee3f7a0e877cd986b7e6bd817ca19428a865a'
b,off,col,delta=pack(q);del q
st=np.zeros(2,dtype='i4')
args=[ptr(a) for a in (b,meta,sums,off,col,delta,st)]
setup=time.perf_counter()-start
mem=dict(entrada=emb.nbytes,capas=sum(a.nbytes for a in red.weights.values()),salida=sum(a.nbytes for a in (u,b,meta,sums,off,col,delta)))
r=dict(overhead_s=setup,arrays=mem,bytes=sum(mem.values()),base=m.total*4,kv=red.cache.nbytes)
for name in ['fresh','audit']:
    ids=np.load(base/(name+'.npy'))
    out=[];counts=np.zeros(2,'i8')
    start=time.perf_counter()
    for seq in ids:
        for i in range(16):x=red.step(seq[i],i)
        for t in range(32):
            y=lib.elegir(len(b),ptr(u),ptr(x),*args);counts+=st;out.append(y)
            if t<31:x=red.step(y,16+t)
    elapsed=time.perf_counter()-start
    h=hashlib.sha256(np.array(out).tobytes()).hexdigest()
    assert h==json.loads((base/'recorrido.json').read_text())[name]['directa']['huella']
    r[name]=dict(segundos=elapsed,huella=h,tokens=len(out),refinamientos=counts.tolist())
for i,w in m.stream('gpt_neox.embed_in.weight'):
    assert np.stack([emb[i+j] for j in range(len(w))]).tobytes()==w.tobytes()
print(r)
(base/'integrado.json').write_text(json.dumps(r,indent=2)+'\n')
