"""Cronometra el recorrido completo por separado sin depender del decodificador FP32."""
import sys,os,time,hashlib,ctypes as ct,json
from pathlib import Path
import numpy as np
from formato import decode
root=Path.cwd()
os.chdir(sys.argv[1]);sys.path.insert(0,str(Path.cwd()))
from model import Model
X=np.ascontiguousarray(np.vstack([np.load(f+'.npy') for f in ('devStates','70teacher')]),dtype='f')
assert np.isfinite(X).all() and abs(X).max()<256
P=ct.c_void_p
p=lambda a:a.ctypes.data
def run(which):
    lib=ct.CDLL(str(root/(which+'.so')))
    lib.select3.argtypes=[ct.c_int]+[P]*6;lib.full.argtypes=[ct.c_int,P,P]
    start=time.perf_counter()
    if which=='kernel':
        m=Model(70,'safe')
        W=np.ascontiguousarray(np.vstack([w for _,w in m.stream('embed_out.weight')]),dtype='f')
        def ask(x):return lib.full(len(W),p(W),p(x))
    else:
        u,q,meta,sums,digest=decode((root/'salida.ic03').read_bytes())
        assert digest=='33af236a0cdc8a027684b0e5153ee3f7a0e877cd986b7e6bd817ca19428a865a'
        stats=np.zeros(2,dtype='i4')
        def ask(x):return lib.select3(len(q),p(u),p(x),p(q),p(meta),p(sums),p(stats))
    ready=time.perf_counter()
    y=[ask(x) for x in X]
    end=time.perf_counter()
    extra=np.vstack((np.zeros((1,512)),np.random.default_rng(23).normal(size=(127,512)))).astype('f')
    stress=[ask(x) for x in extra]
    return (y,stress),dict(preparar=ready-start,evaluar=end-ready,total=end-start)
data={}
for name in ['kernel','compact','preciso']:
    y,stats=run(name)
    if name=='kernel':gold=y
    assert y==gold
    data[name]=stats
print(data)
(root/'neto.json').write_text(json.dumps(data,indent=2)+'\n')
