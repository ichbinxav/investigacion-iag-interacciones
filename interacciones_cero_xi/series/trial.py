from pathlib import Path
import numpy as np,zipfile,io,time,json,ctypes as ct,subprocess
base=Path(__file__).resolve().parent
subprocess.run(['g++','-std=c++17','-O3','-march=native','-shared','-fPIC',str(base/'tree.cpp'),'-o',str(base/'tree.so')],check=True)
lib=ct.CDLL(str(base/'tree.so'))
p=ct.c_void_p
lib.buildtree.argtypes=[ct.c_int,p];lib.buildtree.restype=p
lib.get3.argtypes=[p,p,p,ct.c_int];lib.get3.restype=None
lib.freetree.argtypes=[p];lib.freetree.restype=None
with zipfile.ZipFile(base.parents[1]/'archivo_historico/originales/Interacciones_IX.zip') as z:
    a=np.load(io.BytesIO(z.read('potencia.npy')))
a=a[a>=0];assert 16*int(a.max())**2<2**31
a=np.ascontiguousarray(a,'i2');n=2000000
queries=a[n+15:n+15+16*1024].reshape(-1,16)
t=time.perf_counter();tree=lib.buildtree(n,a.ctypes.data);setup=time.perf_counter()-t
times=[0.,0.];check=np.empty((2,6),'i4');stats=[]
for j,row in enumerate(queries):
    for k in (j%2,1-j%2):
        t=time.perf_counter();lib.get3(tree,row.ctypes.data,check[k].ctypes.data,k);times[k]+=time.perf_counter()-t
    assert np.array_equal(check[0,:3],check[1,:3])
    stats.append(check[1,3:].copy())
lib.freetree(tree)
r=np.array(stats)
res=dict(windows=n,queries=len(r),seconds=times,setup=setup,nodes=int(r[0,2]),bounds=int(r[:,1].sum()),rows=int(r[:,0].sum()),max_query=int(r[:,0].max()),median=float(np.median(r[:,0])))
print(res);(base/'trial.json').write_text(json.dumps(res,indent=2))
