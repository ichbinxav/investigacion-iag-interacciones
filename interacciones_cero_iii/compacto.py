import os,sys,ctypes as ct,time,json
from pathlib import Path
import numpy as np
root=Path.cwd()
lib=ct.CDLL(str(root/'compact.so'))
P=ct.c_void_p
lib.select3.argtypes=[ct.c_int]+[P]*6
lib.full.argtypes=[ct.c_int,P,P]
os.chdir(sys.argv[1]);sys.path.insert(0,str(Path.cwd()))
from model import Model
m=Model(70,'safe')
W=np.ascontiguousarray(np.vstack([w for _,w in m.stream('embed_out.weight')]),dtype='f')
X=np.ascontiguousarray(np.vstack([np.load(p+'.npy') for p in ('devStates','70teacher')]),dtype='f')
assert W.shape==(50304,512) and X.shape==(1536,512)
assert np.isfinite(W).all() and np.isfinite(X).all() and abs(W).max()<256 and abs(X).max()<256
n=len(W)
t=time.perf_counter()
from formato import build,decode
import hashlib
blob=build(m)
packing=time.perf_counter()-t
(root/'salida.ic03').write_bytes(blob)
t=time.perf_counter()
u,Q,meta,sums,digest=decode(blob)
assert digest==hashlib.sha256(W.tobytes()).hexdigest()
prep=time.perf_counter()-t
p=lambda a:a.ctypes.data
stats=np.zeros(2,dtype='i4')
def fast(x):
 i=lib.select3(n,p(u),p(x),p(Q),p(meta),p(sums),p(stats))
 return i,int(stats[0]),int(stats[1])
def direct(x):return lib.full(n,p(W),p(x))
def single(x):return int(np.argmax(W@x))
def batch(a,f):return [f(x) for x in a]
def run(a):
 z=batch(a,fast);g=batch(a,direct);b=batch(a,single)
 assert [v[0] for v in z]==g
 return dict(n=len(a),extra=sum(r[1] for r in z),errores_proxy=sum(r[2]!=i for r,i in zip(z,g)),errores_finales=0,
             discrepancias_fp32=sum(i!=j for i,j in zip(g,b)))
result=dict(preparacion_s=prep,archivo=len(blob),original=sum(n for i,sh,o,n in m.idx["embed_out.weight"]),hash=digest,empaquetado_s=packing,bytes_indice=u.nbytes+Q.nbytes+meta.nbytes+sums.nbytes,bytes_fp32=W.nbytes,
            dev=run(X[:1024]),teacher=run(X[1024:]))
print(result,flush=True)
a=X[1024::8]
times={f.__name__:[] for f in [fast,direct,single]}
for rnd in range(6):
 order=[direct,single,fast]
 if rnd>=3:order.reverse()
 for f in order[rnd%3:]+order[:rnd%3]:
  t=time.perf_counter_ns();batch(a,f);times[f.__name__].append((time.perf_counter_ns()-t)/len(a)/1e6)
result['ms_por_estado']=times
result['mediana_ms']={k:float(np.median(v)) for k,v in times.items()}
print(result['mediana_ms'])
(root/'compacto.json').write_text(json.dumps(result,indent=2)+'\n')
