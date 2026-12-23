import os,sys,json,time,ctypes as ct,hashlib
import numpy as np
from pathlib import Path
from modelo import Red
base=Path(__file__).resolve().parent
iii=base.parent/'interacciones_cero_iii'
sys.path[:0]=[str(Path(sys.argv[1]).resolve()),str(iii)]
os.chdir(sys.argv[1])
from model import Model
from formato import decode
lib=ct.CDLL(str(base/'cascada.so'))
old=ct.CDLL(str(base/'compact.so'))
P=ct.c_void_p
lib.directo.argtypes=[ct.c_int,P,P]
lib.elegir.argtypes=[ct.c_int]+[P]*9
old.select3.argtypes=[ct.c_int]+[P]*6
def ptr(a):return a.ctypes.data
from empaquetar import pack
t=time.perf_counter()
m=Model(70,'safe');red=Red(m)
shared=time.perf_counter()-t
t=time.perf_counter()
W=np.ascontiguousarray(np.vstack([w for _,w in m.stream('embed_out.weight')]),dtype='f')
direct_load=time.perf_counter()-t
t=time.perf_counter()
u,q,meta,sums,digest=decode(Path(os.environ.get('IC03',iii/'salida.ic03')).read_bytes())
old_load=time.perf_counter()-t
assert digest==hashlib.sha256(W.tobytes()).hexdigest()
t=time.perf_counter()
b,off,col,delta=pack(q)
packing=time.perf_counter()-t
n=len(q);st=np.zeros(2,dtype='i4')
args=[ptr(a) for a in (b,meta,sums,off,col,delta,st)]
def directa(x):return lib.directo(n,ptr(W),ptr(x))
def blas(x):return int(np.argmax(W@x))
def tres(x):return old.select3(n,ptr(u),ptr(x),ptr(q),ptr(meta),ptr(sums),ptr(st))
def cuatro(x):return lib.elegir(n,ptr(u),ptr(x),*args)
def generate(ids,func,steps=32,prefix=16):
    seq=[]
    for prompt in ids:
        for i in range(prefix):h=red.step(prompt[i],i)
        for i in range(steps):
            token=func(h);seq.append(token)
            if i+1<steps:h=red.step(token,prefix+i)
    return np.array(seq)
def peers(a):
    count=exact=err=bl=0
    for v in a:
        x=np.ascontiguousarray(v,'f')
        assert x.shape==(512,) and np.isfinite(x).all() and abs(x).max()<256
        ref=directa(x)
        pred=cuatro(x)
        count+=int(st[0]);exact+=int(st[1])
        err+=int(ref!=pred);bl+=int(ref!=blas(x))
    return dict(n=len(a),segunda=count,exactas=exact,errores=err,blas=bl)
if __name__=='__main__':
    data=dict(carga_comun_s=shared,carga_directa_s=direct_load,carga_III_s=old_load,empaquetar_s=packing,
        bytes_IV=sum(a.nbytes for a in (b,off,col,delta,u,sums,meta)),bytes_III=sum(a.nbytes for a in (u,q,sums,meta)),excepciones=len(col))
    ids=np.load(base/'audit.npy')
    for f in [cuatro,directa,tres,blas]:generate(ids[:1],f,4)
    funcs=[directa,tres,cuatro,blas];times={f.__name__:[] for f in funcs};errs={}
    for r in range(4):
        for f in funcs[r:]+funcs[:r]:
            start=time.perf_counter()
            out=generate(ids,f)
            times[f.__name__].append(time.perf_counter()-start)
            if r==0 and f==directa:gold=out
            errs[f.__name__]=max(errs.get(f.__name__,0),int(np.sum(out!=gold)))
            print(r,f.__name__,times[f.__name__][-1],errs[f.__name__],flush=True)
        data.update(tiempos_s=times,discrepancias=errs,tokens=len(gold),huella=hashlib.sha256(gold.tobytes()).hexdigest())
        (base/'generacion.json').write_text(json.dumps(data,indent=2)+'\n')
    assert errs['cuatro']==errs['tres']==0
    cases=np.vstack([np.load('devStates.npy'),np.load('70teacher.npy')])
    data['historico']=peers(cases)
    data['estres']=peers(np.vstack([np.zeros((1,512)),np.random.default_rng(42).standard_normal((100,512))]))
    assert data['historico']['errores']==data['estres']['errores']==0
    (base/'generacion.json').write_text(json.dumps(data,indent=2)+'\n')
